"""
config.py - Configuration loader for Campus Medical Report System
Loads all settings from .env file — no hardcoded credentials
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'fallback-secret-key-change-me')
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/campus_medical')
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB max file upload
    
    # Allowed file extensions for medical documents
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}
    
    # Doctor credentials (loaded from .env)
    DOCTOR_CREDENTIALS = {
        'username': os.getenv('DOCTOR_USERNAME', ''),
        'password': os.getenv('DOCTOR_PASSWORD', '')
    }
    
    # HOD Credentials with Faculty and Department mapping (loaded from .env)
    HOD_CREDENTIALS = {
        'FAS_CS': {
            'username': os.getenv('HOD_FAS_CS_USERNAME', ''),
            'password': os.getenv('HOD_FAS_CS_PASSWORD', ''),
            'faculty': os.getenv('HOD_FAS_CS_FACULTY', 'FAS'),
            'department': os.getenv('HOD_FAS_CS_DEPARTMENT', 'Computer Science')
        },
        'FAS_PS': {
            'username': os.getenv('HOD_FAS_PS_USERNAME', ''),
            'password': os.getenv('HOD_FAS_PS_PASSWORD', ''),
            'faculty': os.getenv('HOD_FAS_PS_FACULTY', 'FAS'),
            'department': os.getenv('HOD_FAS_PS_DEPARTMENT', 'Physical Science')
        },
        'FCBS_BMS': {
            'username': os.getenv('HOD_FCBS_BMS_USERNAME', ''),
            'password': os.getenv('HOD_FCBS_BMS_PASSWORD', ''),
            'faculty': os.getenv('HOD_FCBS_BMS_FACULTY', 'FCBS'),
            'department': os.getenv('HOD_FCBS_BMS_DEPARTMENT', 'Business and Management Studies')
        },
        'FCBS_LCS': {
            'username': os.getenv('HOD_FCBS_LCS_USERNAME', ''),
            'password': os.getenv('HOD_FCBS_LCS_PASSWORD', ''),
            'faculty': os.getenv('HOD_FCBS_LCS_FACULTY', 'FCBS'),
            'department': os.getenv('HOD_FCBS_LCS_DEPARTMENT', 'Languages and Communication Studies')
        },
        'Siddha_SM': {
            'username': os.getenv('HOD_SIDDHA_SM_USERNAME', ''),
            'password': os.getenv('HOD_SIDDHA_SM_PASSWORD', ''),
            'faculty': os.getenv('HOD_SIDDHA_SM_FACULTY', 'Siddha'),
            'department': os.getenv('HOD_SIDDHA_SM_DEPARTMENT', 'Siddha Medicine')
        }
    }
    
    # Faculty-Department mapping for dropdown cascading
    # Each department has: full name, department code (used in registration number)
    FACULTY_DEPARTMENTS = {
        'FAS': [
            {'name': 'Computer Science', 'code': 'COM'},
            {'name': 'Physical Science', 'code': 'PS'}
        ],
        'FCBS': [
            {'name': 'Languages and Communication Studies', 'code': 'LCS'},
            {'name': 'Business and Management Studies', 'code': 'BMS'}
        ],
        'Siddha': [
            {'name': 'Siddha Medicine', 'code': 'SM'}
        ]
    }
    
    # Department code → department name mapping (for reg number validation)
    DEPT_CODE_MAP = {
        'COM': {'name': 'Computer Science', 'faculty': 'FAS'},
        'PS': {'name': 'Physical Science', 'faculty': 'FAS'},
        'BMS': {'name': 'Business and Management Studies', 'faculty': 'FCBS'},
        'LCS': {'name': 'Languages and Communication Studies', 'faculty': 'FCBS'},
        'SM': {'name': 'Siddha Medicine', 'faculty': 'Siddha'}
    }
