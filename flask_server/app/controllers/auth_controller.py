from flask import request, jsonify
from flask_jwt_extended import create_access_token
from ..models import db, User, Role
import bcrypt

def auth_register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')
    role_str = data.get('role', 'USER')
    
    if not email or not password or not name:
        return jsonify({"message": "資料未填寫完整"}), 400
        
    if User.query.filter_by(email=email).first():
        return jsonify({"message": "該 Email 已被註冊"}), 400
        
    hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    new_user = User(
        email=email,
        password=hashed_pw,
        name=name,
        role=Role[role_str],
        lat=data.get('lat'),
        lng=data.get('lng')
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({"message": "註冊成功", "userId": new_user.id}), 201

def auth_login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"message": "找不到此帳號"}), 401
        
    if not bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
        return jsonify({"message": "密碼錯誤"}), 401
        
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role.value})
    
    return jsonify({
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "role": user.role.value,
            "email": user.email
        }
    })
