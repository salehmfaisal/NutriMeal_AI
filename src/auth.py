"""Signup / login logic with bcrypt password hashing."""

import re

import bcrypt

from src import db_utils

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def password_strength_errors(password: str, confirm: str) -> list:
    errors = []
    if len(password) < 8:
        errors.append("Password must be at least 8 characters.")
    if not any(c.isupper() for c in password):
        errors.append("Password must contain at least one uppercase letter.")
    if not any(c.isdigit() for c in password):
        errors.append("Password must contain at least one number.")
    if password != confirm:
        errors.append("Passwords do not match.")
    return errors


def sign_up(username: str, email: str, password: str, confirm: str):
    """Returns (success, message_or_user_id)."""
    username = username.strip()
    email = email.strip().lower()

    if not USERNAME_RE.match(username):
        return False, "Username must be 3-20 characters (letters, numbers, underscore only)."
    if not EMAIL_RE.match(email):
        return False, "Please enter a valid email address."

    strength_errors = password_strength_errors(password, confirm)
    if strength_errors:
        return False, " ".join(strength_errors)

    if db_utils.username_exists(username):
        return False, "That username is already taken."
    if db_utils.email_exists(email):
        return False, "An account with that email already exists."

    password_hash = hash_password(password)
    user_id = db_utils.create_user(username, email, password_hash)
    return True, user_id


def log_in(username: str, password: str):
    """Returns (success, user_dict_or_message)."""
    user = db_utils.get_user_by_username(username.strip())
    if user is None:
        return False, "No account found with that username."
    if not verify_password(password, user["password_hash"]):
        return False, "Incorrect password."
    return True, user
