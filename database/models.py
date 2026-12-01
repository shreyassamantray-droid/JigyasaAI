from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# ============================
# User
# ============================
class User(db.Model):
    __tablename__ = "users"

    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(100), nullable=False)
    email           = db.Column(db.String(150), unique=True, nullable=False)
    password_hash   = db.Column(db.String(255), nullable=False)
    class_level     = db.Column(db.String(10), nullable=False)        # e.g. "10"
    language        = db.Column(db.String(10), default="en")          # en, hi, as
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    points          = db.relationship("Points", backref="user", uselist=False)
    streak          = db.relationship("Streak", backref="user", uselist=False)
    quiz_history    = db.relationship("QuizHistory", backref="user")
    flashcard_sessions = db.relationship("FlashcardSession", backref="user")
    uploads         = db.relationship("UploadedMaterial", backref="user")
    badges          = db.relationship("UserBadge", backref="user")

    def __repr__(self):
        return f"<User {self.email}>"


# ============================
# User Subjects (many subjects per user)
# ============================
class UserSubject(db.Model):
    __tablename__ = "user_subjects"

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject    = db.Column(db.String(50), nullable=False)
    class_level     = db.Column(db.String(10), nullable=True)

    def __repr__(self):
        return f"<UserSubject {self.subject}>"


# ============================
# Points
# ============================
class Points(db.Model):
    __tablename__ = "points"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    total_points = db.Column(db.Integer, default=0)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Points user={self.user_id} total={self.total_points}>"


# ============================
# Points Log (every point earning event)
# ============================
class PointsLog(db.Model):
    __tablename__ = "points_log"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    action      = db.Column(db.String(100), nullable=False)   # e.g. "quiz_completed"
    points      = db.Column(db.Integer, nullable=False)        # points earned
    earned_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<PointsLog user={self.user_id} action={self.action} points={self.points}>"


# ============================
# Streak
# ============================
class Streak(db.Model):
    __tablename__ = "streaks"

    id              = db.Column(db.Integer, primary_key=True)
    user_id         = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    current_streak  = db.Column(db.Integer, default=0)
    longest_streak  = db.Column(db.Integer, default=0)
    last_active     = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Streak user={self.user_id} current={self.current_streak}>"


# ============================
# Quiz History
# ============================
class QuizHistory(db.Model):
    __tablename__ = "quiz_history"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject     = db.Column(db.String(50), nullable=False)
    chapter     = db.Column(db.String(100), nullable=True)
    score       = db.Column(db.Integer, nullable=False)        # e.g. 7 out of 10
    total       = db.Column(db.Integer, nullable=False)        # e.g. 10
    taken_at    = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<QuizHistory user={self.user_id} subject={self.subject} score={self.score}/{self.total}>"


# ============================
# Flashcard Session
# ============================
class FlashcardSession(db.Model):
    __tablename__ = "flashcard_sessions"

    id              = db.Column(db.Integer, primary_key=True)
    user_id         = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject         = db.Column(db.String(50), nullable=False)
    class_level     = db.Column(db.String(10), nullable=True)
    chapter         = db.Column(db.String(100), nullable=False)
    cards_total     = db.Column(db.Integer, nullable=False)
    cards_mastered  = db.Column(db.Integer, default=0)
    completed_at    = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<FlashcardSession user={self.user_id} mastered={self.cards_mastered}/{self.cards_total}>"


# ============================
# Uploaded Material (OCR)
# ============================
class UploadedMaterial(db.Model):
    __tablename__ = "uploaded_materials"

    id              = db.Column(db.Integer, primary_key=True)
    user_id         = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    filename        = db.Column(db.String(255), nullable=False)
    extracted_text  = db.Column(db.Text, nullable=True)        # OCR output
    subject         = db.Column(db.String(50), nullable=True)  # user can tag it
    uploaded_at     = db.Column(db.DateTime, default=datetime.utcnow)
    is_indexed      = db.Column(db.Boolean, default=False)     # has it been added to ChromaDB?

    def __repr__(self):
        return f"<UploadedMaterial user={self.user_id} file={self.filename}>"


# ============================
# Badges
# ============================
class Badge(db.Model):
    __tablename__ = "badges"

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=False)
    icon        = db.Column(db.String(50), nullable=False)     # emoji or icon name
    condition   = db.Column(db.String(100), nullable=False)    # e.g. "quizzes_completed_10"

    def __repr__(self):
        return f"<Badge {self.name}>"


class UserBadge(db.Model):
    __tablename__ = "user_badges"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    badge_id    = db.Column(db.Integer, db.ForeignKey("badges.id"), nullable=False)
    earned_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<UserBadge user={self.user_id} badge={self.badge_id}>"
    
class PracticePaperAttempt(db.Model):
    __tablename__ = "practice_paper_attempts"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    subject      = db.Column(db.String(50), nullable=False)
    class_level  = db.Column(db.String(10), nullable=True)
    chapter      = db.Column(db.String(100), nullable=True)
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<PracticePaperAttempt user={self.user_id} subject={self.subject}>"


# ============================
# Badge Seed Data
# (Run once to populate badges table)
# ============================
def seed_badges():
    badges = [
        Badge(name="First Step",        description="Asked your first doubt",             icon="🎯", condition="doubts_asked_1"),
        Badge(name="Quiz Starter",      description="Completed your first quiz",          icon="🧠", condition="quizzes_completed_1"),
        Badge(name="Quiz Master",       description="Completed 10 quizzes",               icon="🏆", condition="quizzes_completed_10"),
        Badge(name="Flashcard Fan",     description="Mastered 50 flashcards",             icon="🃏", condition="flashcards_mastered_50"),
        Badge(name="Week Warrior",      description="Studied 7 days in a row",            icon="🔥", condition="streak_7"),
        Badge(name="Month Champion",    description="Studied 30 days in a row",           icon="👑", condition="streak_30"),
        Badge(name="Upload Scholar",    description="Uploaded your first study material", icon="📤", condition="uploads_1"),
        Badge(name="Centurion",         description="Earned 100 points",                  icon="💯", condition="points_100"),
    ]

    for badge in badges:
        existing = Badge.query.filter_by(name=badge.name).first()
        if not existing:
            db.session.add(badge)
    db.session.commit()
    print("Badges seeded successfully.")