"""
routes/auth.py - Authentication routes
Handles login (all roles), student registration, and logout
"""

import os
import uuid
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from config import Config
from utils.db import get_db
from utils.auth_helpers import (
    hash_password, verify_password, validate_password,
    generate_username, validate_reg_number
)

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/')
def index():
    """Redirect root to login page."""
    if 'user' in session:
        role = session['user'].get('role')
        if role == 'student':
            return redirect(url_for('student.dashboard'))
        elif role == 'doctor':
            return redirect(url_for('doctor.dashboard'))
        elif role == 'hod':
            return redirect(url_for('hod.dashboard'))
    return redirect(url_for('auth.login'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Unified login page for all roles (student, doctor, HOD).
    Checks credentials against:
    1. Doctor credentials (from .env)
    2. HOD credentials (from .env)
    3. Student credentials (from MongoDB users collection)
    """
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Please enter both username and password.', 'danger')
            return render_template('login.html')
        
        # 1. Check Doctor credentials
        doctor_creds = Config.DOCTOR_CREDENTIALS
        if username == doctor_creds['username'] and password == doctor_creds['password']:
            session['user'] = {
                'username': username,
                'role': 'doctor',
                'full_name': 'Campus Doctor'
            }
            flash('Welcome, Campus Doctor!', 'success')
            return redirect(url_for('doctor.dashboard'))
        
        # 2. Check HOD credentials (iterate all departments)
        for key, hod in Config.HOD_CREDENTIALS.items():
            if username == hod['username'] and password == hod['password']:
                session['user'] = {
                    'username': username,
                    'role': 'hod',
                    'full_name': f"HOD - {hod['department']}",
                    'faculty': hod['faculty'],
                    'department': hod['department'],
                    'hod_key': key
                }
                flash(f"Welcome, HOD of {hod['department']}!", 'success')
                return redirect(url_for('hod.dashboard'))
        
        # 3. Check Student credentials (from MongoDB)
        db = get_db()
        student = db.users.find_one({'username': username})
        if student and verify_password(password, student['password']):
            session['user'] = {
                'username': student['username'],
                'role': 'student',
                'full_name': student['full_name'],
                'reg_number': student['reg_number'],
                'index_number': student['index_number'],
                'study_year': student['study_year'],
                'faculty': student['faculty'],
                'department': student['department']
            }
            flash(f"Welcome, {student['full_name']}!", 'success')
            return redirect(url_for('student.dashboard'))
        
        # No match found
        flash('Invalid username or password.', 'danger')
    
    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    Student registration with ID verification.
    Creates a pending registration that HOD must approve.
    """
    if request.method == 'POST':
        # Gather form data
        reg_number = request.form.get('reg_number', '').strip()
        index_number = request.form.get('index_number', '').strip()
        full_name = request.form.get('full_name', '').strip()
        study_year = request.form.get('study_year', '').strip()
        faculty = request.form.get('faculty', '').strip()
        department = request.form.get('department', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        
        # Validate registration number format
        is_valid, error = validate_reg_number(reg_number)
        if not is_valid:
            flash(error, 'danger')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        # Validate password
        is_valid, error = validate_password(password)
        if not is_valid:
            flash(error, 'danger')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        # Check passwords match
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        # Validate required fields
        if not all([reg_number, index_number, full_name, study_year, faculty, department]):
            flash('All fields are required.', 'danger')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        # Validate faculty-department combination
        if faculty not in Config.FACULTY_DEPARTMENTS:
            flash('Invalid faculty selected.', 'danger')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        # Check department exists in the selected faculty (new dict structure)
        valid_dept_names = [d['name'] for d in Config.FACULTY_DEPARTMENTS.get(faculty, [])]
        if department not in valid_dept_names:
            flash('Invalid department for selected faculty.', 'danger')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        # Generate username
        username = generate_username(reg_number)
        
        # Check if username already exists
        db = get_db()
        if db.users.find_one({'username': username}):
            flash('An account with this registration number already exists.', 'danger')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        if db.pending_registrations.find_one({'username': username, 'status': 'pending'}):
            flash('A registration request is already pending for this registration number.', 'warning')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        # Handle ID card uploads (front and back)
        id_front = request.files.get('id_front')
        id_back = request.files.get('id_back')
        
        if not id_front or id_front.filename == '':
            flash('Please upload the front side of your student ID.', 'danger')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        if not id_back or id_back.filename == '':
            flash('Please upload the back side of your student ID.', 'danger')
            return render_template('register.html', form_data=request.form, faculties=Config.FACULTY_DEPARTMENTS)
        
        # Save ID images
        upload_folder = Config.UPLOAD_FOLDER
        os.makedirs(upload_folder, exist_ok=True)
        
        # Generate unique filenames
        front_ext = id_front.filename.rsplit('.', 1)[1].lower() if '.' in id_front.filename else 'jpg'
        back_ext = id_back.filename.rsplit('.', 1)[1].lower() if '.' in id_back.filename else 'jpg'
        
        front_filename = f"id_front_{username}_{uuid.uuid4().hex[:8]}.{front_ext}"
        back_filename = f"id_back_{username}_{uuid.uuid4().hex[:8]}.{back_ext}"
        
        id_front.save(os.path.join(upload_folder, front_filename))
        id_back.save(os.path.join(upload_folder, back_filename))
        
        # Create pending registration
        pending_reg = {
            'username': username,
            'password': hash_password(password),
            'full_name': full_name,
            'reg_number': reg_number,
            'index_number': index_number,
            'study_year': study_year,
            'faculty': faculty,
            'department': department,
            'id_front': front_filename,
            'id_back': back_filename,
            'status': 'pending',
            'created_at': datetime.utcnow()
        }
        
        db.pending_registrations.insert_one(pending_reg)
        
        # Find the appropriate HOD and send notification
        hod_username = _get_hod_username(faculty, department)
        if hod_username:
            db.notifications.insert_one({
                'recipient': hod_username,
                'message': f"New student registration request from {full_name} ({username}). Please verify their student ID.",
                'type': 'registration',
                'reference_username': username,
                'is_read': False,
                'created_at': datetime.utcnow()
            })
        
        flash(f'Registration submitted successfully! Your username will be: {username}. Please wait for HOD approval before logging in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('register.html', form_data={}, faculties=Config.FACULTY_DEPARTMENTS)


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """
    Forgot password flow (2-step):
    Step 1: Verify identity using registration number + index number
    Step 2: Set a new password
    """
    if request.method == 'POST':
        step = request.form.get('step', 'verify')
        db = get_db()
        
        if step == 'verify':
            reg_number = request.form.get('reg_number', '').strip()
            index_number = request.form.get('index_number', '').strip()
            
            if not reg_number or not index_number:
                flash('Please enter both Registration Number and Index Number.', 'danger')
                return render_template('forgot_password.html', step='verify')
            
            # Find user by reg_number AND index_number
            user = db.users.find_one({
                'reg_number': reg_number,
                'index_number': index_number
            })
            
            if not user:
                flash('No account found with that Registration Number and Index Number combination.', 'danger')
                return render_template('forgot_password.html', step='verify')
            
            # Identity verified — show reset form
            return render_template('forgot_password.html',
                step='reset',
                username=user['username'],
                full_name=user['full_name']
            )
        
        elif step == 'reset':
            username = request.form.get('username', '').strip()
            new_password = request.form.get('new_password', '').strip()
            confirm_password = request.form.get('confirm_password', '').strip()
            
            if not username or not new_password:
                flash('Missing required fields.', 'danger')
                return render_template('forgot_password.html', step='verify')
            
            # Validate password strength
            is_valid, error = validate_password(new_password)
            if not is_valid:
                flash(error, 'danger')
                user = db.users.find_one({'username': username})
                return render_template('forgot_password.html',
                    step='reset',
                    username=username,
                    full_name=user['full_name'] if user else ''
                )
            
            if new_password != confirm_password:
                flash('Passwords do not match.', 'danger')
                user = db.users.find_one({'username': username})
                return render_template('forgot_password.html',
                    step='reset',
                    username=username,
                    full_name=user['full_name'] if user else ''
                )
            
            # Update password
            db.users.update_one(
                {'username': username},
                {'$set': {'password': hash_password(new_password)}}
            )
            
            flash('Password reset successfully! You can now log in with your new password.', 'success')
            return redirect(url_for('auth.login'))
    
    return render_template('forgot_password.html', step='verify')


@auth_bp.route('/logout')
def logout():
    """Clear session and redirect to login."""
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))


def _get_hod_username(faculty, department):
    """
    Find the HOD username for a given faculty and department.
    
    Args:
        faculty (str): Faculty name (e.g., 'FAS')
        department (str): Department name (e.g., 'Computer Science')
        
    Returns:
        str: HOD username or None
    """
    for key, hod in Config.HOD_CREDENTIALS.items():
        if hod['faculty'] == faculty and hod['department'] == department:
            return hod['username']
    return None
