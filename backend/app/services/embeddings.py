"""
Embedding generation service using sentence-transformers.
"""

from sentence_transformers import SentenceTransformer
from typing import List
import numpy as np

# Global model instance (loaded once)
_model = None
MODEL_NAME = 'all-MiniLM-L6-v2'
EMBEDDING_DIMENSION = 384


def get_model() -> SentenceTransformer:
    """Get or load the embedding model (singleton)."""
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def generate_embedding(text: str) -> List[float]:
    """
    Generate embedding for a single text.

    Args:
        text: Input text to embed

    Returns:
        List of floats representing the embedding vector
    """
    model = get_model()
    embedding = model.encode(text)
    return embedding.tolist()


def generate_embeddings_batch(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for multiple texts (more efficient).

    Args:
        texts: List of texts to embed

    Returns:
        List of embedding vectors
    """
    model = get_model()
    embeddings = model.encode(texts)
    return [emb.tolist() for emb in embeddings]


def cosine_similarity(embedding1: List[float], embedding2: List[float]) -> float:
    """
    Calculate cosine similarity between two embeddings.

    Args:
        embedding1: First embedding vector
        embedding2: Second embedding vector

    Returns:
        Similarity score between 0 and 1
    """
    vec1 = np.array(embedding1)
    vec2 = np.array(embedding2)

    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return float(dot_product / (norm1 * norm2))
