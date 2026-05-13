"""
routes/doctor.py - Campus Doctor routes
Handles viewing, filtering, approving, and rejecting medical reports
"""

from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, send_from_directory
from bson import ObjectId
from config import Config
from utils.db import get_db
from utils.auth_helpers import login_required

doctor_bp = Blueprint('doctor', __name__, url_prefix='/doctor')


def _get_hod_username(faculty, department):
    """Find the HOD username for a given faculty and department."""
    for key, hod in Config.HOD_CREDENTIALS.items():
        if hod['faculty'] == faculty and hod['department'] == department:
            return hod['username']
    return None


@doctor_bp.route('/dashboard')
@login_required('doctor')
def dashboard():
    """Doctor dashboard with filters and reports table."""
    db = get_db()
    user = session['user']

    filter_year = request.args.get('study_year', '')
    filter_faculty = request.args.get('faculty', '')
    filter_status = request.args.get('status', '')

    query = {}
    if filter_year:
        query['study_year'] = filter_year
    if filter_faculty:
        query['faculty'] = filter_faculty
    if filter_status:
        query['status'] = filter_status

    reports = list(db.reports.find(query).sort('submitted_at', -1))
    all_years = db.reports.distinct('study_year')
    all_faculties = db.reports.distinct('faculty')

    notifications = list(db.notifications.find(
        {'recipient': user['username'], 'is_read': False}
    ).sort('created_at', -1))

    return render_template('doctor/dashboard.html',
        user=user, reports=reports,
        notifications=notifications,
        notification_count=len(notifications),
        filter_year=filter_year,
        filter_faculty=filter_faculty,
        filter_status=filter_status,
        all_years=sorted(all_years),
        all_faculties=sorted(all_faculties))


@doctor_bp.route('/approve/<report_id>', methods=['POST'])
@login_required('doctor')
def approve_report(report_id):
    """Approve a report and forward to HOD."""
    db = get_db()
    try:
        report = db.reports.find_one({'_id': ObjectId(report_id)})
    except Exception:
        flash('Invalid report ID.', 'danger')
        return redirect(url_for('doctor.dashboard'))

    if not report or report['status'] != 'pending':
        flash('Report not found or already processed.', 'warning')
        return redirect(url_for('doctor.dashboard'))

    db.reports.update_one({'_id': ObjectId(report_id)}, {'$set': {
        'status': 'doctor_approved',
        'doctor_action': {
            'action': 'approved', 'reason': None,
            'acted_at': datetime.utcnow()
        }
    }})

    # Notify student
    db.notifications.insert_one({
        'recipient': report['student_username'],
        'message': f"Your medical report (Leave: {report['leave_from']} to {report['leave_to']}) has been approved by the Campus Doctor and forwarded to HOD.",
        'type': 'doctor_approved',
        'report_id': str(report_id),
        'is_read': False, 'created_at': datetime.utcnow()
    })

    # Notify HOD
    hod_username = _get_hod_username(report['faculty'], report['department'])
    if hod_username:
        db.notifications.insert_one({
            'recipient': hod_username,
            'message': f"Medical report from {report['student_name']} ({report['student_username']}) approved by Campus Doctor. Awaiting your review.",
            'type': 'forwarded_to_hod',
            'report_id': str(report_id),
            'is_read': False, 'created_at': datetime.utcnow()
        })

    flash(f"Report from {report['student_name']} approved and forwarded to HOD.", 'success')
    return redirect(url_for('doctor.dashboard'))


@doctor_bp.route('/reject/<report_id>', methods=['POST'])
@login_required('doctor')
def reject_report(report_id):
    """Reject a report with reason — notify student and HOD."""
    db = get_db()
    reason = request.form.get('reason', '').strip()

    if not reason:
        flash('Rejection reason is required.', 'danger')
        return redirect(url_for('doctor.dashboard'))

    try:
        report = db.reports.find_one({'_id': ObjectId(report_id)})
    except Exception:
        flash('Invalid report ID.', 'danger')
        return redirect(url_for('doctor.dashboard'))

    if not report or report['status'] != 'pending':
        flash('Report not found or already processed.', 'warning')
        return redirect(url_for('doctor.dashboard'))

    db.reports.update_one({'_id': ObjectId(report_id)}, {'$set': {
        'status': 'doctor_rejected',
        'doctor_action': {
            'action': 'rejected', 'reason': reason,
            'acted_at': datetime.utcnow()
        }
    }})

    # Notify student
    db.notifications.insert_one({
        'recipient': report['student_username'],
        'message': f"Your medical report (Leave: {report['leave_from']} to {report['leave_to']}) rejected by Campus Doctor. Reason: {reason}",
        'type': 'doctor_rejected',
        'report_id': str(report_id),
        'is_read': False, 'created_at': datetime.utcnow()
    })

    # Notify HOD
    hod_username = _get_hod_username(report['faculty'], report['department'])
    if hod_username:
        db.notifications.insert_one({
            'recipient': hod_username,
            'message': f"Medical report from {report['student_name']} rejected by Campus Doctor. Reason: {reason}",
            'type': 'doctor_rejected_info',
            'report_id': str(report_id),
            'is_read': False, 'created_at': datetime.utcnow()
        })

    flash(f"Report from {report['student_name']} rejected.", 'info')
    return redirect(url_for('doctor.dashboard'))


@doctor_bp.route('/view-file/<filename>')
@login_required('doctor')
def view_file(filename):
    """Serve uploaded medical document."""
    return send_from_directory(Config.UPLOAD_FOLDER, filename)
