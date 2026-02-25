"""
Moteur OCR pour les documents scannés et images.
Utilise Tesseract via pytesseract.
"""
import os
from typing import Optional


def extract_from_image(filepath: str, lang: str = "fra+eng") -> Optional[str]:
    """OCR sur une image (PNG, JPG, TIFF…)."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Fichier introuvable : {filepath}")

    try:
        import pytesseract
        from PIL import Image

        img = Image.open(filepath)
        # Prétraitement basique pour améliorer l'OCR
        img = img.convert("L")  # Niveaux de gris
        text = pytesseract.image_to_string(img, lang=lang)
        return text if text.strip() else None
    except ImportError:
        raise ImportError(
            "pytesseract et Pillow sont requis : "
            "pip install pytesseract Pillow"
        )
    except Exception as e:
        raise RuntimeError(f"Erreur OCR : {e}")


def extract_from_scanned_pdf(filepath: str, lang: str = "fra+eng") -> Optional[str]:
    """OCR sur un PDF scanné (convertit chaque page en image)."""
    try:
        import pytesseract
        from pdf2image import convert_from_path

        images = convert_from_path(filepath, dpi=300)
        pages_text = []
        for img in images:
            img_gray = img.convert("L")
            text = pytesseract.image_to_string(img_gray, lang=lang)
            if text.strip():
                pages_text.append(text.strip())
        return "\n\n".join(pages_text) if pages_text else None
    except ImportError:
        return None
    except Exception:
        return None
