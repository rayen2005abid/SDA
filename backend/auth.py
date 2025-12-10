"""
Medical Appointment System - Authentication
Simple password hashing and validation
(In production, use bcrypt or similar)
"""

import hashlib


def hash_password(password):
    """
    Simple password hashing using SHA-256
    NOTE: In production, use bcrypt or argon2!
    This is simplified for learning purposes.
    """
    return hashlib.sha256(password.encode()).hexdigest()



def check_password(plain_password, hashed_password):
    """Check if password matches the stored hash"""
    return hash_password(plain_password) == hashed_password


def validate_email(email):
    """Basic email validation"""
    if '@' not in email or '.' not in email:
        return False
    return True


def validate_password_strength(password):
    """
    Basic password strength validation
    Returns: (is_valid, error_message)
    """
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    
    return True, "Password is valid"


def validate_registration_data(data, role):
    """
    Validate registration data
    Returns: (is_valid, error_message)
    """
    # Check required fields
    required_fields = ['email', 'password', 'name']
    
    if role == 'doctor':
        required_fields.append('specialty')
    
    for field in required_fields:
        if field not in data or not data[field]:
            return False, f"Missing required field: {field}"
    
    # Validate email
    if not validate_email(data['email']):
        return False, "Invalid email format"
    
    # Validate password
    is_valid, message = validate_password_strength(data['password'])
    if not is_valid:
        return False, message
    
    return True, "Validation successful"
