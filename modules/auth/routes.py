from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

from modules.auth.utils import validate_signup_input, validate_login_input
from modules.auth.services import signup_user, login_user, update_language, get_profile

auth_bp = Blueprint("auth_bp", __name__)


# ============================
# POST /api/auth/signup
# ============================
@auth_bp.route("/signup", methods=["POST"])
def signup():
    """
    Register a new student.

    Expected JSON body:
    {
        "name"       : "Rahul Sharma",
        "email"      : "rahul@example.com",
        "password"   : "securepassword",
        "class_level": "10",
        "language"   : "en",
        "subjects"   : ["Mathematics", "Science"]
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided."}), 400

    is_valid, error_msg = validate_signup_input(data)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    response, status = signup_user(data)

    if status == 201:
        # Auto-login after signup — generate JWT token
        access_token = create_access_token(identity=str(response["user"]["id"]))
        response["access_token"] = access_token

    return jsonify(response), status


# ============================
# POST /api/auth/login
# ============================
@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Log in an existing student.

    Expected JSON body:
    {
        "email"   : "rahul@example.com",
        "password": "securepassword"
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided."}), 400

    is_valid, error_msg = validate_login_input(data)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    response, status = login_user(data)

    if status == 200:
        # Generate JWT token on successful login
        access_token = create_access_token(identity=str(response["user"]["id"]))
        response["access_token"] = access_token

    return jsonify(response), status


# ============================
# GET /api/auth/profile
# ============================
@auth_bp.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    """
    Get the logged-in student's profile.
    Requires Authorization header: Bearer <token>
    """
    user_id = int(get_jwt_identity())
    response, status = get_profile(user_id)
    return jsonify(response), status


# ============================
# PATCH /api/auth/language
# ============================
@auth_bp.route("/language", methods=["PATCH"])
@jwt_required()
def change_language():
    """
    Update the student's preferred language.

    Expected JSON body:
    {
        "language": "hi"   // en, hi, or as
    }
    """
    user_id = int(get_jwt_identity())
    data    = request.get_json()

    if not data or "language" not in data:
        return jsonify({"error": "Language field is required."}), 400

    response, status = update_language(user_id, data["language"])
    return jsonify(response), status
