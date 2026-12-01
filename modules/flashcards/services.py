import json
import requests
from config import SARVAM_API_KEY
from database.models import db, FlashcardSession
from modules.gamification.game_services import award_points
from vector_store.chroma_store import get_ncert_collection, query_collection


# ============================
# Generate Flashcards via Sarvam AI
# ============================

def generate_flashcards(user_id: int, subject: str, class_level: str,
                        chapter: str = None, num_cards: int = 10) -> tuple[dict, int]:
    """
    Generates flashcards from NCERT content.
    Each card has a front (question/term) and back (answer/definition).
    """

    # Retrieve NCERT chunks
    collection = get_ncert_collection()
    filters    = {"subject": subject, "class_level": class_level}
    query      = f"{subject} class {class_level} key concepts terms definitions"
    if chapter:
        query  = f"{subject} class {class_level} chapter {chapter} key concepts"
        filters["chapter"] = str(chapter)
    
    chunks = query_collection(collection, query, n_results=3, filters=filters)

    if not chunks:
        return {"error": "No NCERT content found for this subject and class."}, 404

    context = "\n\n".join(chunks)

    prompt = f"""You are a flashcard generator for Indian school students.
Based on the following NCERT content, generate exactly {num_cards} flashcards.

NCERT Content:
{context}

Rules:
- Front of card: a key term, concept, or question
- Back of card: the definition, explanation, or answer
- Keep both sides concise and clear
- Cover the most important concepts from the content
- Use simple language for school students

Respond ONLY with a valid JSON array, no other text:
[
  {{
    "front": "Term or question here",
    "back": "Definition or answer here"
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
        "temperature": 0.4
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

        cards = json.loads(raw)

        # Add IDs to each card
        for i, card in enumerate(cards):
            card["id"] = i + 1

        return {
            "subject"    : subject,
            "class_level": class_level,
            "chapter"    : chapter,
            "total_cards": len(cards),
            "cards"      : cards
        }, 200

    except json.JSONDecodeError:
        return {"error": "Failed to parse flashcards from AI. Please try again."}, 500
    except requests.exceptions.HTTPError as e:
        error_detail = ""
        try:
            error_detail = response.json()
        except:
            error_detail = response.text
        return {"error": f"API error {response.status_code}: {error_detail}"}, 500
    except Exception as e:
        return {"error": f"Flashcard generation failed: {str(e)}"}, 500


# ============================
# Save Flashcard Session Results
# ============================

def save_session(user_id: int, subject: str, class_level: str,
                 chapter: str, cards_total: int,
                 cards_mastered: int) -> tuple[dict, int]:
    """
    Saves a completed flashcard session and awards points.
    Called when student finishes going through all cards.
    """
    session = FlashcardSession(
        user_id        = user_id,
        subject        = subject,
        class_level    = class_level,
        chapter        = chapter,
        cards_total    = cards_total,
        cards_mastered = cards_mastered
    )
    db.session.add(session)
    db.session.commit()

    # Award points — 5 per mastered card
    points = cards_mastered * 5
    if cards_mastered == cards_total:
        points += 15  # Bonus for mastering all cards
    award_points(user_id, action="flashcard_session", points=points)

    percentage = round((cards_mastered / cards_total) * 100) if cards_total > 0 else 0

    return {
        "message"       : get_session_message(percentage),
        "cards_total"   : cards_total,
        "cards_mastered": cards_mastered,
        "percentage"    : percentage,
        "points_earned" : points
    }, 200


def get_session_message(percentage: int) -> str:
    if percentage == 100:
        return "You mastered all cards! Zabardast! 🌟"
    elif percentage >= 80:
        return "Almost there! Review the remaining cards. 👏"
    elif percentage >= 60:
        return "Good progress! Keep going. 📚"
    else:
        return "Keep practicing! Repetition is key. 💪"


# ============================
# Get Flashcard History
# ============================

def get_flashcard_history(user_id: int) -> tuple[dict, int]:
    """Returns all past flashcard sessions for a student."""
    sessions = FlashcardSession.query.filter_by(user_id=user_id).order_by(
        FlashcardSession.studied_at.desc()
    ).all()

    return {
        "history": [
            {
                "id"            : s.id,
                "subject"       : s.subject,
                "class_level"   : s.class_level,
                "chapter"       : s.chapter,
                "cards_total"   : s.cards_total,
                "cards_mastered": s.cards_mastered,
                "percentage"    : round((s.cards_mastered / s.cards_total) * 100) if s.cards_total > 0 else 0,
                "studied_at"    : s.completed_at.strftime("%d %b %Y, %I:%M %p")
            }
            for s in sessions
        ],
        "total_sessions": len(sessions)
    }, 200
