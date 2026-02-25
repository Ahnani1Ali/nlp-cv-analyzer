# ⬡ CV Screener — Automated Multilingual CV Screening with BERT-based NLP

Système intelligent de tri automatique de CVs multilingues (FR/EN/ES) utilisant des modèles BERT pour l'analyse sémantique, couplé à un pipeline d'extraction de documents, d'OCR et de classification.

---

## 🏗️ Architecture

```
cv_screening/
├── main.py                          # Point d'entrée — orchestre tout le pipeline
├── config.py                        # Configuration globale (modèle, poids, couleurs)
├── requirements.txt                 # Dépendances Python
│
├── database/
│   ├── __init__.py
│   └── db_manager.py                # Schéma SQLite + CRUD (candidats, offres, scores)
│
├── extraction/
│   ├── __init__.py
│   ├── pdf_extractor.py             # Extraction PDF (pdfplumber + PyPDF2 fallback)
│   ├── docx_extractor.py            # Extraction Word (.docx)
│   ├── ocr_engine.py                # OCR Tesseract (images + PDFs scannés)
│   └── extractor_factory.py         # Factory pattern — routing automatique par type
│
├── nlp/
│   ├── __init__.py
│   ├── preprocessor.py              # Nettoyage, normalisation, détection de langue
│   ├── bert_encoder.py              # Encodage sémantique BERT multilingue
│   ├── entity_extractor.py          # Extraction d'entités (skills, expérience, formation)
│   └── scorer.py                    # Scoring multicritère pondéré
│
├── gui/
│   ├── __init__.py
│   └── app.py                       # Interface Tkinter complète (dashboard + détails)
│
└── data/
    ├── generate_dataset.py          # Générateur de CVs synthétiques multilingues
    ├── sample_cvs/                  # CVs générés (.txt)
    └── sample_jobs/                 # Offres d'emploi (.json)
```

---

## 🔬 Pipeline Technique

### 1. Extraction de Documents (`extraction/`)

Le module utilise un **Factory Pattern** pour router automatiquement vers le bon extracteur :

| Format | Extracteur | Fallback |
|--------|-----------|----------|
| `.pdf` | pdfplumber | PyPDF2 → OCR (si scanné) |
| `.docx` | python-docx | — |
| `.png/.jpg/.tiff` | Tesseract OCR | — |
| `.txt/.md` | Lecture directe | — |

### 2. Prétraitement NLP (`nlp/preprocessor.py`)

- Normalisation Unicode (NFKC)
- Extraction des informations de contact (email, téléphone)
- Détection automatique de la langue (langdetect + fallback par marqueurs)
- Nettoyage et préparation pour BERT

### 3. Encodage Sémantique BERT (`nlp/bert_encoder.py`)

- **Modèle** : `paraphrase-multilingual-MiniLM-L12-v2`
- Supporte 50+ langues nativement
- Embeddings normalisés (384 dimensions)
- Similarité cosinus entre CV et offre d'emploi
- Chargement paresseux du modèle

### 4. Extraction d'Entités (`nlp/entity_extractor.py`)

Extraction rule-based avec regex multilingues :
- **Compétences** : dictionnaire de 100+ skills techniques
- **Expérience** : patterns temporels ("5 ans d'expérience", "2018-2023", "since 2015")
- **Formation** : détection du niveau (Bac → PhD)
- **Nom** : heuristique sur les premières lignes

### 5. Scoring Multicritère (`nlp/scorer.py`)

Score final = somme pondérée de 4 dimensions :

| Critère | Poids | Méthode |
|---------|-------|---------|
| Similarité sémantique | 40% | Cosinus BERT (CV vs. offre) |
| Correspondance compétences | 30% | Intersection skills requis/détectés |
| Expérience | 15% | Score proportionnel vs. minimum requis |
| Formation | 15% | Mapping niveau → score normalisé |

### 6. Base de Données (`database/`)

SQLite avec 3 tables :
- `job_offers` — Offres d'emploi avec skills requis (JSON)
- `candidates` — Candidats avec texte brut et entités extraites
- `screening_results` — Scores détaillés avec index sur (candidat, offre)

### 7. Interface Tkinter (`gui/`)

Dashboard moderne thème sombre :
- Sélection de l'offre d'emploi
- Tableau de classement interactif (tri par colonne)
- Visualisation des scores par barres colorées
- Distribution des scores (graphique)
- Panneau de détails candidat
- Recherche et filtrage
- Export CSV/JSON

---

## 🚀 Installation

### Prérequis

- Python 3.9+
- pip

### Installation rapide

```bash
# Cloner le projet
cd cv_screening

# Installer les dépendances
pip install -r requirements.txt

# (Optionnel) Pour l'OCR, installer Tesseract :
# Ubuntu/Debian : sudo apt install tesseract-ocr tesseract-ocr-fra
# macOS : brew install tesseract
# Windows : https://github.com/UB-Mannheim/tesseract/wiki
```

---

## 📖 Utilisation

### Mode complet (avec interface graphique)

```bash
# Lancement standard (mode léger, sans BERT)
python main.py

# Avec scoring BERT (plus précis, plus lent au 1er lancement)
python main.py --bert

# Réinitialiser la base de données
python main.py --reset

# Mode console uniquement
python main.py --no-gui
```

### Mode léger vs BERT

| Mode | Commande | Sémantique | Vitesse |
|------|----------|-----------|---------|
| Léger | `python main.py` | Approximation basée sur les skills | Instantané |
| BERT | `python main.py --bert` | Similarité cosinus BERT multilingue | ~1-2 min (1er chargement) |

---

## 📊 Dataset

Le projet inclut un **générateur de données synthétiques** créant :
- **40 CVs multilingues** (50% FR, 35% EN, 15% ES)
- **4 offres d'emploi** couvrant : Data Science, Full Stack, DevOps, Management
- **5 domaines de compétences** : data_science, backend, frontend, devops, management

Les CVs sont générés avec des profils réalistes incluant :
- Nom, email, téléphone
- Profil / résumé
- Formation (Bac → PhD)
- Expériences professionnelles (1-15 ans)
- Compétences techniques
- Langues parlées

---

## 🎨 Interface

L'interface Tkinter propose :

- **Sidebar gauche** : sélection d'offre, description, statistiques, distribution, pondérations
- **Tableau central** : classement des candidats avec code couleur (vert/jaune/rouge)
- **Panneau détails** : barres de score, compétences matchées/manquantes, infos candidat
- **Actions** : screening, recherche, tri par colonne, export

---

## ⚙️ Configuration

Tous les paramètres sont dans `config.py` :

```python
# Modèle BERT
BERT_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Pondérations du scoring
WEIGHTS = {
    "semantic_similarity": 0.40,
    "skill_match":         0.30,
    "experience_score":    0.15,
    "education_score":     0.15,
}
```

---

## 🧪 Technologies

| Composant | Technologie |
|-----------|------------|
| NLP / Embeddings | Sentence-Transformers, BERT multilingue |
| Extraction PDF | pdfplumber, PyPDF2 |
| Extraction DOCX | python-docx |
| OCR | Tesseract (pytesseract) |
| Base de données | SQLite3 |
| Interface | Tkinter (thème sombre custom) |
| Langue | Python 3.9+ |

---

## 📁 Structure de la Base de Données

```sql
-- Offres d'emploi
CREATE TABLE job_offers (
    id, title, description, required_skills (JSON),
    min_experience, min_education, language, created_at
);

-- Candidats
CREATE TABLE candidates (
    id, name, email, phone, raw_text, detected_lang,
    skills (JSON), experience_yrs, education_level, source_file, created_at
);

-- Résultats de screening
CREATE TABLE screening_results (
    id, candidate_id, job_offer_id,
    semantic_score, skill_match_score, experience_score, education_score,
    total_score, rank, details (JSON), created_at,
    UNIQUE(candidate_id, job_offer_id)
);
```
