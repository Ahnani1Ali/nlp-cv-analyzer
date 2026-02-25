"""
Encodeur BERT multilingue.
Utilise sentence-transformers pour produire des embeddings sémantiques.
"""
import numpy as np
from typing import List, Optional


class BertEncoder:
    """
    Wrapper autour de SentenceTransformer pour l'encodage
    sémantique multilingue de textes CV / offres d'emploi.
    """

    def __init__(self, model_name: str = None):
        from config import BERT_MODEL_NAME
        self.model_name = model_name or BERT_MODEL_NAME
        self._model = None

    @property
    def model(self):
        """Chargement paresseux du modèle (évite le temps de démarrage)."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                print(f"[BERT] Chargement du modèle : {self.model_name}...")
                self._model = SentenceTransformer(self.model_name)
                print("[BERT] Modèle chargé avec succès.")
            except ImportError:
                raise ImportError(
                    "sentence-transformers est requis : "
                    "pip install sentence-transformers"
                )
        return self._model

    def encode(self, text: str) -> np.ndarray:
        """Encode un texte en vecteur d'embedding."""
        embedding = self.model.encode(
            text,
            convert_to_numpy=True,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        return embedding

    def encode_batch(self, texts: List[str],
                     batch_size: int = 32) -> np.ndarray:
        """Encode un batch de textes."""
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            show_progress_bar=True,
            normalize_embeddings=True,
        )
        return embeddings

    @staticmethod
    def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        """Calcule la similarité cosinus entre deux vecteurs."""
        dot = np.dot(vec_a, vec_b)
        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(dot / (norm_a * norm_b))

    def compute_similarity(self, text_a: str, text_b: str) -> float:
        """Calcule la similarité sémantique entre deux textes."""
        emb_a = self.encode(text_a)
        emb_b = self.encode(text_b)
        return self.cosine_similarity(emb_a, emb_b)

    def find_most_similar(self, query: str, candidates: List[str],
                          top_k: int = 10) -> List[dict]:
        """
        Trouve les textes les plus similaires à la requête.

        Returns:
            Liste de dicts {index, text, score} triés par score décroissant.
        """
        query_emb = self.encode(query)
        candidate_embs = self.encode_batch(candidates)

        scores = []
        for i, emb in enumerate(candidate_embs):
            sim = self.cosine_similarity(query_emb, emb)
            scores.append({"index": i, "text": candidates[i][:200], "score": sim})

        scores.sort(key=lambda x: x["score"], reverse=True)
        return scores[:top_k]
