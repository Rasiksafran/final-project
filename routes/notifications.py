"""
routes/notifications.py - Notification API routes
Handles fetching and marking notifications as read
"""

from datetime import datetime
from flask import Blueprint, jsonify, session
from bson import ObjectId
from utils.db import get_db

notif_bp = Blueprint('notifications', __name__, url_prefix='/api/notifications')


@notif_bp.route('/')
def get_notifications():
    """Get all unread notifications for the current user (JSON API)."""
    if 'user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    db = get_db()
    username = session['user']['username']

    notifications = list(db.notifications.find(
        {'recipient': username, 'is_read': False}
    ).sort('created_at', -1).limit(20))

    # Convert ObjectId to string for JSON serialization
    result = []
    for n in notifications:
        result.append({
            'id': str(n['_id']),
            'message': n['message'],
            'type': n.get('type', ''),
            'is_read': n['is_read'],
            'created_at': n['created_at'].strftime('%Y-%m-%d %H:%M') if n.get('created_at') else ''
        })

    return jsonify({'notifications': result, 'count': len(result)})


@notif_bp.route('/mark-read/<notif_id>', methods=['POST'])
def mark_read(notif_id):
    """Mark a single notification as read."""
    if 'user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    db = get_db()
    try:
        db.notifications.update_one(
            {'_id': ObjectId(notif_id), 'recipient': session['user']['username']},
            {'$set': {'is_read': True}}
        )
    except Exception:
        return jsonify({'error': 'Invalid notification ID'}), 400

    return jsonify({'success': True})


@notif_bp.route('/mark-all-read', methods=['POST'])
def mark_all_read():
    """Mark all notifications as read for the current user."""
    if 'user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    db = get_db()
    db.notifications.update_many(
        {'recipient': session['user']['username'], 'is_read': False},
        {'$set': {'is_read': True}}
    )

    return jsonify({'success': True})
