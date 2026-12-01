from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from modules.doubt_solver.retriever import retrieve
from modules.doubt_solver.responder import generate_response
from modules.gamification.game_services import award_points
from database.models import User
from vector_store.chroma_store import get_ncert_collection

doubt_bp = Blueprint("doubt_bp", __name__)


# ============================
# POST /api/doubt/ask
# ============================

@doubt_bp.route("/ask", methods=["POST"])
@jwt_required()
def ask_doubt():
    user_id = int(get_jwt_identity())
    data    = request.get_json()

    if not data or "question" not in data:
        return jsonify({"error": "Question is required."}), 400

    question    = data.get("question", "").strip()
    source      = data.get("source", "ncert")
    subject     = data.get("subject", None)
    class_level = data.get("class_level", None)

    if not question:
        return jsonify({"error": "Question cannot be empty."}), 400

    user     = User.query.get(user_id)
    language = user.language if user else "en"

    chunks = retrieve(
        question    = question,
        source      = source,
        user_id     = user_id,
        subject     = subject,
        class_level = class_level
    ) or []

    answer = generate_response(question, chunks, language)
    award_points(user_id, action="doubt_asked", points=5)

    return jsonify({
        "question"   : question,
        "answer"     : answer,
        "source"     : source,
        "chunks_used": len(chunks)
    }), 200


# ============================
# GET /api/doubt/subjects
# ============================

@doubt_bp.route("/subjects", methods=["GET"])
@jwt_required()
def get_subjects():
    """
    Returns all available subjects and class levels from ChromaDB.
    Frontend uses this to build dynamic dropdowns.
    """
    try:
        collection = get_ncert_collection()
        results    = collection.get(include=["metadatas"])

        subjects = {}
        for meta in results["metadatas"]:
            cls = meta.get("class_level", "unknown")
            sub = meta.get("subject", "unknown")
            if cls == "unknown" or sub == "unknown":
                continue
            if cls not in subjects:
                subjects[cls] = set()
            subjects[cls].add(sub)

        return jsonify({
            "subjects": {
                cls: sorted(list(subs))
                for cls, subs in sorted(subjects.items(), key=lambda x: int(x[0]) if x[0].isdigit() else 99)
            }
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
