from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from modules.quizzes.services import generate_quiz, score_quiz, get_quiz_history

quizzes_bp = Blueprint("quizzes_bp", __name__)


@quizzes_bp.route("/generate", methods=["POST"])
@jwt_required()
def create_quiz():
    user_id = int(get_jwt_identity())
    data    = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required."}), 400

    subject       = data.get("subject")
    class_level   = data.get("class_level")
    chapter       = data.get("chapter", None)
    num_questions = min(data.get("num_questions", 5), 10)

    if not subject or not class_level:
        return jsonify({"error": "subject and class_level are required."}), 400

    result, status = generate_quiz(user_id, subject, class_level, chapter, num_questions)

    if status != 200:
        return jsonify(result), status

    # Send answers back to client — they resend on submit
    answers = result.pop("_answers")
    result["_answers"] = [{"id": i+1, **q} for i, q in enumerate(answers)]

    return jsonify(result), 200


@quizzes_bp.route("/submit", methods=["POST"])
@jwt_required()
def submit_quiz():
    user_id = int(get_jwt_identity())
    data    = request.get_json()

    if not data or "answers" not in data or "_answers" not in data:
        return jsonify({"error": "answers and _answers are required."}), 400

    student_answers        = data["answers"]
    questions_with_answers = data["_answers"]
    subject                = data.get("subject", "General")
    class_level            = data.get("class_level", "0")
    chapter                = data.get("chapter", None)

    result, status = score_quiz(
        user_id                = user_id,
        subject                = subject,
        class_level            = class_level,
        chapter                = chapter,
        questions_with_answers = questions_with_answers,
        student_answers        = student_answers
    )

    return jsonify(result), status


@quizzes_bp.route("/history", methods=["GET"])
@jwt_required()
def quiz_history():
    user_id        = int(get_jwt_identity())
    result, status = get_quiz_history(user_id)
    return jsonify(result), status
