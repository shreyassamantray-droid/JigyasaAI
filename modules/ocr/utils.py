import os
from config import ALLOWED_EXTENSIONS, UPLOAD_FOLDER


# ============================
# File Validation
# ============================

def allowed_file(filename: str) -> bool:
    """Checks if the uploaded file has an allowed extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_file_extension(filename: str) -> str:
    """Returns the file extension in lowercase."""
    return filename.rsplit(".", 1)[1].lower() if "." in filename else ""


def validate_upload(file) -> tuple[bool, str]:
    """
    Validates an uploaded file.
    Returns (is_valid, error_message)
    """
    if not file:
        return False, "No file provided."

    if file.filename == "":
        return False, "No file selected."

    if not allowed_file(file.filename):
        return False, f"File type not allowed. Supported types: {', '.join(ALLOWED_EXTENSIONS)}"

    return True, ""


def get_upload_path(filename: str) -> str:
    """Returns the full path where the file should be saved."""
    return os.path.join(UPLOAD_FOLDER, filename)


def secure_filename_custom(filename: str, user_id: int) -> str:
    """
    Creates a safe, unique filename by prefixing with user_id.
    Removes any path separators to prevent directory traversal attacks.
    e.g. "my notes.jpg" → "user_1_my_notes.jpg"
    """
    # Remove any path components
    filename = os.path.basename(filename)
    # Replace spaces with underscores
    filename = filename.replace(" ", "_")
    # Prefix with user_id for uniqueness
    return f"user_{user_id}_{filename}"
