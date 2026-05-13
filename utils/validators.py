"""
utils/validators.py - Input validation utilities
Handles date validation (14-day rule), file type checking, etc.
"""

import os
from datetime import datetime, timedelta
from config import Config


def validate_dates(medical_given_date_str, leave_from_str, leave_to_str):
    """
    Validate medical report dates according to business rules:
    1. leave_to must be before or equal to the submission date (today)
    2. The difference between submission date (today) and medical_given_date must be <= 14 days
    3. leave_from must be <= leave_to
    4. medical_given_date must be <= leave_from (medical given before or on leave start)
    
    Args:
        medical_given_date_str (str): Date the medical was given (YYYY-MM-DD)
        leave_from_str (str): Leave start date (YYYY-MM-DD)
        leave_to_str (str): Leave end date (YYYY-MM-DD)
        
    Returns:
        tuple: (is_valid: bool, error_message: str or None, parsed_dates: dict or None)
    """
    try:
        medical_given_date = datetime.strptime(medical_given_date_str, '%Y-%m-%d').date()
        leave_from = datetime.strptime(leave_from_str, '%Y-%m-%d').date()
        leave_to = datetime.strptime(leave_to_str, '%Y-%m-%d').date()
        today = datetime.now().date()
    except (ValueError, TypeError):
        return False, "Invalid date format. Please use YYYY-MM-DD.", None
    
    # Rule 1: leave_to must not be after today (submission date)
    if leave_to > today:
        return False, "Leave end date cannot be after today's date.", None
    
    # Rule 2: Submission date - medical_given_date must be <= 14 days
    days_diff = (today - medical_given_date).days
    if days_diff > 14:
        return False, f"Medical report must be submitted within 14 days of the medical given date. Current difference: {days_diff} days.", None
    
    # Rule 3: medical_given_date must not be in the future
    if medical_given_date > today:
        return False, "Medical given date cannot be in the future.", None
    
    # Rule 4: leave_from must be before or equal to leave_to
    if leave_from > leave_to:
        return False, "Leave start date must be before or equal to leave end date.", None
    
    # Calculate leave duration
    leave_days = (leave_to - leave_from).days + 1  # Include both start and end dates
    
    return True, None, {
        'medical_given_date': medical_given_date,
        'leave_from': leave_from,
        'leave_to': leave_to,
        'leave_days': leave_days,
        'days_since_medical': days_diff
    }


def allowed_file(filename):
    """
    Check if the uploaded file has an allowed extension.
    
    Args:
        filename (str): Name of the uploaded file
        
    Returns:
        bool: True if file extension is allowed
    """
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in Config.ALLOWED_EXTENSIONS


def validate_file_upload(file):
    """
    Validate an uploaded file for type and presence.
    
    Args:
        file: Flask FileStorage object
        
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    if not file or file.filename == '':
        return False, "No file selected. Please upload a medical document."
    
    if not allowed_file(file.filename):
        allowed = ', '.join(Config.ALLOWED_EXTENSIONS)
        return False, f"Invalid file type. Allowed formats: {allowed}"
    
    return True, None
