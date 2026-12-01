import json
import requests
from config import SARVAM_API_KEY
from database.models import db, PracticePaperAttempt
from modules.gamification.game_services import award_points
from vector_store.chroma_store import get_ncert_collection, query_collection


# ============================
# CBSE Paper Pattern by Class
# ============================

PAPER_PATTERNS = {
    "10": {
        "Science": {
            "total_marks": 80,
            "sections": [
                {"name": "A", "type": "MCQ", "marks_each": 1, "count": 20},
                {"name": "B", "type": "Short Answer", "marks_each": 2, "count": 6},
                {"name": "C", "type": "Short Answer", "marks_each": 3, "count": 7},
                {"name": "D", "type": "Long Answer", "marks_each": 5, "count": 3}
            ]
        },

        "Mathematics Standard": {
            "total_marks": 80,
            "sections": [
                {"name": "A", "type": "MCQ", "marks_each": 1, "count": 20},
                {"name": "B", "type": "Short Answer", "marks_each": 2, "count": 5},
                {"name": "C", "type": "Short Answer", "marks_each": 3, "count": 6},
                {"name": "D", "type": "Long Answer", "marks_each": 5, "count": 4}
            ]
        },
        "Mathematics Basic": {
            "total_marks": 80,
            "sections": [
                {"name": "A", "type": "MCQ", "marks_each": 1, "count": 20},
                {"name": "B", "type": "Short Answer", "marks_each": 2, "count": 5},
                {"name": "C", "type": "Short Answer", "marks_each": 3, "count": 6},
                {"name": "D", "type": "Long Answer", "marks_each": 5, "count": 4}
            ]
        },
    },
    "12": {
        "Physics": {
            "total_marks": 70,
            "sections": [
                {"name": "A", "type": "MCQ", "marks_each": 1, "count": 16},
                {"name": "B", "type": "Short Answer", "marks_each": 2, "count": 5},
                {"name": "C", "type": "Short Answer", "marks_each": 3, "count": 7},
                {"name": "D", "type": "Long Answer", "marks_each": 5, "count": 2}
            ]
        },
        "Mathematics": {
            "total_marks": 80,
            "sections": [
                {"name": "A", "type": "MCQ", "marks_each": 1, "count": 20},
                {"name": "B", "type": "Short Answer", "marks_each": 2, "count": 5},
                {"name": "C", "type": "Short Answer", "marks_each": 3, "count": 6},
                {"name": "D", "type": "Long Answer", "marks_each": 5, "count": 4}
            ]
        }
    }
}

DEFAULT_PATTERN = {
    "total_marks": 50,
    "sections": [
        {"name": "A", "type": "MCQ", "marks_each": 1, "count": 10},
        {"name": "B", "type": "Short Answer", "marks_each": 2, "count": 5},
        {"name": "C", "type": "Long Answer", "marks_each": 5, "count": 4}
    ]
}


# ============================
# Generate Practice Paper
# ============================

def generate_paper(user_id: int, subject: str, class_level: str,
                   chapter: str = None) -> tuple[dict, int]:
    """
    Generates a CBSE-pattern practice paper.
    For Classes 10 and 12: follows official CBSE paper pattern.
    For other classes: generates a simpler pattern.
    """

    # Get paper pattern
    pattern = PAPER_PATTERNS.get(class_level, {}).get(subject, DEFAULT_PATTERN)

    # Retrieve NCERT chunks
    collection = get_ncert_collection()
    filters    = {"subject": subject, "class_level": class_level}
    query      = f"{subject} class {class_level} important concepts questions"
    if chapter:
        query  = f"{subject} class {class_level} chapter {chapter}"
        filters["chapter"] = str(chapter)
    
    chunks = query_collection(collection, query, n_results=3, filters=filters)

    if not chunks:
        return {"error": "No NCERT content found for this subject and class."}, 404

    context  = "\n\n".join(chunks)
    sections = pattern.get("sections", DEFAULT_PATTERN["sections"])

    # Build section instructions
    section_instructions = "\n".join([
        f"Section {s['name']}: {s['count']} {s['type']} questions ({s['marks_each']} mark each)"
        for s in sections
    ])

    prompt = f"""You are a CBSE exam paper setter for Class {class_level} {subject}.
Generate a practice paper based on the following NCERT content.

NCERT Content:
{context}

Paper Structure:
{section_instructions}

Rules:
- Follow CBSE board exam style strictly
- Section A: MCQs with 4 options each
- Section B: Short questions (2-3 lines answer)
- Section C: Detailed short answers (4-5 lines)
- Section D: Long answers requiring detailed explanation
- Include a mix of easy, medium and hard questions
- Make questions clear and unambiguous

Respond ONLY with valid JSON, no other text:
{{
  "title": "Practice Paper - Class {class_level} {subject}",
  "time_allowed": "3 hours",
  "total_marks": {pattern.get("total_marks", 50)},
  "sections": [
    {{
      "name": "Section A",
      "type": "MCQ",
      "marks_each": 1,
      "questions": [
        {{
          "q_no": 1,
          "question": "Question text",
          "options": {{"A": "opt1", "B": "opt2", "C": "opt3", "D": "opt4"}},
          "correct_answer": "A"
        }}
      ]
    }},
    {{
      "name": "Section B",
      "type": "Short Answer",
      "marks_each": 2,
      "questions": [
        {{
          "q_no": 1,
          "question": "Question text",
          "answer": "Model answer"
        }}
      ]
    }}
  ]
}}"""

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
            timeout = 45
        )
        response.raise_for_status()
        raw = response.json()["choices"][0]["message"]["content"].strip()

        # Strip <think> block if present
        if "<think>" in raw:
            raw = raw.split("<think>")[-1]

        # Strip markdown code fences
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        paper = json.loads(raw)

        # Separate answer key from student paper
        answer_key = extract_answer_key(paper)
        student_paper = strip_answers(paper)

        # Award points for generating a paper
        award_points(user_id, action="paper_generated", points=20)

        return {
            "paper"       : student_paper,
            "answer_key"  : answer_key,
            "class_level" : class_level,
            "subject"     : subject,
            "chapter"     : chapter,
            "points_earned": 20
        }, 200

    except json.JSONDecodeError as e:
        return {"error": f"Failed to parse paper. Please try again."}, 500
    except requests.exceptions.HTTPError as e:
        try:
            error_detail = response.json()
        except:
            error_detail = response.text
        return {"error": f"API error {response.status_code}: {error_detail}"}, 500
    except Exception as e:
        return {"error": f"Paper generation failed: {str(e)}"}, 500


def extract_answer_key(paper: dict) -> dict:
    """Extracts correct answers from the paper."""
    key = {}
    for section in paper.get("sections", []):
        for q in section.get("questions", []):
            q_no = f"{section['name']}_Q{q['q_no']}"
            if "correct_answer" in q:
                key[q_no] = q["correct_answer"]
            elif "answer" in q:
                key[q_no] = q["answer"]
    return key


def strip_answers(paper: dict) -> dict:
    """Removes correct answers from MCQ questions before sending to student."""
    import copy
    clean = copy.deepcopy(paper)
    for section in clean.get("sections", []):
        if section.get("type") == "MCQ":
            for q in section.get("questions", []):
                q.pop("correct_answer", None)
    return clean


# ============================
# Get Paper History
# ============================

def get_paper_history(user_id: int) -> tuple[dict, int]:
    """Returns all past practice paper attempts."""
    attempts = PracticePaperAttempt.query.filter_by(user_id=user_id).order_by(
        PracticePaperAttempt.attempted_at.desc()
    ).all()

    return {
        "history": [
            {
                "id"         : a.id,
                "subject"    : a.subject,
                "class_level": a.class_level,
                "chapter"    : a.chapter,
                "attempted_at": a.attempted_at.strftime("%d %b %Y, %I:%M %p")
            }
            for a in attempts
        ],
        "total": len(attempts)
    }, 200
