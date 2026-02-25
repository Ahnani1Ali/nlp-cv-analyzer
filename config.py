"""
Configuration globale du projet CV Screening.
"""
import os

# ─── Chemins ────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
CV_DIR = os.path.join(DATA_DIR, "sample_cvs")
JOBS_DIR = os.path.join(DATA_DIR, "sample_jobs")
DB_PATH = os.path.join(BASE_DIR, "cv_screening.db")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# ─── Modèle BERT ────────────────────────────────────────────
BERT_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MAX_SEQ_LENGTH = 512

# ─── Scoring ────────────────────────────────────────────────
WEIGHTS = {
    "semantic_similarity": 0.40,   # Similarité sémantique BERT
    "skill_match":         0.30,   # Correspondance compétences
    "experience_score":    0.15,   # Années d'expérience
    "education_score":     0.15,   # Niveau d'études
}

# ─── Niveaux d'études (mapping → score normalisé) ──────────
EDUCATION_LEVELS = {
    "bac":        0.2,
    "licence":    0.4,
    "bachelor":   0.4,
    "master":     0.7,
    "master's":   0.7,
    "ingénieur":  0.75,
    "mba":        0.8,
    "doctorat":   0.9,
    "phd":        1.0,
}

# ─── Langues supportées ────────────────────────────────────
SUPPORTED_LANGUAGES = ["fr", "en", "es", "de", "ar"]

# ─── OCR ────────────────────────────────────────────────────
TESSERACT_LANGS = "fra+eng+spa+deu+ara"

# ─── GUI ────────────────────────────────────────────────────
APP_TITLE = "CV Screener — Multilingual AI Screening"
WINDOW_SIZE = "1400x850"
COLORS = {
    "bg_dark":      "#0f1117",
    "bg_card":      "#1a1d27",
    "bg_sidebar":   "#141720",
    "accent":       "#6c5ce7",
    "accent_light": "#a29bfe",
    "success":      "#00b894",
    "warning":      "#fdcb6e",
    "danger":       "#e17055",
    "text":         "#dfe6e9",
    "text_muted":   "#636e72",
    "border":       "#2d3436",
    "white":        "#ffffff",
    "score_high":   "#00b894",
    "score_mid":    "#fdcb6e",
    "score_low":    "#e17055",
}
