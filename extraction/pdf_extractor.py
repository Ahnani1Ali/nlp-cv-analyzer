"""
Extraction de texte depuis des fichiers PDF.
Utilise pdfplumber en priorité, avec fallback sur PyPDF2.
"""
import os
from typing import Optional


def extract_from_pdf(filepath: str) -> Optional[str]:
    """Extrait le texte d'un fichier PDF."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Fichier introuvable : {filepath}")

    text = _try_pdfplumber(filepath)
    if not text or len(text.strip()) < 50:
        text = _try_pypdf2(filepath)
    return text


def _try_pdfplumber(filepath: str) -> Optional[str]:
    try:
        import pdfplumber
        pages_text = []
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
        return "\n\n".join(pages_text) if pages_text else None
    except ImportError:
        return None
    except Exception:
        return None


def _try_pypdf2(filepath: str) -> Optional[str]:
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(filepath)
        pages_text = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                pages_text.append(page_text)
        return "\n\n".join(pages_text) if pages_text else None
    except ImportError:
        return None
    except Exception:
        return None
