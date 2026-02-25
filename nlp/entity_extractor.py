"""
Extracteur d'entités depuis le texte brut d'un CV.
Détecte : nom, compétences, années d'expérience, niveau d'études.
"""
import re
from typing import List, Dict, Tuple


class EntityExtractor:
    """Extraction rule-based + patterns d'entités CV."""

    # ─── Dictionnaire de compétences techniques (multilingue) ───
    TECH_SKILLS = {
        # Langages
        "python", "java", "javascript", "typescript", "c++", "c#", "go",
        "rust", "ruby", "php", "swift", "kotlin", "scala", "r", "matlab",
        "sql", "html", "css", "sass", "less", "bash", "shell", "perl",
        # Frameworks / Libs
        "react", "angular", "vue", "vue.js", "node.js", "nodejs", "django",
        "flask", "fastapi", "spring", "spring boot", ".net", "express",
        "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn",
        "pandas", "numpy", "matplotlib", "opencv", "transformers",
        "huggingface", "spacy", "nltk", "bert", "gpt",
        # Cloud / DevOps
        "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "ci/cd",
        "terraform", "ansible", "git", "github", "gitlab", "linux",
        # Data / DB
        "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
        "cassandra", "neo4j", "spark", "hadoop", "kafka", "airflow",
        "tableau", "power bi", "looker",
        # Méthodologies
        "agile", "scrum", "kanban", "devops", "mlops", "microservices",
        "rest", "api", "graphql", "soap",
        # Soft skills (fr + en)
        "leadership", "communication", "teamwork", "travail d'équipe",
        "gestion de projet", "project management", "problem solving",
        "résolution de problèmes", "analyse", "analysis",
    }

    # ─── Patterns d'expérience ──────────────────────────────────
    EXP_PATTERNS = [
        # "5 ans d'expérience", "10 years of experience"
        re.compile(r'(\d{1,2})\s*(?:ans?|years?|années?)\s*(?:d\'?\s*)?(?:expérience|experience)', re.I),
        # "expérience : 5 ans"
        re.compile(r'(?:expérience|experience)\s*[:\-–]\s*(\d{1,2})\s*(?:ans?|years?)', re.I),
        # "since 2018", "depuis 2015" → calculer
        re.compile(r'(?:depuis|since)\s*(20\d{2})', re.I),
        # Plages de dates "2018 - 2023", "2019 – present"
        re.compile(r'(20\d{2})\s*[-–—]\s*(20\d{2}|présent|present|actuel|current|aujourd)', re.I),
    ]

    # ─── Patterns d'éducation ───────────────────────────────────
    EDUCATION_PATTERNS = [
        (re.compile(r'\b(?:doctorat|phd|ph\.d|doctorate)\b', re.I), "phd"),
        (re.compile(r'\b(?:mba)\b', re.I), "mba"),
        (re.compile(r'\b(?:master|master\'?s|mastère|m2|m1|magistère|ingénieur|ingenieur|diplôme d\'ingénieur)\b', re.I), "master"),
        (re.compile(r'\b(?:licence|bachelor|bachelor\'?s|bac\s*\+\s*3|l3|bts|dut|deug)\b', re.I), "licence"),
        (re.compile(r'\b(?:baccalauréat|bac(?!helor)|high school|abitur)\b', re.I), "bac"),
    ]

    # ─── Pattern nom (première ligne significative) ─────────────
    NAME_PATTERNS = [
        re.compile(r'^(?:nom|name|prénom|first name)\s*[:\-–]\s*(.+)', re.I | re.M),
    ]

    def extract_all(self, text: str) -> Dict:
        """Extrait toutes les entités d'un CV."""
        return {
            "name": self.extract_name(text),
            "skills": self.extract_skills(text),
            "experience_years": self.extract_experience(text),
            "education_level": self.extract_education(text),
        }

    def extract_name(self, text: str) -> str:
        """Tente d'extraire le nom du candidat."""
        # Chercher un pattern explicite
        for pattern in self.NAME_PATTERNS:
            match = pattern.search(text)
            if match:
                return match.group(1).strip()

        # Heuristique : la première ligne non vide avec 2-5 mots capitalisés
        lines = text.strip().split('\n')
        for line in lines[:5]:
            line = line.strip()
            if not line or '@' in line or '+' in line or '/' in line:
                continue
            words = line.split()
            if 2 <= len(words) <= 5:
                # Vérifier que la majorité des mots commencent par une majuscule
                caps = sum(1 for w in words if w and w[0].isupper())
                alpha = all(
                    re.match(r'^[A-Za-zÀ-ÿ\'-]+$', w) for w in words
                )
                if caps >= len(words) - 1 and alpha:
                    return line
        return "Inconnu"

    def extract_skills(self, text: str) -> List[str]:
        """Extrait les compétences reconnues dans le texte."""
        text_lower = text.lower()
        found = []
        for skill in self.TECH_SKILLS:
            # Recherche avec limites de mots
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found.append(skill)
        # Dédupliquer et trier
        return sorted(set(found))

    def extract_experience(self, text: str) -> float:
        """Estime le nombre d'années d'expérience."""
        from datetime import datetime
        current_year = datetime.now().year
        max_years = 0.0

        for pattern in self.EXP_PATTERNS:
            for match in pattern.finditer(text):
                groups = match.groups()

                if len(groups) == 1:
                    val = groups[0]
                    if val.isdigit():
                        yrs = int(val)
                        if yrs > 1900:  # C'est une année "depuis 20XX"
                            yrs = current_year - yrs
                        max_years = max(max_years, yrs)

                elif len(groups) == 2:
                    start_str, end_str = groups
                    try:
                        start = int(start_str)
                        if any(kw in end_str.lower() for kw in
                               ["présent", "present", "actuel", "current", "aujourd"]):
                            end = current_year
                        else:
                            end = int(end_str)
                        diff = end - start
                        if 0 < diff < 50:
                            max_years = max(max_years, diff)
                    except (ValueError, TypeError):
                        pass

        return min(max_years, 40.0)  # Plafonner à 40 ans

    def extract_education(self, text: str) -> str:
        """Détecte le plus haut niveau d'études."""
        # On itère du plus haut au plus bas
        for pattern, level in self.EDUCATION_PATTERNS:
            if pattern.search(text):
                return level
        return ""

    def compute_skill_overlap(self, cv_skills: List[str],
                              required_skills: List[str]) -> Tuple[float, List[str], List[str]]:
        """
        Calcule le taux de correspondance des compétences.

        Returns:
            (score, matched, missing)
        """
        if not required_skills:
            return 1.0, [], []

        cv_set = {s.lower() for s in cv_skills}
        req_set = {s.lower() for s in required_skills}

        matched = sorted(cv_set & req_set)
        missing = sorted(req_set - cv_set)
        score = len(matched) / len(req_set) if req_set else 0.0

        return score, matched, missing
