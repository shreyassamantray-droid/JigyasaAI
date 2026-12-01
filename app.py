from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import FLASK_SECRET_KEY, FLASK_DEBUG, UPLOAD_FOLDER, MAX_CONTENT_LENGTH, JWT_ACCESS_TOKEN_EXPIRES
from database.models import db

def create_app():
    app = Flask(__name__)
    app.config["PROPAGATE_EXCEPTIONS"]       = True
    app.config["SECRET_KEY"]                 = FLASK_SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"]    = "sqlite:///jigyasa.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"]             = FLASK_SECRET_KEY
    app.config["JWT_ACCESS_TOKEN_EXPIRES"]   = JWT_ACCESS_TOKEN_EXPIRES
    app.config["UPLOAD_FOLDER"]              = UPLOAD_FOLDER
    app.config["MAX_CONTENT_LENGTH"]         = MAX_CONTENT_LENGTH

    CORS(app)
    JWTManager(app)
    db.init_app(app)

    @app.after_request
    def add_cors_headers(response):
        response.headers["Access-Control-Allow-Origin"]  = "*"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        return response

    from modules.auth.routes import auth_bp
    from modules.doubt_solver.routes import doubt_bp
    from modules.ocr.routes import ocr_bp
    from modules.quizzes.routes import quizzes_bp
    from modules.flashcards.routes import flashcard_bp
    from modules.practice_papers.routes import paper_bp
    from modules.gamification.routes import gamification_bp

    app.register_blueprint(auth_bp,         url_prefix="/api/auth")
    app.register_blueprint(doubt_bp,        url_prefix="/api/doubt")
    app.register_blueprint(ocr_bp,          url_prefix="/api/ocr")
    app.register_blueprint(quizzes_bp,      url_prefix="/api/quizzes")
    app.register_blueprint(flashcard_bp,    url_prefix="/api/flashcard")
    app.register_blueprint(paper_bp,        url_prefix="/api/paper")
    app.register_blueprint(gamification_bp, url_prefix="/api/gamification")

    with app.app_context():
        db.create_all()
        from database.models import seed_badges
        seed_badges()

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=FLASK_DEBUG)