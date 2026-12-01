from database.models import db, Points, PointsLog, UserBadge, Badge, QuizHistory, FlashcardSession
from datetime import datetime


# ============================
# Award Points
# ============================

def award_points(user_id: int, action: str, points: int):
    """
    Awards points to a user for a given action.
    Logs the event in points_log.
    """
    user_points = Points.query.filter_by(user_id=user_id).first()

    if not user_points:
        return

    user_points.total_points += points

    log = PointsLog(
        user_id   = user_id,
        action    = action,
        points    = points,
        earned_at = datetime.utcnow()
    )
    db.session.add(log)
    db.session.commit()

    # Check for new badges after every point award
    check_and_award_badges(user_id)


# ============================
# Check and Award Badges
# ============================

def check_and_award_badges(user_id: int):
    """
    Checks if a user qualifies for any new badges and awards them.
    """
    # Get current points
    user_points  = Points.query.filter_by(user_id=user_id).first()
    total_points = user_points.total_points if user_points else 0

    # Get already earned badge IDs
    earned_ids = {ub.badge_id for ub in UserBadge.query.filter_by(user_id=user_id).all()}

    # Get all badges
    all_badges = Badge.query.all()

    for badge in all_badges:
        if badge.id in earned_ids:
            continue  # Already earned

        earned = False

        # Points-based badges
        if badge.name == "First Step" and total_points >= 10:
            earned = True
        elif badge.name == "Centurion" and total_points >= 100:
            earned = True
        elif badge.name == "Quiz Master":
            count = QuizHistory.query.filter_by(user_id=user_id).count()
            if count >= 10:
                earned = True
        elif badge.name == "Quiz Starter":
            count = QuizHistory.query.filter_by(user_id=user_id).count()
            if count >= 1:
                earned = True
        elif badge.name == "Flashcard Fan":
            from database.models import FlashcardSession
            mastered = db.session.query(db.func.sum(FlashcardSession.cards_mastered)).filter_by(user_id=user_id).scalar() or 0
            if mastered >= 50:
                earned = True
        elif badge.name == "Week Warrior":
            from database.models import Streak
            streak = Streak.query.filter_by(user_id=user_id).first()
            if streak and streak.current_streak >= 7:
                earned = True
        elif badge.name == "Month Champion":
            from database.models import Streak
            streak = Streak.query.filter_by(user_id=user_id).first()
            if streak and streak.current_streak >= 30:
                earned = True
        elif badge.name == "Upload Scholar":
            from database.models import UploadedMaterial
            count = UploadedMaterial.query.filter_by(user_id=user_id).count()
            if count >= 1:
                earned = True

        if earned:
            new_badge = UserBadge(
                user_id   = user_id,
                badge_id  = badge.id,
                earned_at = datetime.utcnow()
            )
            db.session.add(new_badge)

    db.session.commit()
