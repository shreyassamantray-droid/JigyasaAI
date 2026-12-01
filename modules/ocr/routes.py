from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from modules.ocr.utils import validate_upload
from modules.ocr.services import process_upload, get_user_uploads

ocr_bp = Blueprint("ocr_bp", __name__)


# ============================
# POST /api/ocr/upload
# ============================

@ocr_bp.route("/upload", methods=["POST"])
@jwt_required()
def upload_material():
    """
    Upload a photo or scanned page of study material.
    Sarvam Vision extracts the text, which is then indexed in ChromaDB.

    Form data:
        file    : The image or PDF file
        subject : Optional subject tag (e.g. "Science")
    """
    user_id = int(get_jwt_identity())

    # Check file is in request
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded. Please attach a file."}), 400

    file    = request.files["file"]
    subject = request.form.get("subject", None)

    # Validate file
    is_valid, error_msg = validate_upload(file)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    # Process upload
    response, status = process_upload(file, user_id, subject)
    return jsonify(response), status


# ============================
# GET /api/ocr/uploads
# ============================

@ocr_bp.route("/uploads", methods=["GET"])
@jwt_required()
def list_uploads():
    """
    Get all uploaded materials for the logged-in student.
    """
    user_id          = int(get_jwt_identity())
    response, status = get_user_uploads(user_id)
    return jsonify(response), status
