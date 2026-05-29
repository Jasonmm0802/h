from flask import Blueprint
from ..controllers.auth_controller import auth_register, auth_login
from ..controllers.food_controller import register_food, get_available_food, get_stats
from ..controllers.delivery_controller import (
    claim_delivery, confirm_delivery, get_school_deliveries, 
    get_active_deliveries, topup_points, verify_hardware_code
)
from flask_jwt_extended import jwt_required

api_bp = Blueprint('api', __name__)

# Stats
api_bp.route('/stats', methods=['GET'])(get_stats)

# Auth
api_bp.route('/auth/register', methods=['POST'])(auth_register)
api_bp.route('/auth/login', methods=['POST'])(auth_login)

# Food
api_bp.route('/food', methods=['POST'])(jwt_required()(register_food))
api_bp.route('/food/available', methods=['GET'])(jwt_required()(get_available_food))

# Delivery
api_bp.route('/delivery/claim', methods=['POST'])(jwt_required()(claim_delivery))
api_bp.route('/delivery/confirm', methods=['POST'])(jwt_required()(confirm_delivery))
api_bp.route('/delivery/school', methods=['GET'])(jwt_required()(get_school_deliveries))
api_bp.route('/delivery/active', methods=['GET'])(jwt_required()(get_active_deliveries))

# Points & Hardware
api_bp.route('/points/topup', methods=['POST'])(jwt_required()(topup_points))
api_bp.route('/hardware/verify', methods=['POST'])(verify_hardware_code)
