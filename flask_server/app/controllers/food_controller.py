from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from ..models import db, FoodItem, User, Role, FoodStatus, FoodCategory
from datetime import datetime

def register_food():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    try:
        new_food = FoodItem(
            name=data.get('name'),
            description=data.get('description'),
            price=float(data.get('price', 0)),
            category=FoodCategory[data.get('category', 'STORE')],
            expiryDate=datetime.fromisoformat(data.get('expiryDate').replace('Z', '')),
            storeId=int(user_id),
            status=FoodStatus.AVAILABLE
        )
        db.session.add(new_food)
        db.session.commit()
        return jsonify({
            "id": new_food.id,
            "name": new_food.name,
            "status": new_food.status.value
        }), 201
    except Exception as e:
        return jsonify({"message": str(e)}), 400

def get_available_food():
    food_items = FoodItem.query.filter_by(status=FoodStatus.AVAILABLE).all()
    result = []
    for item in food_items:
        result.append({
            "id": item.id,
            "name": item.name,
            "description": item.description,
            "price": item.price,
            "category": item.category.value,
            "expiryDate": item.expiryDate.isoformat(),
            "store": {
                "name": item.store.name,
                "lat": item.store.lat,
                "lng": item.store.lng
            }
        })
    return jsonify(result)

def get_stats():
    total_items = FoodItem.query.filter_by(status=FoodStatus.DELIVERED).count()
    active_volunteers = User.query.filter_by(role=Role.USER).count()
    
    food_saved_kg = total_items * 0.5
    co2_saved = food_saved_kg * 2.5
    water_saved = food_saved_kg * 1.2
    
    return jsonify({
        "totalSaved": total_items,
        "foodSavedKg": food_saved_kg,
        "activeVolunteers": active_volunteers + 5,
        "co2Saved": co2_saved,
        "waterSaved": water_saved,
        "impactScore": "A+" if total_items > 10 else "B"
    })
