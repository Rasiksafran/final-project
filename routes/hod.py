"""
routes/hod.py - HOD (Head of Department) routes
Handles viewing doctor-approved reports, registration approval, and final decisions
"""

from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from bson import ObjectId
from config import Config
from utils.db import get_db
from utils.auth_helpers import login_required

hod_bp = Blueprint('hod', __name__, url_prefix='/hod')


@hod_bp.route('/dashboard')
@login_required('hod')
def dashboard():
    """HOD dashboard: doctor-approved reports for their dept + pending registrations."""
    db = get_db()
    user = session['user']
    faculty = user.get('faculty', '')
    department = user.get('department', '')

    # Fetch doctor-approved reports for this HOD's department
    reports = list(db.reports.find({
        'faculty': faculty,
        'department': department,
        'status': {'$in': ['doctor_approved', 'hod_approved', 'hod_rejected']}
    }).sort('submitted_at', -1))

    # Fetch pending registrations for this department
    pending_regs = list(db.pending_registrations.find({
        'faculty': faculty,
        'department': department,
        'status': 'pending'
    }).sort('created_at', -1))

    # Fetch notifications
    notifications = list(db.notifications.find(
        {'recipient': user['username'], 'is_read': False}
    ).sort('created_at', -1))

    return render_template(
        'hod/dashboard.html',
        user=user,
        reports=reports,
        pending_regs=pending_regs,
        notifications=notifications,
        notification_count=len(notifications)
    )


@hod_bp.route('/approve-report/<report_id>', methods=['POST'])
@login_required('hod')
def approve_report(report_id):
    """HOD approves a doctor-approved report (final approval)."""
    db = get_db()
    try:
        report = db.reports.find_one({'_id': ObjectId(report_id)})
    except Exception:
        flash('Invalid report ID.', 'danger')
        return redirect(url_for('hod.dashboard'))

    if not report or report['status'] != 'doctor_approved':
        flash('Report not found or not ready for HOD approval.', 'warning')
        return redirect(url_for('hod.dashboard'))

    # Update status
    db.reports.update_one({'_id': ObjectId(report_id)}, {'$set': {
        'status': 'hod_approved',
        'hod_action': {'action': 'approved', 'reason': None, 'acted_at': datetime.utcnow()}
    }})

    # Notify student
    db.notifications.insert_one({
        'recipient': report['student_username'],
        'message': f"Your medical report (Leave: {report['leave_from']} to {report['leave_to']}) has been fully approved by the HOD.",
        'type': 'hod_approved', 'report_id': str(report_id),
        'is_read': False, 'created_at': datetime.utcnow()
    })

    # Notify doctor
    db.notifications.insert_one({
        'recipient': Config.DOCTOR_CREDENTIALS['username'],
        'message': f"Medical report from {report['student_name']} has been approved by HOD ({session['user']['department']}).",
        'type': 'hod_approved_info', 'report_id': str(report_id),
        'is_read': False, 'created_at': datetime.utcnow()
    })

    flash(f"Report from {report['student_name']} fully approved.", 'success')
    return redirect(url_for('hod.dashboard'))


@hod_bp.route('/reject-report/<report_id>', methods=['POST'])
@login_required('hod')
def reject_report(report_id):
    """HOD rejects a report with reason — notifies student and doctor."""
    db = get_db()
    reason = request.form.get('reason', '').strip()

    if not reason:
        flash('Rejection reason is required.', 'danger')
        return redirect(url_for('hod.dashboard'))

    try:
        report = db.reports.find_one({'_id': ObjectId(report_id)})
    except Exception:
        flash('Invalid report ID.', 'danger')
        return redirect(url_for('hod.dashboard'))

    if not report or report['status'] != 'doctor_approved':
        flash('Report not found or not ready for HOD review.', 'warning')
        return redirect(url_for('hod.dashboard'))

    db.reports.update_one({'_id': ObjectId(report_id)}, {'$set': {
        'status': 'hod_rejected',
        'hod_action': {'action': 'rejected', 'reason': reason, 'acted_at': datetime.utcnow()}
    }})

    # Notify student
    db.notifications.insert_one({
        'recipient': report['student_username'],
        'message': f"Your medical report (Leave: {report['leave_from']} to {report['leave_to']}) has been rejected by the HOD. Reason: {reason}",
        'type': 'hod_rejected', 'report_id': str(report_id),
        'is_read': False, 'created_at': datetime.utcnow()
    })

    # Notify doctor
    db.notifications.insert_one({
        'recipient': Config.DOCTOR_CREDENTIALS['username'],
        'message': f"Medical report from {report['student_name']} has been rejected by HOD ({session['user']['department']}). Reason: {reason}",
        'type': 'hod_rejected_info', 'report_id': str(report_id),
        'is_read': False, 'created_at': datetime.utcnow()
    })

    flash(f"Report from {report['student_name']} rejected.", 'info')
    return redirect(url_for('hod.dashboard'))


@hod_bp.route('/approve-registration/<reg_id>', methods=['POST'])
@login_required('hod')
def approve_registration(reg_id):
    """HOD approves a student registration — moves to users collection."""
    db = get_db()
    try:
        pending = db.pending_registrations.find_one({'_id': ObjectId(reg_id)})
    except Exception:
        flash('Invalid registration ID.', 'danger')
        return redirect(url_for('hod.dashboard'))

    if not pending or pending['status'] != 'pending':
        flash('Registration not found or already processed.', 'warning')
        return redirect(url_for('hod.dashboard'))

    # Create user account
    user_doc = {
        'username': pending['username'],
        'password': pending['password'],
        'full_name': pending['full_name'],
        'reg_number': pending['reg_number'],
        'index_number': pending['index_number'],
        'study_year': pending['study_year'],
        'faculty': pending['faculty'],
        'department': pending['department'],
        'role': 'student',
        'created_at': datetime.utcnow()
    }
    db.users.insert_one(user_doc)

    # Update pending status
    db.pending_registrations.update_one(
        {'_id': ObjectId(reg_id)},
        {'$set': {'status': 'approved'}}
    )

    flash(f"Registration for {pending['full_name']} approved. Student can now login.", 'success')
    return redirect(url_for('hod.dashboard'))


@hod_bp.route('/reject-registration/<reg_id>', methods=['POST'])
@login_required('hod')
def reject_registration(reg_id):
    """HOD rejects a student registration."""
    db = get_db()
    try:
        pending = db.pending_registrations.find_one({'_id': ObjectId(reg_id)})
    except Exception:
        flash('Invalid registration ID.', 'danger')
        return redirect(url_for('hod.dashboard'))

    if not pending or pending['status'] != 'pending':
        flash('Registration not found or already processed.', 'warning')
        return redirect(url_for('hod.dashboard'))

    db.pending_registrations.update_one(
        {'_id': ObjectId(reg_id)},
        {'$set': {'status': 'rejected'}}
    )

    flash(f"Registration for {pending['full_name']} rejected.", 'info')
    return redirect(url_for('hod.dashboard'))


@hod_bp.route('/view-file/<filename>')
@login_required('hod')
def view_file(filename):
    """Serve uploaded files for viewing."""
    from flask import send_from_directory
    return send_from_directory(Config.UPLOAD_FOLDER, filename)
