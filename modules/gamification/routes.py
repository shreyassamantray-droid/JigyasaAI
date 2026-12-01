from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from database.models import (db, User, Points, PointsLog, Streak,
                              UserBadge, Badge, QuizHistory, FlashcardSession)
from modules.gamification.game_services import award_points, check_and_award_badges

gamification_bp = Blueprint("gamification_bp", __name__)


# ============================
# GET /api/gamification/profile
# ============================

@gamification_bp.route("/profile", methods=["GET"])
@jwt_required()
def get_profile():
    """
    Returns the full gamification profile for the logged-in student:
    - Total points
    - Current & longest streak
    - Badges earned
    - Recent points log
    - Quick stats (quizzes taken, flashcard sessions)
    """
    user_id = int(get_jwt_identity())
    user    = User.query.get(user_id)

    if not user:
        return jsonify({"error": "User not found."}), 404

    # Points
    points       = Points.query.filter_by(user_id=user_id).first()
    total_points = points.total_points if points else 0

    # Streak
    streak        = Streak.query.filter_by(user_id=user_id).first()
    current_streak  = streak.current_streak  if streak else 0
    longest_streak  = streak.longest_streak  if streak else 0
    last_active     = streak.last_active.strftime("%d %b %Y") if streak and streak.last_active else "Never"

    # Badges
    user_badges = UserBadge.query.filter_by(user_id=user_id).all()
    badges = []
    for ub in user_badges:
        badge = Badge.query.get(ub.badge_id)
        if badge:
            badges.append({
                "name"       : badge.name,
                "description": badge.description,
                "icon"       : badge.icon,
                "earned_at"  : ub.earned_at.strftime("%d %b %Y")
            })

    # Recent points log (last 10)
    recent_log = PointsLog.query.filter_by(user_id=user_id).order_by(
        PointsLog.earned_at.desc()
    ).limit(10).all()

    points_log = [
        {
            "action"   : log.action,
            "points"   : log.points,
            "earned_at": log.earned_at.strftime("%d %b %Y, %I:%M %p")
        }
        for log in recent_log
    ]

    # Quick stats
    quizzes_taken     = QuizHistory.query.filter_by(user_id=user_id).count()
    flashcard_sessions = FlashcardSession.query.filter_by(user_id=user_id).count()

    # Check for any new badges
    check_and_award_badges(user_id)

    return jsonify({
        "name"             : user.name,
        "class_level"      : user.class_level,
        "total_points"     : total_points,
        "current_streak"   : current_streak,
        "longest_streak"   : longest_streak,
        "last_active"      : last_active,
        "badges"           : badges,
        "badges_count"     : len(badges),
        "points_log"       : points_log,
        "stats": {
            "quizzes_taken"      : quizzes_taken,
            "flashcard_sessions" : flashcard_sessions
        }
    }), 200


# ============================
# GET /api/gamification/leaderboard
# ============================

@gamification_bp.route("/leaderboard", methods=["GET"])
@jwt_required()
def leaderboard():
    """
    Returns top 10 students by total points.
    Also shows the logged-in student's rank.
    """
    user_id = int(get_jwt_identity())

    # Top 10 students
    top_points = Points.query.order_by(Points.total_points.desc()).limit(10).all()

    board = []
    for rank, p in enumerate(top_points, start=1):
        user = User.query.get(p.user_id)
        if user:
            board.append({
                "rank"        : rank,
                "name"        : user.name,
                "class_level" : user.class_level,
                "total_points": p.total_points,
                "is_you"      : p.user_id == user_id
            })

    # Find logged-in student's rank
    all_points = Points.query.order_by(Points.total_points.desc()).all()
    my_rank    = next((i+1 for i, p in enumerate(all_points) if p.user_id == user_id), None)
    my_points  = Points.query.filter_by(user_id=user_id).first()

    return jsonify({
        "leaderboard" : board,
        "your_rank"   : my_rank,
        "your_points" : my_points.total_points if my_points else 0
    }), 200


# ============================
# GET /api/gamification/badges
# ============================

@gamification_bp.route("/badges", methods=["GET"])
@jwt_required()
def get_badges():
    """
    Returns all available badges and which ones the student has earned.
    """
    user_id     = int(get_jwt_identity())
    all_badges  = Badge.query.all()
    user_badges = {ub.badge_id for ub in UserBadge.query.filter_by(user_id=user_id).all()}

    return jsonify({
        "badges": [
            {
                "id"         : b.id,
                "name"       : b.name,
                "description": b.description,
                "icon"       : b.icon,
                "earned"     : b.id in user_badges
            }
            for b in all_badges
        ]
    }), 200
