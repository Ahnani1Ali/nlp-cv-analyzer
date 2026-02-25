"""
Gestionnaire de base de données SQLite.
Gère le schéma, les opérations CRUD pour candidats, offres et scores.
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class DatabaseManager:
    """Interface complète vers la base SQLite du projet."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    # ═══════════════════════════════════════════════════════════
    #  SCHÉMA
    # ═══════════════════════════════════════════════════════════
    def _create_tables(self):
        cursor = self.conn.cursor()
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS job_offers (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                title           TEXT NOT NULL,
                description     TEXT NOT NULL,
                required_skills TEXT NOT NULL,       -- JSON array
                min_experience  INTEGER DEFAULT 0,
                min_education   TEXT DEFAULT '',
                language        TEXT DEFAULT 'fr',
                created_at      TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS candidates (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                name            TEXT NOT NULL,
                email           TEXT DEFAULT '',
                phone           TEXT DEFAULT '',
                raw_text        TEXT NOT NULL,        -- Texte brut extrait du CV
                detected_lang   TEXT DEFAULT '',
                skills          TEXT DEFAULT '[]',    -- JSON array
                experience_yrs  REAL DEFAULT 0,
                education_level TEXT DEFAULT '',
                source_file     TEXT DEFAULT '',
                created_at      TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS screening_results (
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id        INTEGER NOT NULL,
                job_offer_id        INTEGER NOT NULL,
                semantic_score      REAL DEFAULT 0,
                skill_match_score   REAL DEFAULT 0,
                experience_score    REAL DEFAULT 0,
                education_score     REAL DEFAULT 0,
                total_score         REAL DEFAULT 0,
                rank                INTEGER DEFAULT 0,
                details             TEXT DEFAULT '{}',  -- JSON détails
                created_at          TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (candidate_id)  REFERENCES candidates(id),
                FOREIGN KEY (job_offer_id)  REFERENCES job_offers(id),
                UNIQUE(candidate_id, job_offer_id)
            );

            CREATE INDEX IF NOT EXISTS idx_results_job
                ON screening_results(job_offer_id, total_score DESC);

            CREATE INDEX IF NOT EXISTS idx_results_candidate
                ON screening_results(candidate_id);
        """)
        self.conn.commit()

    # ═══════════════════════════════════════════════════════════
    #  JOB OFFERS
    # ═══════════════════════════════════════════════════════════
    def insert_job_offer(self, title: str, description: str,
                         required_skills: List[str],
                         min_experience: int = 0,
                         min_education: str = "",
                         language: str = "fr") -> int:
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO job_offers (title, description, required_skills,
                                    min_experience, min_education, language)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (title, description, json.dumps(required_skills),
              min_experience, min_education, language))
        self.conn.commit()
        return cursor.lastrowid

    def get_all_job_offers(self) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM job_offers ORDER BY created_at DESC")
        rows = cursor.fetchall()
        return [self._row_to_dict(r) for r in rows]

    def get_job_offer(self, job_id: int) -> Optional[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM job_offers WHERE id = ?", (job_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def delete_job_offer(self, job_id: int):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM screening_results WHERE job_offer_id = ?", (job_id,))
        cursor.execute("DELETE FROM job_offers WHERE id = ?", (job_id,))
        self.conn.commit()

    # ═══════════════════════════════════════════════════════════
    #  CANDIDATES
    # ═══════════════════════════════════════════════════════════
    def insert_candidate(self, name: str, raw_text: str,
                         email: str = "", phone: str = "",
                         detected_lang: str = "",
                         skills: List[str] = None,
                         experience_yrs: float = 0,
                         education_level: str = "",
                         source_file: str = "") -> int:
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO candidates (name, email, phone, raw_text, detected_lang,
                                    skills, experience_yrs, education_level, source_file)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, email, phone, raw_text, detected_lang,
              json.dumps(skills or []), experience_yrs,
              education_level, source_file))
        self.conn.commit()
        return cursor.lastrowid

    def get_all_candidates(self) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidates ORDER BY name")
        return [self._row_to_dict(r) for r in cursor.fetchall()]

    def get_candidate(self, candidate_id: int) -> Optional[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def delete_candidate(self, candidate_id: int):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM screening_results WHERE candidate_id = ?", (candidate_id,))
        cursor.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
        self.conn.commit()

    def candidate_count(self) -> int:
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM candidates")
        return cursor.fetchone()[0]

    # ═══════════════════════════════════════════════════════════
    #  SCREENING RESULTS
    # ═══════════════════════════════════════════════════════════
    def upsert_screening_result(self, candidate_id: int, job_offer_id: int,
                                semantic_score: float, skill_match_score: float,
                                experience_score: float, education_score: float,
                                total_score: float, details: Dict = None):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO screening_results
                (candidate_id, job_offer_id, semantic_score, skill_match_score,
                 experience_score, education_score, total_score, details)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(candidate_id, job_offer_id) DO UPDATE SET
                semantic_score    = excluded.semantic_score,
                skill_match_score = excluded.skill_match_score,
                experience_score  = excluded.experience_score,
                education_score   = excluded.education_score,
                total_score       = excluded.total_score,
                details           = excluded.details,
                created_at        = datetime('now')
        """, (candidate_id, job_offer_id, semantic_score, skill_match_score,
              experience_score, education_score, total_score,
              json.dumps(details or {})))
        self.conn.commit()

    def update_ranks(self, job_offer_id: int):
        """Recalcule les rangs pour une offre donnée."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id FROM screening_results
            WHERE job_offer_id = ?
            ORDER BY total_score DESC
        """, (job_offer_id,))
        rows = cursor.fetchall()
        for rank, row in enumerate(rows, start=1):
            cursor.execute(
                "UPDATE screening_results SET rank = ? WHERE id = ?",
                (rank, row["id"])
            )
        self.conn.commit()

    def get_ranked_results(self, job_offer_id: int,
                           limit: int = 50) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT sr.*, c.name, c.email, c.skills, c.experience_yrs,
                   c.education_level, c.detected_lang, c.source_file
            FROM screening_results sr
            JOIN candidates c ON c.id = sr.candidate_id
            WHERE sr.job_offer_id = ?
            ORDER BY sr.total_score DESC
            LIMIT ?
        """, (job_offer_id, limit))
        return [self._row_to_dict(r) for r in cursor.fetchall()]

    def get_score_distribution(self, job_offer_id: int) -> Dict:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT
                COUNT(*) as total,
                AVG(total_score) as avg_score,
                MIN(total_score) as min_score,
                MAX(total_score) as max_score,
                SUM(CASE WHEN total_score >= 0.7 THEN 1 ELSE 0 END) as high,
                SUM(CASE WHEN total_score >= 0.4 AND total_score < 0.7 THEN 1 ELSE 0 END) as mid,
                SUM(CASE WHEN total_score < 0.4 THEN 1 ELSE 0 END) as low
            FROM screening_results
            WHERE job_offer_id = ?
        """, (job_offer_id,))
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else {}

    # ═══════════════════════════════════════════════════════════
    #  UTILITAIRES
    # ═══════════════════════════════════════════════════════════
    def _row_to_dict(self, row) -> Dict:
        if row is None:
            return {}
        d = dict(row)
        # Dé-sérialiser les champs JSON
        for key in ("required_skills", "skills", "details"):
            if key in d and isinstance(d[key], str):
                try:
                    d[key] = json.loads(d[key])
                except (json.JSONDecodeError, TypeError):
                    pass
        return d

    def clear_all(self):
        cursor = self.conn.cursor()
        cursor.executescript("""
            DELETE FROM screening_results;
            DELETE FROM candidates;
            DELETE FROM job_offers;
        """)
        self.conn.commit()

    def close(self):
        self.conn.close()
