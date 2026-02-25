"""
Prétraitement de texte multilingue.
Nettoyage, normalisation, détection de langue.
"""
import re
import unicodedata
from typing import Tuple


class TextPreprocessor:
    """Pipeline de nettoyage et normalisation de texte CV."""

    # Patterns courants dans les CV
    EMAIL_PATTERN = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
    PHONE_PATTERN = re.compile(
        r'(?:\+?\d{1,3}[\s.-]?)?\(?\d{2,4}\)?[\s.-]?\d{2,4}[\s.-]?\d{2,4}'
    )
    URL_PATTERN = re.compile(r'https?://\S+|www\.\S+')
    MULTI_SPACE = re.compile(r'[^\S\n]+')  # Espaces horizontaux seulement
    MULTI_NEWLINE = re.compile(r'\n{3,}')

    # Mots-clés par langue pour la détection
    LANG_MARKERS = {
        "fr": {"expérience", "formation", "compétences", "diplôme", "poste",
               "entreprise", "projet", "stage", "lycée", "université", "ans"},
        "en": {"experience", "education", "skills", "degree", "position",
               "company", "project", "internship", "university", "years"},
        "es": {"experiencia", "educación", "habilidades", "empresa",
               "proyecto", "universidad", "años", "puesto", "formación"},
        "de": {"erfahrung", "ausbildung", "fähigkeiten", "unternehmen",
               "projekt", "universität", "jahre", "stelle", "beruf"},
    }

    def clean(self, text: str) -> str:
        """Nettoie le texte brut d'un CV."""
        if not text:
            return ""
        # Normalisation Unicode
        text = unicodedata.normalize("NFKC", text)
        # Supprimer les caractères de contrôle (sauf newlines)
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
        # Normaliser les espaces et sauts de ligne
        text = self.MULTI_SPACE.sub(' ', text)
        text = self.MULTI_NEWLINE.sub('\n\n', text)
        return text.strip()

    def extract_contact_info(self, text: str) -> dict:
        """Extrait email et téléphone du texte."""
        emails = self.EMAIL_PATTERN.findall(text)
        phones = self.PHONE_PATTERN.findall(text)
        return {
            "email": emails[0] if emails else "",
            "phone": phones[0].strip() if phones else "",
        }

    def detect_language(self, text: str) -> str:
        """Détection simple de la langue par comptage de mots-clés."""
        # Essayer langdetect si disponible
        try:
            from langdetect import detect
            lang = detect(text[:2000])
            return lang if lang in self.LANG_MARKERS else "fr"
        except (ImportError, Exception):
            pass

        # Fallback : comptage de marqueurs
        text_lower = text.lower()
        words = set(re.findall(r'\b\w+\b', text_lower))
        scores = {}
        for lang, markers in self.LANG_MARKERS.items():
            scores[lang] = len(words & markers)

        if max(scores.values()) == 0:
            return "fr"  # Default
        return max(scores, key=scores.get)

    def remove_personal_info(self, text: str) -> str:
        """Retire les informations personnelles pour le scoring."""
        text = self.EMAIL_PATTERN.sub('[EMAIL]', text)
        text = self.PHONE_PATTERN.sub('[PHONE]', text)
        text = self.URL_PATTERN.sub('[URL]', text)
        return text

    def prepare_for_bert(self, text: str, max_length: int = 512) -> str:
        """Prépare le texte pour l'encodage BERT."""
        cleaned = self.clean(text)
        cleaned = self.remove_personal_info(cleaned)
        # Tronquer intelligemment (garder le début et la fin)
        words = cleaned.split()
        if len(words) > max_length:
            half = max_length // 2
            cleaned = " ".join(words[:half] + ["[...]"] + words[-half:])
        return cleaned
