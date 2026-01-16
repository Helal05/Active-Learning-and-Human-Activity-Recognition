"""
Database Module
SQLite database for storing violations, camera configs, and active learning data
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import threading


class Database:
    """Thread-safe SQLite database manager"""
    
    def __init__(self, db_path: str = "safety_monitoring.db"):
        self.db_path = db_path
        self.lock = threading.Lock()
        self._init_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        """Initialize database schema"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Violations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS violations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    camera_id TEXT NOT NULL,
                    frame_id INTEGER,
                    timestamp REAL NOT NULL,
                    type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    description TEXT,
                    bbox TEXT,
                    track_id INTEGER,
                    confidence REAL,
                    back_angle REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Index for faster queries
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_violations_timestamp 
                ON violations(timestamp DESC)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_violations_camera 
                ON violations(camera_id, timestamp DESC)
            ''')
            
            # Uncertain samples table (for Active Learning)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS uncertain_samples (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    camera_id TEXT NOT NULL,
                    timestamp REAL NOT NULL,
                    frame_image BLOB,
                    detection_type TEXT,
                    confidence REAL,
                    bbox TEXT,
                    user_feedback TEXT,
                    reviewed_by TEXT,
                    reviewed_at DATETIME,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Cameras configuration table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cameras (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    source TEXT NOT NULL,
                    fps INTEGER DEFAULT 25,
                    is_active BOOLEAN DEFAULT 0,
                    last_frame_time REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Reports table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_text TEXT NOT NULL,
                    violation_count INTEGER,
                    timestamp REAL NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Users table (migrated from CSV)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    email TEXT,
                    hashed_password TEXT NOT NULL,
                    face_image_path TEXT,
                    register_date TEXT,
                    register_time TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Migration: Add email column if not exists
            try:
                cursor.execute("SELECT email FROM users LIMIT 0")
            except sqlite3.OperationalError:
                cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")
                print("[Database] Migrated users table: Added email column")
            
            # Login/Logout logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS auth_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    action TEXT NOT NULL,
                    timestamp REAL NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            print("[Database] Initialized successfully")
    
    # ==================== Violations ====================
    
    def add_violation(self, violation: Dict) -> int:
        """Add a violation to the database"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            bbox_json = json.dumps(violation.get("person_bbox")) if violation.get("person_bbox") else None
            
            cursor.execute('''
                INSERT INTO violations (
                    camera_id, frame_id, timestamp, type, severity, 
                    description, bbox, track_id, confidence, back_angle
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                violation.get("camera_id"),
                violation.get("frame_id"),
                violation.get("timestamp", datetime.now().timestamp()),
                violation.get("type"),
                violation.get("severity"),
                violation.get("description"),
                bbox_json,
                violation.get("track_id"),
                violation.get("confidence"),
                violation.get("back_angle")
            ))
            
            violation_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return violation_id
    
    def add_violations_batch(self, violations: List[Dict]) -> int:
        """Add multiple violations at once"""
        if not violations:
            return 0
        
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            count = 0
            for violation in violations:
                bbox_json = json.dumps(violation.get("person_bbox")) if violation.get("person_bbox") else None
                
                cursor.execute('''
                    INSERT INTO violations (
                        camera_id, frame_id, timestamp, type, severity, 
                        description, bbox, track_id, confidence, back_angle
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    violation.get("camera_id"),
                    violation.get("frame_id"),
                    violation.get("timestamp", datetime.now().timestamp()),
                    violation.get("type"),
                    violation.get("severity"),
                    violation.get("description"),
                    bbox_json,
                    violation.get("track_id"),
                    violation.get("confidence"),
                    violation.get("back_angle")
                ))
                count += 1
            
            conn.commit()
            conn.close()
            return count
    
    def get_recent_violations(self, limit: int = 100, camera_id: Optional[str] = None) -> List[Dict]:
        """Get recent violations"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if camera_id:
                cursor.execute('''
                    SELECT * FROM violations 
                    WHERE camera_id = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (camera_id, limit))
            else:
                cursor.execute('''
                    SELECT * FROM violations 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            violations = []
            for row in rows:
                v = dict(row)
                if v.get("bbox"):
                    v["person_bbox"] = json.loads(v["bbox"])
                violations.append(v)
            
            return violations
    
    def get_violation_stats(self, hours: int = 24, filters: Optional[Dict] = None) -> Dict:
        """Get violation statistics with optional filters"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cutoff_time = datetime.now().timestamp() - (hours * 3600)
            
            # Base query parts
            where_clauses = ["timestamp > ?"]
            params = [cutoff_time]
            
            # Apply filters
            if filters:
                if filters.get('topic') and filters['topic'] != 'All':
                    topic = filters['topic']
                    if topic == 'Safety':
                        where_clauses.append("type IN ('NO_HELMET', 'NO_VEST', 'NO_GLOVES', 'NO_SAFETY_BOOTS')")
                    elif topic == 'Productivity':
                        where_clauses.append("type IN ('PHONE_USAGE', 'BENDING_TOO_LONG')")
                    # 'Attendance' is not tracked by violations, so we ignore or return 0
                
                # 'People' filter is complex without robust ID tracking, 
                # but we can filter by track_id existence for 'Active Workers'
                if filters.get('people') == 'Active Workers':
                    where_clauses.append("track_id IS NOT NULL")
            
            where_sql = " AND ".join(where_clauses)
            
            # Total count
            cursor.execute(f'SELECT COUNT(*) as total FROM violations WHERE {where_sql}', params)
            total = cursor.fetchone()["total"]
            
            # By type
            cursor.execute(f'''
                SELECT type, COUNT(*) as count FROM violations 
                WHERE {where_sql}
                GROUP BY type
            ''', params)
            by_type = {row["type"]: row["count"] for row in cursor.fetchall()}
            
            # By severity
            cursor.execute(f'''
                SELECT severity, COUNT(*) as count FROM violations 
                WHERE {where_sql}
                GROUP BY severity
            ''', params)
            by_severity = {row["severity"]: row["count"] for row in cursor.fetchall()}
            
            # Time series data for chart
            chart_data = self._get_time_series_data(cursor, where_sql, params, hours)
            
            conn.close()
            
            return {
                "total": total,
                "by_type": by_type,
                "by_severity": by_severity,
                "chart_data": chart_data,
                "timeframe_hours": hours
            }

    def _get_time_series_data(self, cursor, where_sql, params, hours):
        """Helper to get time-series data for charts"""
        now = datetime.now()
        data = []
        
        if hours <= 24:
            # Group by Hour (Format: %H:00)
            # SQLite strftime %H is 00-23
            cursor.execute(f'''
                SELECT strftime('%H:00', datetime(timestamp, 'unixepoch', 'localtime')) as time_bucket,
                       COUNT(*) as count 
                FROM violations 
                WHERE {where_sql}
                GROUP BY time_bucket
                ORDER BY time_bucket
            ''', params)
            
            # Fill in missing hours
            rows = dict(cursor.fetchall())
            for i in range(hours):
                t = (now -  timedelta(hours=i)).strftime("%H:00")
                # We want mainly the last N hours, but simpler to just return what matches
                # For a perfect chart we might want to fill gaps, let's trust the frontend or fill basic 0s
            
            # Simpler approach: Just return the rows, frontend maps them
            return [{"label": k, "value": v} for k, v in rows.items()]
            
        else:
            # Group by Day (Format: %Y-%m-%d)
            cursor.execute(f'''
                SELECT strftime('%Y-%m-%d', datetime(timestamp, 'unixepoch', 'localtime')) as time_bucket,
                       COUNT(*) as count 
                FROM violations 
                WHERE {where_sql}
                GROUP BY time_bucket
                ORDER BY time_bucket
            ''', params)
            
            rows = cursor.fetchall()
            return [{"label": row[0], "value": row[1]} for row in rows]
    
    def get_active_workers_stats(self, hours: int = 24) -> List[Dict]:
        """Get active worker counts (unique track_ids) over time"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cutoff_time = datetime.now().timestamp() - (hours * 3600)
            params = [cutoff_time]
            where_sql = "timestamp > ?"
            
            # reusing the helper logic but distinct count on track_id
            now = datetime.now()
            
            if hours <= 24:
                # Group by Hour
                cursor.execute(f'''
                    SELECT strftime('%H:00', datetime(timestamp, 'unixepoch', 'localtime')) as time_bucket,
                           COUNT(DISTINCT track_id) as count 
                    FROM violations 
                    WHERE {where_sql} AND track_id IS NOT NULL
                    GROUP BY time_bucket
                    ORDER BY time_bucket
                ''', params)
                
                rows = dict(cursor.fetchall())
                return [{"label": k, "value": v} for k, v in rows.items()]
                
            else:
                # Group by Day
                cursor.execute(f'''
                    SELECT strftime('%Y-%m-%d', datetime(timestamp, 'unixepoch', 'localtime')) as time_bucket,
                           COUNT(DISTINCT track_id) as count 
                    FROM violations 
                    WHERE {where_sql} AND track_id IS NOT NULL
                    GROUP BY time_bucket
                    ORDER BY time_bucket
                ''', params)
                
                rows = cursor.fetchall()
                return [{"label": row[0], "value": row[1]} for row in rows]
    
    def add_camera(self, camera_id: str, name: str, source: str, fps: int = 25) -> bool:
        """Add or update camera configuration"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO cameras (id, name, source, fps, updated_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (camera_id, name, source, fps))
            
            conn.commit()
            conn.close()
            return True
    
    def get_cameras(self) -> List[Dict]:
        """Get all cameras"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM cameras ORDER BY created_at')
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
    
    def update_camera_status(self, camera_id: str, is_active: bool, last_frame_time: Optional[float] = None):
        """Update camera status"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE cameras 
                SET is_active = ?, last_frame_time = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (1 if is_active else 0, last_frame_time, camera_id))
            
            conn.commit()
            conn.close()
    
    # ==================== Reports ====================
    
    def add_report(self, report_text: str, violation_count: int) -> int:
        """Add a safety report"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO reports (report_text, violation_count, timestamp)
                VALUES (?, ?, ?)
            ''', (report_text, violation_count, datetime.now().timestamp()))
            
            report_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return report_id
    
    def get_latest_report(self) -> Optional[Dict]:
        """Get the most recent report"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM reports 
                ORDER BY timestamp DESC 
                LIMIT 1
            ''')
            
            row = cursor.fetchone()
            conn.close()
            
            return dict(row) if row else None
    
    # ==================== Uncertain Samples ====================
    
    def add_uncertain_sample(self, sample: Dict) -> int:
        """Add an uncertain sample for active learning"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            bbox_json = json.dumps(sample.get("bbox")) if sample.get("bbox") else None
            
            cursor.execute('''
                INSERT INTO uncertain_samples (
                    camera_id, timestamp, frame_image, detection_type, 
                    confidence, bbox
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                sample.get("camera_id"),
                sample.get("timestamp", datetime.now().timestamp()),
                sample.get("frame_image"),
                sample.get("detection_type"),
                sample.get("confidence"),
                bbox_json
            ))
            
            sample_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return sample_id
    
    def get_uncertain_samples(self, limit: int = 50, pending_only: bool = True) -> List[Dict]:
        """Get uncertain samples for review"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if pending_only:
                cursor.execute('''
                    SELECT * FROM uncertain_samples 
                    WHERE user_feedback IS NULL 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (limit,))
            else:
                cursor.execute('''
                    SELECT * FROM uncertain_samples 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            samples = []
            for row in rows:
                s = dict(row)
                if s.get("bbox"):
                    s["bbox"] = json.loads(s["bbox"])
                samples.append(s)
            
            return samples
    
    def update_sample_feedback(self, sample_id: int, feedback: str, reviewed_by: str) -> bool:
        """Update feedback for an uncertain sample"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE uncertain_samples 
                SET user_feedback = ?, reviewed_by = ?, reviewed_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (feedback, reviewed_by, sample_id))
            
            conn.commit()
            conn.close()
            return True


    # ==================== User Management (Auth) ====================
    
    def add_user(self, name: str, hashed_password: str, face_image_path: Optional[str] = None, email: Optional[str] = None) -> bool:
        """Add a new user"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            try:
                now = datetime.now()
                cursor.execute('''
                    INSERT INTO users (name, email, hashed_password, face_image_path, register_date, register_time)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    name,
                    email,
                    hashed_password, 
                    face_image_path,
                    now.strftime("%Y-%m-%d"),
                    now.strftime("%H:%M:%S")
                ))
                conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False  # User already exists
            finally:
                conn.close()

    def get_user_by_name(self, name: str) -> Optional[Dict]:
        """Get user details by name"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users WHERE name = ?', (name,))
            row = cursor.fetchone()
            conn.close()
            
            return dict(row) if row else None

    def add_auth_log(self, name: str, action: str):
        """Log login/logout events"""
        with self.lock:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                 INSERT INTO auth_logs (name, action, timestamp)
                 VALUES (?, ?, ?)
            ''', (name, action, datetime.now().timestamp()))
            
            conn.commit()
            conn.close()


# Global database instance
db = Database()

