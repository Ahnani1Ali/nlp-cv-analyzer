"""
Factory d'extraction — détecte le type de fichier et route
vers l'extracteur approprié (PDF, DOCX, Image/OCR, TXT).
"""
import os
from typing import Optional

from .pdf_extractor import extract_from_pdf
from .docx_extractor import extract_from_docx
from .ocr_engine import extract_from_image, extract_from_scanned_pdf

# Extensions prises en charge
SUPPORTED_EXTENSIONS = {
    "pdf":  [".pdf"],
    "docx": [".docx", ".doc"],
    "image": [".png", ".jpg", ".jpeg", ".tiff", ".bmp"],
    "text": [".txt", ".md", ".rtf"],
}


class ExtractorFactory:
    """Sélectionne et exécute le bon extracteur selon le type de fichier."""

    @staticmethod
    def extract(filepath: str, ocr_lang: str = "fra+eng") -> Optional[str]:
        """
        Point d'entrée unique pour extraire le texte d'un document.

        Args:
            filepath: Chemin du fichier CV
            ocr_lang: Langues Tesseract pour l'OCR

        Returns:
            Texte extrait ou None
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Fichier introuvable : {filepath}")

        ext = os.path.splitext(filepath)[1].lower()

        # ── PDF ──
        if ext in SUPPORTED_EXTENSIONS["pdf"]:
            text = extract_from_pdf(filepath)
            # Si très peu de texte → probablement un scan → OCR
            if not text or len(text.strip()) < 100:
                scanned = extract_from_scanned_pdf(filepath, lang=ocr_lang)
                if scanned and len(scanned.strip()) > len((text or "").strip()):
                    text = scanned
            return text

        # ── DOCX ──
        if ext in SUPPORTED_EXTENSIONS["docx"]:
            return extract_from_docx(filepath)

        # ── Image → OCR ──
        if ext in SUPPORTED_EXTENSIONS["image"]:
            return extract_from_image(filepath, lang=ocr_lang)

        # ── Texte brut ──
        if ext in SUPPORTED_EXTENSIONS["text"]:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()

        raise ValueError(
            f"Type de fichier non supporté : {ext}\n"
            f"Extensions acceptées : {SUPPORTED_EXTENSIONS}"
        )

    @staticmethod
    def get_supported_extensions() -> list:
        """Retourne la liste plate de toutes les extensions supportées."""
        exts = []
        for group in SUPPORTED_EXTENSIONS.values():
            exts.extend(group)
        return exts

    @staticmethod
    def detect_type(filepath: str) -> str:
        """Retourne le type de document : pdf, docx, image, text ou unknown."""
        ext = os.path.splitext(filepath)[1].lower()
        for doc_type, extensions in SUPPORTED_EXTENSIONS.items():
            if ext in extensions:
                return doc_type
        return "unknown"
