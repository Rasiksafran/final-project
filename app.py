"""
app.py - Main Flask Application Entry Point
Campus Medical Report System - Eastern University, Sri Lanka (Trincomalee Campus)
"""

import os
from flask import Flask, send_from_directory
from config import Config
from utils.db import get_db

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH

# Ensure upload folder exists
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

# ── Register Blueprints ──────────────────────────────────────────
from routes.auth import auth_bp
from routes.student import student_bp
from routes.doctor import doctor_bp
from routes.hod import hod_bp
from routes.notifications import notif_bp

app.register_blueprint(auth_bp)
app.register_blueprint(student_bp)
app.register_blueprint(doctor_bp)
app.register_blueprint(hod_bp)
app.register_blueprint(notif_bp)


# ── Serve uploaded files ──────────────────────────────────────────
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded medical documents and ID images."""
    return send_from_directory(Config.UPLOAD_FOLDER, filename)


# ── Context processor for templates ──────────────────────────────
@app.context_processor
def inject_config():
    """Make config available in all templates."""
    return {
        'faculty_departments': Config.FACULTY_DEPARTMENTS
    }


# ── Run the application ──────────────────────────────────────────
if __name__ == '__main__':
    # Initialize database connection (creates indexes)
    get_db()
    print("=" * 50)
    print("  Campus Medical Report System")
    print("  Eastern University, Sri Lanka")
    print("  Trincomalee Campus")
    print("=" * 50)
    print("  Server running at: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5001)
