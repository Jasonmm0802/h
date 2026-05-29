from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from ..models import db, FoodItem, User, Delivery, DeliveryStatus, FoodStatus
from datetime import datetime
import math
import random

def deg2rad(deg):
    return deg * (math.pi / 180)

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371 # Radius of the earth in km
    dLat = deg2rad(lat2 - lat1)
    dLon = deg2rad(lon2 - lon1)
    a = math.sin(dLat / 2) * math.sin(dLat / 2) + \
        math.cos(deg2rad(lat1)) * math.cos(deg2rad(lat2)) * \
        math.sin(dLon / 2) * math.sin(dLon / 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def claim_delivery():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    food_id = data.get('foodId')
    school_id = data.get('schoolId')
    
    try:
        food = FoodItem.query.get(food_id)
        if not food or food.status != FoodStatus.AVAILABLE:
            return jsonify({"message": "Food not available"}), 400
            
        user = User.query.get(user_id)
        if not user or user.points < food.price:
            return jsonify({"message": "積分不足"}), 400
            
        # Transaction logic
        user.points -= food.price
        food.status = FoodStatus.IN_TRANSIT
        
        verification_code = str(random.randint(1000, 9999))
        locker_id = random.randint(1, 6)
        
        new_delivery = Delivery(
            foodId=food_id,
            courierId=user_id,
            schoolId=school_id,
            status=DeliveryStatus.PENDING,
            verificationCode=verification_code,
            lockerId=locker_id
        )
        
        db.session.add(new_delivery)
        db.session.commit()
        
        return jsonify({
            "id": new_delivery.id,
            "verificationCode": verification_code,
            "lockerId": locker_id
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500

def topup_points():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    amount = float(data.get('amount', 0))
    
    user = User.query.get(user_id)
    user.points += amount
    db.session.commit()
    
    return jsonify({"points": user.points})

def verify_hardware_code():
    data = request.get_json()
    code = data.get('code')
    
    delivery = Delivery.query.filter_by(verificationCode=code, status=DeliveryStatus.PENDING).first()
    if not delivery:
        return jsonify({"message": "無效的代碼"}), 404
        
    return jsonify({
        "lockerId": delivery.lockerId,
        "foodName": delivery.food.name
    })

def get_active_deliveries():
    user_id = int(get_jwt_identity())
    deliveries = Delivery.query.filter_by(courierId=user_id, status=DeliveryStatus.PENDING).all()
    
    result = []
    for d in deliveries:
        result.append({
            "id": d.id,
            "food": {
                "name": d.food.name,
                "store": {"name": d.food.store.name}
            },
            "school": {"name": d.school.name}
        })
    return jsonify(result)

def confirm_delivery():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    delivery_id = data.get('deliveryId')
    
    try:
        delivery = Delivery.query.get(delivery_id)
        if not delivery or delivery.status != DeliveryStatus.PENDING:
            return jsonify({"message": "Invalid delivery"}), 400
            
        if delivery.schoolId != user_id:
            return jsonify({"message": "Only the destination school can confirm"}), 400
            
        now = datetime.utcnow()
        diff_hours = (now - delivery.startTime).total_seconds() / 3600
        
        if diff_hours > 5:
            delivery.status = DeliveryStatus.TIMEOUT
            delivery.endTime = now
            delivery.courier.points -= delivery.food.price
            db.session.commit()
            return jsonify({"message": "Delivery timed out (> 5h). Courier charged.", "status": "TIMEOUT"})
        else:
            distance = calculate_distance(
                delivery.food.store.lat or 0,
                delivery.food.store.lng or 0,
                delivery.school.lat or 0,
                delivery.school.lng or 0
            )
            points_earned = round(distance * 10)
            
            # Bonus
            hours_to_expiry = (delivery.food.expiryDate - now).total_seconds() / 3600
            if hours_to_expiry < 1:
                points_earned += 50
                
            delivery.status = DeliveryStatus.COMPLETED
            delivery.endTime = now
            delivery.pointsEarned = points_earned
            delivery.food.status = FoodStatus.DELIVERED
            delivery.courier.points += points_earned
            
            db.session.commit()
            return jsonify({"message": "Delivery confirmed!", "pointsEarned": points_earned, "status": "COMPLETED"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500

def get_school_deliveries():
    user_id = int(get_jwt_identity())
    deliveries = Delivery.query.filter_by(schoolId=user_id, status=DeliveryStatus.PENDING).all()
    
    result = []
    for d in deliveries:
        result.append({
            "id": d.id,
            "food": {"name": d.food.name},
            "courier": {"name": d.courier.name}
        })
    return jsonify(result)
