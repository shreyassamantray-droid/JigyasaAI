from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from modules.flashcards.services import generate_flashcards, save_session, get_flashcard_history

flashcard_bp = Blueprint("flashcard_bp", __name__)


# ============================
# POST /api/flashcard/generate
# ============================

@flashcard_bp.route("/generate", methods=["POST"])
@jwt_required()
def create_flashcards():
    """
    Generates flashcards from NCERT content.

    Expected JSON:
    {
        "subject"    : "Science",
        "class_level": "7",
        "chapter"    : "6",    // optional
        "num_cards"  : 10      // optional, default 10
    }
    """
    user_id = int(get_jwt_identity())
    data    = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required."}), 400

    subject     = data.get("subject")
    class_level = data.get("class_level")
    chapter     = data.get("chapter", None)
    num_cards   = min(data.get("num_cards", 10), 15)  # Cap at 15

    if not subject or not class_level:
        return jsonify({"error": "subject and class_level are required."}), 400

    result, status = generate_flashcards(user_id, subject, class_level, chapter, num_cards)
    return jsonify(result), status


# ============================
# POST /api/flashcard/session
# ============================

@flashcard_bp.route("/session", methods=["POST"])
@jwt_required()
def complete_session():
    """
    Saves a completed flashcard session.
    Called when student finishes going through all cards.

    Expected JSON:
    {
        "subject"       : "Science",
        "class_level"   : "7",
        "chapter"       : "6",
        "cards_total"   : 10,
        "cards_mastered": 8
    }
    """
    user_id = int(get_jwt_identity())
    data    = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required."}), 400

    subject        = data.get("subject")
    class_level    = data.get("class_level")
    chapter        = data.get("chapter", None)
    cards_total    = data.get("cards_total")
    cards_mastered = data.get("cards_mastered")

    if not all([subject, class_level, cards_total is not None, cards_mastered is not None]):
        return jsonify({"error": "subject, class_level, cards_total and cards_mastered are required."}), 400

    if cards_mastered > cards_total:
        return jsonify({"error": "cards_mastered cannot exceed cards_total."}), 400

    result, status = save_session(
        user_id        = user_id,
        subject        = subject,
        class_level    = class_level,
        chapter        = chapter,
        cards_total    = cards_total,
        cards_mastered = cards_mastered
    )
    return jsonify(result), status


# ============================
# GET /api/flashcard/history
# ============================

@flashcard_bp.route("/history", methods=["GET"])
@jwt_required()
def flashcard_history():
    """Returns the student's past flashcard sessions."""
    user_id        = int(get_jwt_identity())
    result, status = get_flashcard_history(user_id)
    return jsonify(result), status
