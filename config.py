import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================
# Sarvam AI
# ============================
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

# ============================
# Flask
# ============================
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "fallback-dev-key")
FLASK_ENV = os.getenv("FLASK_ENV", "development")
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "True") == "True"

# ============================
# Database
# ============================
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database/jigyasa.db")

# ============================
# File Uploads
# ============================
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads")
MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", 16777216))
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}

# ============================
# ChromaDB
# ============================
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "vector_store/chroma_db")

# ============================
# Languages
# ============================
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "हिंदी",
    "as": "অসমীয়া"
}

# ============================
# Classes & Subjects
# ============================
SUPPORTED_CLASSES = [str(i) for i in range(1, 13)]

SUPPORTED_SUBJECTS = [
    "Mathematics",
    "Science",
    "History",
    "Geography",
    "Civics",
    "Economics",
    "Hindi",
    "English",
    "Assamese"
]

# ============================
# JWT
# ============================
JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)
