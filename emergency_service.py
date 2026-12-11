
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

# Database will be created inside Version S
DB_PATH = Path(__file__).resolve().parent / "guardian.db"


def connect_db():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    """Create all required database tables."""

    with connect_db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS watch_locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                accuracy REAL,
                source TEXT DEFAULT 'laptop'
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS watch_sos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                latitude REAL,
                longitude REAL,
                message TEXT,
                video_path TEXT,
                status TEXT DEFAULT 'PENDING'
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                latitude REAL,
                longitude REAL,
                video_path TEXT,
                status TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                event_type TEXT,
                person_count INTEGER DEFAULT 0,
                motion_detected INTEGER DEFAULT 0,
                details TEXT,
                video_path TEXT
            )
        """)


def save_location(latitude, longitude, accuracy=None,
                  captured_at=None, source="laptop"):

    timestamp = captured_at or datetime.now(timezone.utc).isoformat()

    with connect_db() as conn:
        cursor = conn.execute("""
            INSERT INTO watch_locations
            (timestamp, latitude, longitude, accuracy, source)
            VALUES (?, ?, ?, ?, ?)
        """, (timestamp, latitude, longitude, accuracy, source))

        return cursor.lastrowid


def save_sos(latitude=None, longitude=None,
             message="Emergency SOS activated",
             video_path=None):

    timestamp = datetime.now(timezone.utc).isoformat()

    with connect_db() as conn:
        cursor = conn.execute("""
            INSERT INTO watch_sos
            (timestamp, latitude, longitude, message,
             video_path, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            latitude,
            longitude,
            message,
            str(video_path) if video_path else None,
            "PENDING_OFFICIAL_INTEGRATION"
        ))

        return cursor.lastrowid


def save_webcam_incident(video_path, latitude=None, longitude=None):

    timestamp = datetime.now(timezone.utc).isoformat()

    with connect_db() as conn:

        cursor = conn.execute("""
            INSERT INTO incidents
            (timestamp, latitude, longitude, video_path, status)
            VALUES (?, ?, ?, ?, ?)
        """, (
            timestamp,
            latitude,
            longitude,
            str(video_path),
            "Webcam emergency test recording"
        ))

        incident_id = cursor.lastrowid

        conn.execute("""
            INSERT INTO events
            (timestamp, event_type, person_count,
             motion_detected, details, video_path)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            "Webcam video recorded",
            0,
            0,
            f"Test video saved. Incident ID: {incident_id}",
            str(video_path)
        ))

        return incident_id


def get_locations(limit=50):

    with connect_db() as conn:
        rows = conn.execute("""
            SELECT * FROM watch_locations
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]


def get_sos_history(limit=50):

    with connect_db() as conn:
        rows = conn.execute("""
            SELECT * FROM watch_sos
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]


def get_incidents(limit=50):

    with connect_db() as conn:
        rows = conn.execute("""
            SELECT * FROM incidents
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]


# Create database tables when this file is imported
initialize_database()
