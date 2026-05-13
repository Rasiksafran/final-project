"""
routes/student.py - Student routes
Handles student dashboard and medical report submission
"""

import os
import uuid
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from bson import ObjectId
from config import Config
from utils.db import get_db
from utils.auth_helpers import login_required
from utils.validators import validate_dates, validate_file_upload

student_bp = Blueprint('student', __name__, url_prefix='/student')


@student_bp.route('/dashboard')
@login_required('student')
def dashboard():
    """
    Student dashboard showing:
    - Student info card
    - List of submitted reports with status badges
    - Notification count
    """
    db = get_db()
    user = session['user']
    
    # Fetch all reports by this student, newest first
    reports = list(db.reports.find(
        {'student_username': user['username']}
    ).sort('submitted_at', -1))
    
    # Fetch unread notifications (for badge count)
    notifications = list(db.notifications.find(
        {'recipient': user['username'], 'is_read': False}
    ).sort('created_at', -1))
    
    notification_count = len(notifications)
    
    # Fetch ALL notifications (read + unread) for the full notification section
    all_notifications = list(db.notifications.find(
        {'recipient': user['username']}
    ).sort('created_at', -1).limit(50))
    
    return render_template(
        'student/dashboard.html',
        user=user,
        reports=reports,
        notifications=notifications,
        all_notifications=all_notifications,
        notification_count=notification_count
    )


@student_bp.route('/submit-report', methods=['GET', 'POST'])
@login_required('student')
def submit_report():
    """
    Medical report submission form.
    Auto-fills student info, validates dates (14-day rule), handles file upload.
    """
    user = session['user']
    
    if request.method == 'POST':
        db = get_db()
        
        # Get form data
        medical_given_date = request.form.get('medical_given_date', '').strip()
        leave_from = request.form.get('leave_from', '').strip()
        leave_to = request.form.get('leave_to', '').strip()
        medical_file = request.files.get('medical_file')
        
        # Validate dates
        is_valid, error, date_info = validate_dates(medical_given_date, leave_from, leave_to)
        if not is_valid:
            flash(error, 'danger')
            return render_template('student/submit_report.html', user=user, form_data=request.form)
        
        # Validate file upload
        is_valid, error = validate_file_upload(medical_file)
        if not is_valid:
            flash(error, 'danger')
            return render_template('student/submit_report.html', user=user, form_data=request.form)
        
        # Save file
        upload_folder = Config.UPLOAD_FOLDER
        os.makedirs(upload_folder, exist_ok=True)
        
        file_ext = medical_file.filename.rsplit('.', 1)[1].lower()
        filename = f"medical_{user['username']}_{uuid.uuid4().hex[:8]}.{file_ext}"
        medical_file.save(os.path.join(upload_folder, filename))
        
        # Create report document
        report = {
            'student_username': user['username'],
            'student_name': user['full_name'],
            'reg_number': user.get('reg_number', ''),
            'index_number': user.get('index_number', ''),
            'study_year': user['study_year'],
            'faculty': user['faculty'],
            'department': user['department'],
            'medical_file': filename,
            'medical_given_date': medical_given_date,
            'leave_from': leave_from,
            'leave_to': leave_to,
            'leave_days': date_info['leave_days'],
            'submitted_at': datetime.utcnow(),
            'status': 'pending',
            'doctor_action': {
                'action': None,
                'reason': None,
                'acted_at': None
            },
            'hod_action': {
                'action': None,
                'reason': None,
                'acted_at': None
            }
        }
        
        db.reports.insert_one(report)
        
        # Notify doctor about new submission
        db.notifications.insert_one({
            'recipient': Config.DOCTOR_CREDENTIALS['username'],
            'message': f"New medical report submitted by {user['full_name']} ({user['username']}).",
            'type': 'report_submitted',
            'is_read': False,
            'created_at': datetime.utcnow()
        })
        
        flash('Medical report submitted successfully! Waiting for doctor review.', 'success')
        return redirect(url_for('student.dashboard'))
    
    # Fetch notifications for navbar
    db = get_db()
    notification_count = db.notifications.count_documents(
        {'recipient': user['username'], 'is_read': False}
    )
    
    return render_template(
        'student/submit_report.html',
        user=user,
        form_data={},
        notification_count=notification_count
    )
