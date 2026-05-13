"""
utils/auth_helpers.py - Authentication helper functions
Handles password hashing, validation, and route protection decorators
"""

import re
from functools import wraps
from flask import session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(password):
    """
    Hash a password using Werkzeug's secure hashing.
    
    Args:
        password (str): Plain text password
        
    Returns:
        str: Hashed password string
    """
    return generate_password_hash(password, method='pbkdf2:sha256')


def verify_password(password, hashed):
    """
    Verify a password against its hash.
    
    Args:
        password (str): Plain text password to check
        hashed (str): Previously hashed password
        
    Returns:
        bool: True if password matches
    """
    return check_password_hash(hashed, password)


def validate_password(password):
    """
    Validate password meets security requirements:
    - Minimum 8 characters
    - At least 1 uppercase letter
    - At least 1 special symbol
    
    Args:
        password (str): Password to validate
        
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least 1 uppercase letter."
    
    if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]', password):
        return False, "Password must contain at least 1 special symbol."
    
    return True, None


def generate_username(reg_number):
    """
    Auto-generate username from registration number.
    Example: EUSL/TC/IS/2021/COM/66 → 2021COM66
    
    Args:
        reg_number (str): Full registration number
        
    Returns:
        str: Generated username
    """
    # Split by '/' and extract year, department code, and number
    parts = reg_number.strip().split('/')
    if len(parts) >= 6:
        year = parts[3]      # e.g., 2021
        dept = parts[4]      # e.g., COM
        number = parts[5]    # e.g., 66
        return f"{year}{dept}{number}"
    return reg_number  # Fallback: return as-is


def validate_reg_number(reg_number):
    """
    Validate registration number format: EUSL/TC/IS/YYYY/DEPT_CODE/NN
    Also validates that DEPT_CODE is a known department code.
    
    Valid codes: COM (Computer Science), PS (Physical Science), 
                 BMS (Business Management), LCS (Languages & Comm), SM (Siddha Medicine)
    
    Args:
        reg_number (str): Registration number to validate
        
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    from config import Config
    
    pattern = r'^EUSL/TC/IS/\d{4}/[A-Z]+/\d+$'
    if not re.match(pattern, reg_number.strip()):
        return False, "Registration number must follow format: EUSL/TC/IS/YYYY/DEPT/NN (e.g., EUSL/TC/IS/2021/COM/66)"
    
    # Extract department code and validate it
    parts = reg_number.strip().split('/')
    dept_code = parts[4]
    valid_codes = list(Config.DEPT_CODE_MAP.keys())
    
    if dept_code not in valid_codes:
        return False, f"Invalid department code '{dept_code}' in registration number. Valid codes: {', '.join(valid_codes)}"
    
    return True, None


def login_required(role=None):
    """
    Decorator to protect routes that require authentication.
    Optionally checks for a specific role.
    
    Args:
        role (str, optional): Required role ('student', 'doctor', 'hod')
        
    Usage:
        @login_required('student')
        def student_dashboard():
            ...
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Check if user is logged in
            if 'user' not in session:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            
            # Check role if specified
            if role and session.get('user', {}).get('role') != role:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('auth.login'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
