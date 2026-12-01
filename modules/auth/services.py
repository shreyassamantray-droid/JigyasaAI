from database.models import db, User, UserSubject, Points, Streak
from modules.auth.utils import hash_password, verify_password
from modules.gamification.game_services import award_points, check_and_award_badges
from datetime import datetime


# ============================
# Signup
# ============================

def signup_user(data: dict) -> tuple[dict, int]:
    """
    Creates a new user account.
    Returns (response_dict, http_status_code)
    """
    # Check if email already exists
    existing = User.query.filter_by(email=data["email"]).first()
    if existing:
        return {"error": "An account with this email already exists."}, 409

    # Create user
    new_user = User(
        name         = data["name"],
        email        = data["email"].lower().strip(),
        password_hash= hash_password(data["password"]),
        class_level  = data["class_level"],
        language     = data["language"]
    )
    db.session.add(new_user)
    db.session.flush()  # Get the new user's ID before committing

    # Save selected subjects
    for subject in data["subjects"]:
        user_subject = UserSubject(user_id=new_user.id, subject=subject)
        db.session.add(user_subject)

    # Initialise points record
    points = Points(user_id=new_user.id, total_points=0)
    db.session.add(points)

    # Initialise streak record
    streak = Streak(
        user_id        = new_user.id,
        current_streak = 0,
        longest_streak = 0,
        last_active    = datetime.utcnow()
    )
    db.session.add(streak)

    db.session.commit()

    return {
        "message": "Account created successfully.",
        "user": {
            "id"         : new_user.id,
            "name"       : new_user.name,
            "email"      : new_user.email,
            "class_level": new_user.class_level,
            "language"   : new_user.language,
            "subjects"   : data["subjects"]
        }
    }, 201


# ============================
# Login
# ============================

def login_user(data: dict) -> tuple[dict, int]:
    """
    Validates credentials and returns user data.
    Returns (response_dict, http_status_code)
    """
    user = User.query.filter_by(email=data["email"].lower().strip()).first()

    if not user:
        return {"error": "No account found with this email."}, 404

    if not verify_password(data["password"], user.password_hash):
        return {"error": "Incorrect password."}, 401

    # Update streak on login
    _update_streak(user)

    # Get subjects
    subjects = [s.subject for s in UserSubject.query.filter_by(user_id=user.id).all()]

    # Get points
    points = Points.query.filter_by(user_id=user.id).first()
    total_points = points.total_points if points else 0

    # Get streak
    streak = Streak.query.filter_by(user_id=user.id).first()
    current_streak = streak.current_streak if streak else 0

    return {
        "message": "Login successful.",
        "user": {
            "id"            : user.id,
            "name"          : user.name,
            "email"         : user.email,
            "class_level"   : user.class_level,
            "language"      : user.language,
            "subjects"      : subjects,
            "total_points"  : total_points,
            "current_streak": current_streak
        }
    }, 200


# ============================
# Update Language Preference
# ============================

def update_language(user_id: int, language: str) -> tuple[dict, int]:
    """Updates the user's preferred language."""
    if language not in ["en", "hi", "as"]:
        return {"error": "Invalid language. Choose from: en, hi, as."}, 400

    user = User.query.get(user_id)
    if not user:
        return {"error": "User not found."}, 404

    user.language = language
    db.session.commit()

    return {"message": "Language updated successfully.", "language": language}, 200


# ============================
# Get User Profile
# ============================

def get_profile(user_id: int) -> tuple[dict, int]:
    """Returns full profile data for a user."""
    user = User.query.get(user_id)
    if not user:
        return {"error": "User not found."}, 404

    subjects = [s.subject for s in UserSubject.query.filter_by(user_id=user.id).all()]
    points   = Points.query.filter_by(user_id=user.id).first()
    streak   = Streak.query.filter_by(user_id=user.id).first()

    return {
        "user": {
            "id"            : user.id,
            "name"          : user.name,
            "email"         : user.email,
            "class_level"   : user.class_level,
            "language"      : user.language,
            "subjects"      : subjects,
            "total_points"  : points.total_points if points else 0,
            "current_streak": streak.current_streak if streak else 0,
            "longest_streak": streak.longest_streak if streak else 0,
            "member_since"  : user.created_at.strftime("%B %Y")
        }
    }, 200


# ============================
# Streak Helper
# ============================

def _update_streak(user: User):
    """
    Updates the user's streak on login.
    - If last active was yesterday → increment streak
    - If last active was today → no change
    - If last active was 2+ days ago → reset streak to 1
    """
    streak = Streak.query.filter_by(user_id=user.id).first()
    if not streak:
        return

    today     = datetime.utcnow().date()
    last_date = streak.last_active.date() if streak.last_active else None

    if last_date == today:
        # Already active today, no change
        return
    elif last_date and (today - last_date).days == 1:
        # Active yesterday — increment streak
        streak.current_streak += 1
        if streak.current_streak > streak.longest_streak:
            streak.longest_streak = streak.current_streak
    else:
        # Missed a day — reset streak
        streak.current_streak = 1

    streak.last_active = datetime.utcnow()
    db.session.commit()
