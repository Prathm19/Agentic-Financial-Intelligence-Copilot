import os
from pathlib import Path

from qdrant_client import QdrantClient


PROJECT_ROOT = Path(__file__).resolve().parents[2]
VECTOR_DB_PATH = PROJECT_ROOT / "data" / "vector_store" / "qdrant"


def create_qdrant_client():
    """
    Use remote Qdrant when QDRANT_URL is configured.
    Otherwise, use the existing local persistent storage.
    """

    qdrant_url = os.getenv("QDRANT_URL", "").strip()
    qdrant_api_key = os.getenv("QDRANT_API_KEY", "").strip() or None

    if qdrant_url:
        return QdrantClient(
            url=qdrant_url,
            api_key=qdrant_api_key,
            timeout=60,
        )

    VECTOR_DB_PATH.mkdir(parents=True, exist_ok=True)

    return QdrantClient(
        path=str(VECTOR_DB_PATH)
    )
