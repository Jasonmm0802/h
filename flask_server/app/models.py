from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import enum

db = SQLAlchemy()

class Role(enum.Enum):
    STORE = "STORE"
    SCHOOL = "SCHOOL"
    USER = "USER"

class FoodStatus(enum.Enum):
    AVAILABLE = "AVAILABLE"
    IN_TRANSIT = "IN_TRANSIT"
    DELIVERED = "DELIVERED"
    EXPIRED = "EXPIRED"

class DeliveryStatus(enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    TIMEOUT = "TIMEOUT"

class FoodCategory(enum.Enum):
    CANTEEN = "CANTEEN"
    STORE = "STORE"
    EVENT = "EVENT"

class User(db.Model):
    __tablename__ = 'User'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.Enum(Role, values_callable=lambda x: [e.value for e in x]), default=Role.USER)
    points = db.Column(db.Float, default=0.0)
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)
    createdAt = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    food_items = db.relationship('FoodItem', backref='store', lazy=True)
    # Note: Using foreign_keys with camelCase column names
    deliveries_as_courier = db.relationship('Delivery', foreign_keys='Delivery.courierId', backref='courier', lazy=True)
    deliveries_as_school = db.relationship('Delivery', foreign_keys='Delivery.schoolId', backref='school', lazy=True)

class FoodItem(db.Model):
    __tablename__ = 'FoodItem'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(500))
    price = db.Column(db.Float, default=0.0)
    status = db.Column(db.Enum(FoodStatus, values_callable=lambda x: [e.value for e in x]), default=FoodStatus.AVAILABLE)
    category = db.Column(db.Enum(FoodCategory, values_callable=lambda x: [e.value for e in x]), default=FoodCategory.STORE)
    expiryDate = db.Column(db.DateTime, nullable=False)
    storeId = db.Column(db.Integer, db.ForeignKey('User.id'), nullable=False)
    createdAt = db.Column(db.DateTime, default=datetime.utcnow)

    deliveries = db.relationship('Delivery', backref='food', lazy=True)

class Delivery(db.Model):
    __tablename__ = 'Delivery'
    id = db.Column(db.Integer, primary_key=True)
    foodId = db.Column(db.Integer, db.ForeignKey('FoodItem.id'), nullable=False)
    courierId = db.Column(db.Integer, db.ForeignKey('User.id'), nullable=False)
    schoolId = db.Column(db.Integer, db.ForeignKey('User.id'), nullable=False)
    startTime = db.Column(db.DateTime, default=datetime.utcnow)
    endTime = db.Column(db.DateTime)
    status = db.Column(db.Enum(DeliveryStatus, values_callable=lambda x: [e.value for e in x]), default=DeliveryStatus.PENDING)
    pointsEarned = db.Column(db.Float, default=0.0)
    verificationCode = db.Column(db.String(10))
    lockerId = db.Column(db.Integer)
    createdAt = db.Column(db.DateTime, default=datetime.utcnow)

class Reward(db.Model):
    __tablename__ = 'Reward'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    pointCost = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    createdAt = db.Column(db.DateTime, default=datetime.utcnow)
