import json
import logging
import uuid

import numpy as np

from pathlib import Path
from qdrant_client import models
from src.retrieval.qdrant_connection import create_qdrant_client


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

EMBEDDINGS_DIR = PROJECT_ROOT / "data" / "processed" / "embeddings"

EMBEDDINGS_PATH = EMBEDDINGS_DIR / "embeddings.npy"
METADATA_PATH = EMBEDDINGS_DIR / "chunk_metadata.jsonl"

VECTOR_DB_PATH = PROJECT_ROOT / "data" / "vector_store" / "qdrant"

COLLECTION_NAME = "financial_annual_reports"

VECTOR_SIZE = 384

DISTANCE = models.Distance.COSINE

BATCH_SIZE = 128


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# INITIALIZE QDRANT
# --------------------------------------------------

def initialize_qdrant():

    client = create_qdrant_client()

    if not client.collection_exists(COLLECTION_NAME):

        logger.info("Creating Qdrant collection...")

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=DISTANCE
            )
        )

        logger.info("Qdrant collection created.")

    else:
        logger.info("Using existing Qdrant collection.")

    return client


# --------------------------------------------------
# LOAD EMBEDDINGS AND METADATA
# --------------------------------------------------

def load_embedding_data():

    if not EMBEDDINGS_PATH.exists():
        raise FileNotFoundError(EMBEDDINGS_PATH)

    if not METADATA_PATH.exists():
        raise FileNotFoundError(METADATA_PATH)

    embeddings = np.load(
        EMBEDDINGS_PATH,
        mmap_mode="r"
    )

    metadata = []

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if line.strip():
                metadata.append(json.loads(line))

    if len(embeddings) != len(metadata):
        raise ValueError(
            "Embedding count and metadata count do not match."
        )

    if embeddings.ndim != 2 or embeddings.shape[1] != VECTOR_SIZE:
        raise ValueError(
            f"Expected embeddings with {VECTOR_SIZE} dimensions."
        )

    logger.info(f"Loaded embeddings: {embeddings.shape}")
    logger.info(f"Loaded metadata: {len(metadata)}")

    return embeddings, metadata


# --------------------------------------------------
# CREATE STABLE POINT ID
# --------------------------------------------------

def generate_point_id(metadata):

    unique_key = "|".join([
        str(metadata.get("ticker", "")),
        str(metadata.get("financial_year", "")),
        str(metadata.get("source_file", "")),
        str(metadata.get("page_number", "")),
        str(metadata.get("chunk_index", "")),
        str(metadata.get("text", ""))
    ])

    return str(
        uuid.uuid5(uuid.NAMESPACE_URL, unique_key)
    )


# --------------------------------------------------
# INSERT VECTORS
# --------------------------------------------------

def index_embeddings(client, embeddings, metadata):

    total = len(embeddings)

    logger.info("Starting Qdrant indexing...")

    for start in range(0, total, BATCH_SIZE):

        end = min(start + BATCH_SIZE, total)

        points = []

        for index in range(start, end):

            payload = metadata[index].copy()

            point_id = generate_point_id(payload)

            vector = embeddings[index].astype(
                np.float32
            ).tolist()

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=vector,
                    payload=payload
                )
            )

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True
        )

        logger.info(
            f"Indexed {end}/{total} vectors"
        )

    logger.info("Vector indexing completed.")


# --------------------------------------------------
# VERIFY COLLECTION
# --------------------------------------------------

def verify_collection(client, expected_count):

    info = client.get_collection(
        collection_name=COLLECTION_NAME
    )

    actual_count = client.count(
        collection_name=COLLECTION_NAME,
        exact=True
    ).count

    logger.info(f"Expected vectors: {expected_count}")
    logger.info(f"Stored vectors: {actual_count}")

    if actual_count < expected_count:
        raise ValueError(
            "Qdrant contains fewer vectors than expected."
        )

    logger.info(
        f"Collection status: {info.status}"
    )

    return actual_count


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    logger.info("========== QDRANT INDEXING STARTED ==========")

    embeddings, metadata = load_embedding_data()

    client = initialize_qdrant()

    try:

        index_embeddings(
            client,
            embeddings,
            metadata
        )

        verify_collection(
            client,
            len(embeddings)
        )

    finally:
        client.close()

    logger.info("========== QDRANT INDEXING COMPLETED ==========")


if __name__ == "__main__":
    main()
