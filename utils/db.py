"""
utils/db.py - MongoDB connection helper
Provides a centralized database connection using PyMongo
"""

from pymongo import MongoClient
from config import Config

# Global MongoDB client (singleton pattern)
_client = None
_db = None


def get_db():
    """
    Get the MongoDB database instance.
    Creates connection on first call, reuses on subsequent calls.
    
    Returns:
        pymongo.database.Database: The campus_medical database instance
    """
    global _client, _db
    
    if _db is None:
        _client = MongoClient(Config.MONGO_URI)
        _db = _client.get_default_database()
        
        # Create indexes for better query performance
        _setup_indexes(_db)
    
    return _db


def _setup_indexes(db):
    """
    Create database indexes for optimized queries.
    Called once when database connection is first established.
    """
    # Unique index on student username
    db.users.create_index('username', unique=True)
    
    # Index on pending registrations
    db.pending_registrations.create_index('username', unique=True)
    db.pending_registrations.create_index('status')
    
    # Indexes on reports for filtering
    db.reports.create_index('student_username')
    db.reports.create_index('status')
    db.reports.create_index('faculty')
    db.reports.create_index('department')
    db.reports.create_index('study_year')
    
    # Index on notifications for fast lookup
    db.notifications.create_index([('recipient', 1), ('is_read', 1)])
    db.notifications.create_index('created_at')


def close_db():
    """Close the MongoDB connection."""
    global _client, _db
    if _client:
        _client.close()
        _client = None
        _db = None
