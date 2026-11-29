import sqlite3
from datetime import datetime
from pathlib import Path
import pandas as pd

# Local database next to the code, whatever directory the app is started from. Git-ignored.
DB_PATH = str(Path(__file__).resolve().parent.parent / "database" / "ai_feedback.db")

class DatabaseManager:
    """Manages all database interactions using SQLite."""
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        """Internal helper to establish a database connection."""
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        """Initialize the database with all required tables."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        conn = self._connect()
        c = conn.cursor()

        # 1. Feedback table
        c.execute('''CREATE TABLE IF NOT EXISTS feedback (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_query TEXT,
                        ai_response TEXT,
                        rating INTEGER,
                        created_at TEXT
                    )''')

        # 2. Interaction history table
        c.execute('''CREATE TABLE IF NOT EXISTS interaction_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        query TEXT,
                        response TEXT,
                        feedback TEXT,
                        created_at TEXT
                    )''')
        
        # 3. ANALYSIS table
        c.execute('''CREATE TABLE IF NOT EXISTS analysis (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        score REAL,
                        matched_keywords TEXT,
                        missing_keywords TEXT,
                        feedback TEXT,
                        created_at TEXT
                    )''')
        
        # 4. JD Skills table (NEW: Stores skills encountered in JDs)
        c.execute('''CREATE TABLE IF NOT EXISTS jd_skills (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        skill_name TEXT UNIQUE,
                        frequency INTEGER DEFAULT 1,
                        last_seen TEXT
                    )''')


        conn.commit()
        conn.close()

    def upsert_jd_skills(self, skills_list):
        """Insert new skills or increment frequency of existing skills from a JD."""
        conn = self._connect()
        c = conn.cursor()
        now = datetime.now().isoformat()
        
        for skill in skills_list:
            skill = skill.strip().lower() # Ensure consistency
            if not skill: continue
            
            try:
                # 1. Attempt to update frequency and last_seen if skill exists
                c.execute('''
                    UPDATE jd_skills 
                    SET frequency = frequency + 1, last_seen = ? 
                    WHERE skill_name = ?
                ''', (now, skill))
                
                if c.rowcount == 0:
                    # 2. If no update occurred (skill not found), insert it
                    c.execute('''
                        INSERT INTO jd_skills (skill_name, frequency, last_seen) 
                        VALUES (?, 1, ?)
                    ''', (skill, now))
            except Exception as e:
                # Simple error handling for robustness
                print(f"Error upserting skill {skill}: {e}") 
                pass
        
        conn.commit()
        conn.close()

    def fetch_jd_skills(self, limit=500):
        """Fetch the most frequent JD skills to enrich skill extraction."""
        try:
            conn = self._connect()
            query = 'SELECT skill_name FROM jd_skills ORDER BY frequency DESC LIMIT ?'
            df = pd.read_sql_query(query, conn, params=(int(limit),))
            conn.close()
            return list(df['skill_name'])
        except Exception:
            return []

    def save_feedback(self, user_query, ai_response, rating):
        """Store feedback rating in the feedback table."""
        try:
            conn = self._connect()
            c = conn.cursor()
            c.execute('''INSERT INTO feedback (user_query, ai_response, rating, created_at)
                             VALUES (?, ?, ?, ?)''',
                         (user_query, ai_response, rating, datetime.now().isoformat()))
            conn.commit()
        except Exception as e:
            print(f"Error saving feedback: {e}")
        finally:
            conn.close()

    def log_interaction(self, query, response, feedback=None):
        """Store a log of AI interactions in the history table."""
        try:
            conn = self._connect()
            c = conn.cursor()
            c.execute('''INSERT INTO interaction_history (query, response, feedback, created_at)
                             VALUES (?, ?, ?, ?)''',
                         (query, response, feedback, datetime.now().isoformat()))
            conn.commit()
        except Exception as e:
            print(f"Error logging interaction: {e}")
        finally:
            conn.close()

    def save_analysis(self, score, matched_keywords, missing_keywords, feedback_text):
        """Store analysis results for the dashboard insights."""
        try:
            conn = self._connect()
            c = conn.cursor()
            # Keywords stored as comma-separated strings
            c.execute('''INSERT INTO analysis (score, matched_keywords, missing_keywords, feedback, created_at)
                             VALUES (?, ?, ?, ?, ?)''',
                         (score, ",".join(matched_keywords), ",".join(missing_keywords), feedback_text, datetime.now().isoformat()))
            conn.commit()
        except Exception as e:
            print(f"Error saving analysis: {e}")
        finally:
            conn.close()
            
    def fetch_all_analysis(self):
        """Fetch all analysis records as a DataFrame (used by InsightAnalyzer)."""
        try:
            conn = self._connect()
            query = 'SELECT score, missing_keywords, feedback, created_at FROM analysis ORDER BY id DESC'
            df = pd.read_sql_query(query, conn)
            return df
        except Exception as e:
            print(f"Error fetching analysis: {e}")
            return pd.DataFrame()
        finally:
            conn.close()

    def fetch_recent_interactions(self, limit=10):
        """Fetch recent interaction history (used by main app and dashboard)."""
        try:
            conn = self._connect()
            c = conn.cursor()
            c.execute('SELECT query, response, feedback, created_at FROM interaction_history ORDER BY id DESC LIMIT ?', (limit,))
            rows = c.fetchall()
            return rows
        except Exception as e:
            print(f"Error fetching interactions: {e}")
            return []
        finally:
            conn.close()

# Standalone functions for backward compatibility with existing imports
def init_db():
    DatabaseManager()._init_db()

def save_feedback(user_query, ai_response, rating):
    DatabaseManager().save_feedback(user_query, ai_response, rating)

def log_interaction(query, response, feedback=None):
    DatabaseManager().log_interaction(query, response, feedback)

def fetch_recent_interactions(limit=10):
    return DatabaseManager().fetch_recent_interactions(limit)