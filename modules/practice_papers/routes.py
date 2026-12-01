from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from modules.practice_papers.services import generate_paper, get_paper_history

paper_bp = Blueprint("paper_bp", __name__)


# ============================
# POST /api/paper/generate
# ============================

@paper_bp.route("/generate", methods=["POST"])
@jwt_required()
def create_paper():
    """
    Generates a CBSE-pattern practice paper.

    Expected JSON:
    {
        "subject"    : "Science",
        "class_level": "10",
        "chapter"    : "6"     // optional
    }
    """
    user_id = int(get_jwt_identity())
    data    = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required."}), 400

    subject     = data.get("subject")
    class_level = data.get("class_level")
    chapter     = data.get("chapter", None)

    if not subject or not class_level:
        return jsonify({"error": "subject and class_level are required."}), 400

    result, status = generate_paper(user_id, subject, class_level, chapter)
    return jsonify(result), status


# ============================
# GET /api/paper/history
# ============================

@paper_bp.route("/history", methods=["GET"])
@jwt_required()
def paper_history():
    """Returns the student's past practice paper attempts."""
    user_id        = int(get_jwt_identity())
    result, status = get_paper_history(user_id)
    return jsonify(result), status
