"""
Extraction de texte depuis des fichiers DOCX.
"""
import os
from typing import Optional


def extract_from_docx(filepath: str) -> Optional[str]:
    """Extrait le texte d'un fichier Word (.docx)."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Fichier introuvable : {filepath}")

    try:
        from docx import Document
        doc = Document(filepath)
        paragraphs = []
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text.strip())
        # Extraire aussi les tableaux
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells if cell.text.strip()
                )
                if row_text:
                    paragraphs.append(row_text)
        return "\n".join(paragraphs) if paragraphs else None
    except ImportError:
        raise ImportError("python-docx est requis : pip install python-docx")
    except Exception as e:
        raise RuntimeError(f"Erreur extraction DOCX : {e}")
