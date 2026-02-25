#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║        CV SCREENER — Multilingual AI-Powered Screening       ║
║                                                              ║
║  Pipeline complet :                                          ║
║  1. Génération / chargement des données (CVs + Offres)       ║
║  2. Extraction de texte (PDF, DOCX, Image/OCR, TXT)          ║
║  3. Analyse NLP avec BERT multilingue                        ║
║  4. Scoring multicritère et classement                       ║
║  5. Interface Tkinter interactive                            ║
╚══════════════════════════════════════════════════════════════╝
"""
import os
import sys
import random
import argparse

# S'assurer que le répertoire courant est dans le path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from config import DB_PATH, CV_DIR, JOBS_DIR
from database.db_manager import DatabaseManager
from nlp.preprocessor import TextPreprocessor
from nlp.entity_extractor import EntityExtractor


def seed_database(db: DatabaseManager, force: bool = False):
    """Charge les données synthétiques dans la base."""
    from data.generate_dataset import generate_dataset, generate_job_offers

    existing = db.candidate_count()
    if existing > 0 and not force:
        print(f"[DB] Base déjà peuplée ({existing} candidats). Utilisez --reset pour recharger.")
        return

    if force:
        print("[DB] Réinitialisation de la base...")
        db.clear_all()

    print("[DB] Génération du dataset synthétique...")
    random.seed(42)  # Reproductibilité
    candidates = generate_dataset(n_candidates=40)
    jobs = generate_job_offers()

    # Insérer les offres
    print(f"[DB] Insertion de {len(jobs)} offres d'emploi...")
    for job in jobs:
        db.insert_job_offer(
            title=job["title"],
            description=job["description"],
            required_skills=job["required_skills"],
            min_experience=job.get("min_experience", 0),
            min_education=job.get("min_education", ""),
            language=job.get("language", "fr"),
        )

    # Traitement et insertion des candidats
    preprocessor = TextPreprocessor()
    extractor = EntityExtractor()

    print(f"[DB] Traitement et insertion de {len(candidates)} candidats...")
    for cv in candidates:
        raw_text = cv["raw_text"]

        # Prétraitement
        clean_text = preprocessor.clean(raw_text)
        contact = preprocessor.extract_contact_info(raw_text)
        lang = preprocessor.detect_language(clean_text)

        # Extraction d'entités
        entities = extractor.extract_all(clean_text)

        db.insert_candidate(
            name=entities["name"] or cv["name"],
            raw_text=clean_text,
            email=contact["email"] or cv.get("email", ""),
            phone=contact["phone"] or cv.get("phone", ""),
            detected_lang=lang,
            skills=entities["skills"],
            experience_yrs=entities["experience_years"],
            education_level=entities["education_level"],
            source_file=f"synthetic_cv_{cv['id']:03d}.txt",
        )

    print(f"[DB] ✅ {db.candidate_count()} candidats en base.")


def run_auto_screening(db: DatabaseManager):
    """
    Lance le screening automatique sans BERT (mode léger).
    Utilise uniquement le matching de compétences et les règles.
    """
    print("[Screening] Mode léger (sans BERT)...")

    jobs = db.get_all_job_offers()
    candidates = db.get_all_candidates()

    if not jobs or not candidates:
        print("[Screening] Pas de données à scorer.")
        return

    extractor = EntityExtractor()

    from config import WEIGHTS, EDUCATION_LEVELS

    for job in jobs:
        print(f"\n[Screening] Offre : {job['title']}")
        required_skills = job.get("required_skills", [])
        min_exp = job.get("min_experience", 0)
        min_edu = job.get("min_education", "")

        for candidate in candidates:
            cv_skills = candidate.get("skills", [])
            if isinstance(cv_skills, str):
                import json
                try:
                    cv_skills = json.loads(cv_skills)
                except:
                    cv_skills = []

            # Skill match
            skill_score, matched, missing = extractor.compute_skill_overlap(
                cv_skills, required_skills
            )

            # Experience
            cv_exp = candidate.get("experience_yrs", 0) or 0
            if min_exp > 0:
                exp_score = min(1.0, 0.7 + 0.3 * ((cv_exp - min_exp) / 10.0)) if cv_exp >= min_exp else max(0.0, (cv_exp / min_exp) * 0.7)
            else:
                exp_score = min(1.0, cv_exp / 10.0)

            # Education
            cv_edu = (candidate.get("education_level", "") or "").lower()
            cv_edu_val = EDUCATION_LEVELS.get(cv_edu, 0.3)
            min_edu_val = EDUCATION_LEVELS.get(min_edu.lower(), 0.0)
            if min_edu_val > 0:
                edu_score = min(1.0, 0.7 + (cv_edu_val - min_edu_val) * 0.5) if cv_edu_val >= min_edu_val else max(0.0, cv_edu_val / min_edu_val * 0.7)
            else:
                edu_score = cv_edu_val

            # Semantic placeholder (mode léger)
            semantic_score = 0.5 + skill_score * 0.3

            total = (
                WEIGHTS["semantic_similarity"] * semantic_score +
                WEIGHTS["skill_match"]         * skill_score +
                WEIGHTS["experience_score"]    * exp_score +
                WEIGHTS["education_score"]     * edu_score
            )

            db.upsert_screening_result(
                candidate_id=candidate["id"],
                job_offer_id=job["id"],
                semantic_score=round(semantic_score, 4),
                skill_match_score=round(skill_score, 4),
                experience_score=round(exp_score, 4),
                education_score=round(edu_score, 4),
                total_score=round(total, 4),
                details={
                    "cv_skills": cv_skills,
                    "matched_skills": matched,
                    "missing_skills": missing,
                    "cv_experience": cv_exp,
                    "cv_education": cv_edu,
                    "mode": "light",
                },
            )

        db.update_ranks(job["id"])
        top3 = db.get_ranked_results(job["id"], limit=3)
        for r in top3:
            print(f"   #{r['rank']} {r['name']:25s} — Score: {r['total_score']:.1%}")

    print("\n[Screening] ✅ Screening léger terminé.")


def main():
    parser = argparse.ArgumentParser(
        description="CV Screener — Multilingual AI-Powered Screening"
    )
    parser.add_argument("--reset", action="store_true",
                        help="Réinitialiser la base de données")
    parser.add_argument("--no-gui", action="store_true",
                        help="Mode console uniquement (pas d'interface)")
    parser.add_argument("--bert", action="store_true",
                        help="Activer le scoring BERT (requiert sentence-transformers)")
    args = parser.parse_args()

    print("=" * 60)
    print("  CV SCREENER — Multilingual AI-Powered Screening")
    print("=" * 60)

    # ── Initialiser la BDD ──
    print(f"\n[DB] Connexion à {DB_PATH}")
    db = DatabaseManager(DB_PATH)

    # ── Charger les données ──
    seed_database(db, force=args.reset)

    # ── Screening automatique ──
    scorer = None
    if args.bert:
        try:
            from nlp.scorer import CVScorer
            scorer = CVScorer()
            print("\n[BERT] Mode BERT activé — les scores sémantiques seront calculés via le modèle.")
        except ImportError as e:
            print(f"\n[BERT] sentence-transformers non disponible : {e}")
            print("[BERT] Fallback vers le mode léger.")
            run_auto_screening(db)
    else:
        run_auto_screening(db)

    # ── Lancer l'interface ──
    if not args.no_gui:
        print("\n[GUI] Lancement de l'interface...")
        from gui.app import CVScreenerApp
        app = CVScreenerApp(db_manager=db, scorer=scorer)
        app.run()
    else:
        print("\n[Console] Résultats finaux :")
        jobs = db.get_all_job_offers()
        for job in jobs:
            print(f"\n{'─' * 50}")
            print(f"  {job['title']}")
            print(f"{'─' * 50}")
            results = db.get_ranked_results(job["id"], limit=10)
            for r in results:
                bar = "█" * int(r["total_score"] * 20)
                print(f"  #{r['rank']:2d}  {r['name']:25s}  {bar:20s}  {r['total_score']:.1%}")

    db.close()
    print("\n[Done] Au revoir !")


if __name__ == "__main__":
    main()
