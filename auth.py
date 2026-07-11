import hashlib
import os
import secrets
import database

def hash_password(password: str) -> str:
    """Hashes a password using PBKDF2 with SHA-256 and a random salt."""
    salt = secrets.token_hex(16)
    # Perform 100,000 iterations of PBKDF2 SHA256
    pwdhash = hashlib.pbkdf2_hmac(
        'sha256', 
        password.encode('utf-8'), 
        salt.encode('utf-8'), 
        100000
    ).hex()
    return f"{salt}${pwdhash}"

def verify_password(password: str, stored_hash: str) -> bool:
    """Verifies a password against the stored salt and hash."""
    try:
        salt, pwdhash = stored_hash.split('$')
        new_hash = hashlib.pbkdf2_hmac(
            'sha256', 
            password.encode('utf-8'), 
            salt.encode('utf-8'), 
            100000
        ).hex()
        return secrets.compare_digest(pwdhash, new_hash)
    except (ValueError, AttributeError):
        return False

def register_user(username, password):
    """
    Registers a new user. 
    Returns (success_boolean, status_message).
    """
    username = username.strip()
    if not username:
        return False, "Username cannot be empty."
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
        
    # Check if user already exists
    existing = database.get_user(username)
    if existing:
        return False, f"Username '{username}' is already taken."
        
    # Hash and save
    pwd_hash = hash_password(password)
    success = database.add_user(username, pwd_hash)
    if success:
        return True, "Registration successful!"
    return False, "Database error during registration."

def login_user(username, password):
    """
    Authenticates a user.
    Returns (user_row, status_message) where user_row is sqlite3.Row dict or None.
    """
    username = username.strip()
    if not username or not password:
        return None, "Please fill in all fields."
        
    user = database.get_user(username)
    if not user:
        return None, "Invalid username or password."
        
    if verify_password(password, user["password_hash"]):
        return dict(user), "Login successful!"
    else:
        return None, "Invalid username or password."
