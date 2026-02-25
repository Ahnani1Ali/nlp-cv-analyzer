"""
Système de scoring multicritère pour le classement des CV.
Combine : similarité sémantique BERT, correspondance compétences,
          expérience, niveau d'études.
"""
from typing import Dict, List, Tuple
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import WEIGHTS, EDUCATION_LEVELS


class CVScorer:
    """
    Score un CV par rapport à une offre d'emploi.
    Utilise un système de pondération configurable.
    """

    def __init__(self, bert_encoder=None, entity_extractor=None):
        from .bert_encoder import BertEncoder
        from .entity_extractor import EntityExtractor
        self.encoder = bert_encoder or BertEncoder()
        self.extractor = entity_extractor or EntityExtractor()
        self.weights = WEIGHTS

    def score_candidate(self, cv_text: str, job_description: str,
                        required_skills: List[str],
                        min_experience: int = 0,
                        min_education: str = "") -> Dict:
        """
        Évalue un CV par rapport à une offre d'emploi.

        Returns:
            Dict avec scores détaillés et score total.
        """
        # ── 1. Similarité sémantique BERT ──
        semantic_score = self._compute_semantic_score(cv_text, job_description)

        # ── 2. Correspondance compétences ──
        cv_skills = self.extractor.extract_skills(cv_text)
        skill_score, matched, missing = self.extractor.compute_skill_overlap(
            cv_skills, required_skills
        )

        # ── 3. Score expérience ──
        cv_experience = self.extractor.extract_experience(cv_text)
        experience_score = self._compute_experience_score(
            cv_experience, min_experience
        )

        # ── 4. Score éducation ──
        cv_education = self.extractor.extract_education(cv_text)
        education_score = self._compute_education_score(
            cv_education, min_education
        )

        # ── Score total pondéré ──
        total = (
            self.weights["semantic_similarity"] * semantic_score +
            self.weights["skill_match"]         * skill_score +
            self.weights["experience_score"]    * experience_score +
            self.weights["education_score"]     * education_score
        )

        return {
            "semantic_score":    round(semantic_score, 4),
            "skill_match_score": round(skill_score, 4),
            "experience_score":  round(experience_score, 4),
            "education_score":   round(education_score, 4),
            "total_score":       round(total, 4),
            "details": {
                "cv_skills":       cv_skills,
                "matched_skills":  matched,
                "missing_skills":  missing,
                "cv_experience":   cv_experience,
                "cv_education":    cv_education,
                "weights":         self.weights,
            }
        }

    def _compute_semantic_score(self, cv_text: str,
                                 job_description: str) -> float:
        """Similarité sémantique via BERT."""
        try:
            from .preprocessor import TextPreprocessor
            preprocessor = TextPreprocessor()
            cv_clean = preprocessor.prepare_for_bert(cv_text)
            job_clean = preprocessor.prepare_for_bert(job_description)
            similarity = self.encoder.compute_similarity(cv_clean, job_clean)
            # Normaliser de [-1, 1] vers [0, 1]
            return max(0.0, min(1.0, (similarity + 1) / 2))
        except Exception as e:
            print(f"[Scorer] Erreur BERT : {e}")
            return 0.5  # Score neutre en cas d'erreur

    def _compute_experience_score(self, cv_years: float,
                                   min_years: int) -> float:
        """Score basé sur l'expérience."""
        if min_years <= 0:
            # Pas de minimum → bonus progressif
            return min(1.0, cv_years / 10.0)

        if cv_years >= min_years:
            # Au-dessus du minimum → score entre 0.7 et 1.0
            bonus = min(0.3, (cv_years - min_years) / 10.0)
            return 0.7 + bonus
        else:
            # En-dessous du minimum → score proportionnel
            return max(0.0, (cv_years / min_years) * 0.7)

    def _compute_education_score(self, cv_education: str,
                                  min_education: str) -> float:
        """Score basé sur le niveau d'études."""
        cv_level = EDUCATION_LEVELS.get(cv_education.lower(), 0.3)
        min_level = EDUCATION_LEVELS.get(min_education.lower(), 0.0)

        if min_level == 0:
            return cv_level  # Pas de minimum → score direct

        if cv_level >= min_level:
            return min(1.0, 0.7 + (cv_level - min_level) * 0.5)
        else:
            return max(0.0, cv_level / min_level * 0.7)

    def batch_score(self, candidates: List[Dict],
                    job_description: str,
                    required_skills: List[str],
                    min_experience: int = 0,
                    min_education: str = "",
                    progress_callback=None) -> List[Dict]:
        """
        Score un batch de candidats.

        Args:
            candidates: Liste de dicts {id, name, raw_text, ...}
            progress_callback: Callable(current, total) pour la progression

        Returns:
            Liste de résultats avec scores, triés par total décroissant.
        """
        results = []
        total = len(candidates)

        for i, candidate in enumerate(candidates):
            scores = self.score_candidate(
                cv_text=candidate["raw_text"],
                job_description=job_description,
                required_skills=required_skills,
                min_experience=min_experience,
                min_education=min_education,
            )
            scores["candidate_id"] = candidate["id"]
            scores["candidate_name"] = candidate["name"]
            results.append(scores)

            if progress_callback:
                progress_callback(i + 1, total)

        # Trier par score total décroissant
        results.sort(key=lambda x: x["total_score"], reverse=True)

        # Ajouter les rangs
        for rank, result in enumerate(results, start=1):
            result["rank"] = rank

        return results
