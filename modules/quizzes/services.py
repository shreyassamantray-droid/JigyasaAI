import json
import requests
from config import SARVAM_API_KEY
from database.models import db, QuizHistory
from modules.gamification.game_services import award_points
from vector_store.chroma_store import get_ncert_collection, query_collection


# ============================
# Generate Quiz via Sarvam AI
# ============================

def generate_quiz(user_id: int, subject: str, class_level: str,
                  chapter: str = None, num_questions: int = 5) -> tuple[dict, int]:
    """
    Generates MCQ quiz questions from NCERT content using Sarvam AI.

    Steps:
    1. Retrieve relevant NCERT chunks
    2. Ask Sarvam to generate MCQs from those chunks
    3. Return structured questions (without answers)
    """

    # Step 1 — Retrieve NCERT chunks for this subject/class
    collection = get_ncert_collection()
    filters    = {"subject": subject, "class_level": class_level}
    query      = f"{subject} class {class_level} important concepts"
    if chapter:
        query = f"{subject} class {class_level} chapter {chapter}"
        filters["chapter"] = str(chapter)

    chunks = query_collection(collection, query, n_results=3, filters=filters)

    if not chunks:
        return {"error": "No NCERT content found for this subject and class. Please make sure the chapter is loaded."}, 404

    context = "\n\n".join(chunks)

    # Step 2 — Ask Sarvam to generate MCQs
    prompt = f"""You are a quiz generator for Indian school students.
Based on the following NCERT content, generate exactly {num_questions} multiple choice questions.

NCERT Content:
{context}

Rules:
- Each question must have exactly 4 options (A, B, C, D)
- Only one option is correct
- Questions should test understanding, not just memory
- Keep language simple and clear for school students

Respond ONLY with a valid JSON array, no other text, in this exact format:
[
  {{
    "question": "Question text here?",
    "options": {{
      "A": "First option",
      "B": "Second option",
      "C": "Third option",
      "D": "Fourth option"
    }},
    "correct_answer": "A",
    "explanation": "Brief explanation of why this is correct"
  }}
]"""

    headers = {
        "Authorization": f"Bearer {SARVAM_API_KEY}",
        "Content-Type" : "application/json"
    }

    payload = {
        "model"      : "sarvam-m",
        "messages"   : [{"role": "user", "content": prompt}],
        "max_tokens" : 2048,
        "temperature": 0.5
    }

    try:
        response = requests.post(
            "https://api.sarvam.ai/v1/chat/completions",
            headers = headers,
            json    = payload,
            timeout = 30
        )
        response.raise_for_status()
        raw = response.json()["choices"][0]["message"]["content"].strip()

        # Strip <think> block if present
        if "<think>" in raw:
            raw = raw.split("<think>")[-1]

        # Strip markdown code fences if present
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        questions = json.loads(raw)

        # Strip answers before sending to student
        questions_for_student = []
        for i, q in enumerate(questions):
            questions_for_student.append({
                "id"      : i + 1,
                "question": q["question"],
                "options" : q["options"]
            })

        # Store full questions (with answers) temporarily in session-like dict
        # We'll use quiz_id as key — stored in DB after submission
        return {
            "quiz_id"   : None,  # assigned after saving
            "subject"   : subject,
            "class_level": class_level,
            "chapter"   : chapter,
            "questions" : questions_for_student,
            "_answers"  : questions  # full data including answers
        }, 200

    except json.JSONDecodeError:
        return {"error": f"Failed to parse quiz. Raw response was: {raw}"}, 500
    except requests.exceptions.HTTPError as e:
        return {"error": f"AI error: {str(e)}"}, 500
    except Exception as e:
        return {"error": f"Quiz generation failed: {str(e)}"}, 500


# ============================
# Score Quiz Submission
# ============================

def score_quiz(user_id: int, subject: str, class_level: str,
               chapter: str, questions_with_answers: list,
               student_answers: dict) -> tuple[dict, int]:
    """
    Scores a student's quiz submission.

    Args:
        user_id               : Student's ID
        subject               : e.g. "Science"
        class_level           : e.g. "7"
        chapter               : e.g. "6"
        questions_with_answers: Full questions list (with correct answers)
        student_answers       : Dict like {"1": "A", "2": "C", ...}

    Returns:
        Score breakdown and feedback
    """
    results     = []
    score       = 0
    total       = len(questions_with_answers)

    for q in questions_with_answers:
        q_id            = str(q["id"])
        correct         = q["correct_answer"]
        student_ans     = student_answers.get(q_id, "").upper()
        is_correct      = student_ans == correct

        if is_correct:
            score += 1

        results.append({
            "id"            : q["id"],
            "question"      : q["question"],
            "your_answer"   : student_ans,
            "correct_answer": correct,
            "is_correct"    : is_correct,
            "explanation"   : q.get("explanation", "")
        })

    percentage = round((score / total) * 100) if total > 0 else 0

    # Save to database
    quiz_record = QuizHistory(
        user_id     = user_id,
        subject     = subject,
        chapter     = chapter,
        score       = score,
        total       = total
    )
    db.session.add(quiz_record)
    db.session.commit()

    # Award points based on score
    points = score * 10  # 10 points per correct answer
    if percentage == 100:
        points += 20  # Bonus for perfect score
    award_points(user_id, action="quiz_completed", points=points)

    return {
        "score"         : score,
        "total"         : total,
        "percentage"    : percentage,
        "points_earned" : points,
        "results"       : results,
        "message"       : get_score_message(percentage)
    }, 200


def get_score_message(percentage: int) -> str:
    """Returns an encouraging message based on score."""
    if percentage == 100:
        return "Perfect score! Shabash! 🌟"
    elif percentage >= 80:
        return "Excellent work! Keep it up! 👏"
    elif percentage >= 60:
        return "Good effort! Review the incorrect ones. 📚"
    elif percentage >= 40:
        return "Keep practicing! You'll get there. 💪"
    else:
        return "Don't give up! Re-read the chapter and try again. 🙏"


# ============================
# Get Quiz History
# ============================

def get_quiz_history(user_id: int) -> tuple[dict, int]:
    """Returns all past quizzes for a student."""
    history = QuizHistory.query.filter_by(user_id=user_id).order_by(
        QuizHistory.taken_at.desc()
    ).all()

    return {
        "history": [
            {
                "id"         : q.id,
                "subject"    : q.subject,
                "class_level": q.class_level,
                "chapter"    : q.chapter,
                "score"      : q.score,
                "total"      : q.total,
                "percentage" : round((q.score / q.total) * 100) if q.total > 0 else 0,
                "taken_at"   : q.taken_at.strftime("%d %b %Y, %I:%M %p")
            }
            for q in history
        ],
        "total_quizzes": len(history)
    }, 200
