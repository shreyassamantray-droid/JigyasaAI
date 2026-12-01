import bcrypt


# ============================
# Password Hashing
# ============================

def hash_password(plain_password: str) -> str:
    """Hash a plain text password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check if a plain text password matches the stored hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


# ============================
# Input Validation
# ============================

def validate_signup_input(data: dict) -> tuple[bool, str]:
    """
    Validates signup form data.
    Returns (is_valid, error_message)
    """
    required_fields = ["name", "email", "password", "class_level", "language", "subjects"]

    for field in required_fields:
        if field not in data or not data[field]:
            return False, f"'{field}' is required."

    if len(data["password"]) < 6:
        return False, "Password must be at least 6 characters."

    if "@" not in data["email"]:
        return False, "Please enter a valid email address."

    if data["language"] not in ["en", "hi", "as"]:
        return False, "Language must be one of: en, hi, as."

    if not isinstance(data["subjects"], list) or len(data["subjects"]) == 0:
        return False, "Please select at least one subject."

    return True, ""


def validate_login_input(data: dict) -> tuple[bool, str]:
    """
    Validates login form data.
    Returns (is_valid, error_message)
    """
    if "email" not in data or not data["email"]:
        return False, "Email is required."

    if "password" not in data or not data["password"]:
        return False, "Password is required."

    return True, ""
