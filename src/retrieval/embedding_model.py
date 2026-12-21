import json
import logging
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHUNKS_DIR = PROJECT_ROOT / "data" / "processed" / "chunks"

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "embeddings"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

BATCH_SIZE = 32

EMBEDDING_DIMENSION = 384


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# LOAD CHUNKS
# --------------------------------------------------

def load_chunks():

    chunks = []

    jsonl_files = list(CHUNKS_DIR.rglob("*.jsonl"))

    if not jsonl_files:
        raise FileNotFoundError(
            f"No JSONL files found in {CHUNKS_DIR}"
        )

    for file_path in jsonl_files:

        logger.info(f"Loading: {file_path.name}")

        with open(file_path, "r", encoding="utf-8") as file:

            for line in file:

                if not line.strip():
                    continue

                chunk = json.loads(line)

                text = chunk.get("text", "").strip()

                if not text:
                    continue

                chunks.append(chunk)

    logger.info(f"Total valid chunks loaded: {len(chunks)}")

    return chunks


# --------------------------------------------------
# GENERATE EMBEDDINGS
# --------------------------------------------------

def generate_embeddings(chunks):

    logger.info(f"Loading embedding model: {MODEL_NAME}")

    model = SentenceTransformer(MODEL_NAME)

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    logger.info("Generating embeddings...")

    embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    if embeddings.shape[1] != EMBEDDING_DIMENSION:

        raise ValueError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, "
            f"received {embeddings.shape[1]}"
        )

    logger.info(
        f"Embedding shape: {embeddings.shape}"
    )

    return embeddings


# --------------------------------------------------
# SAVE EMBEDDINGS
# --------------------------------------------------

def save_embeddings(chunks, embeddings):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    metadata_path = OUTPUT_DIR / "chunk_metadata.jsonl"

    embeddings_path = OUTPUT_DIR / "embeddings.npy"

    with open(metadata_path, "w", encoding="utf-8") as file:

        for chunk in chunks:

            metadata = {
                "chunk_id": chunk.get("chunk_id"),
                "ticker": chunk.get("ticker"),
                "financial_year": chunk.get("financial_year"),
                "page_number": chunk.get("page_number"),
                "source_file": chunk.get("source_file"),
                "chunk_index": chunk.get("chunk_index"),
                "character_count": chunk.get("character_count"),
                "text": chunk.get("text")
            }

            file.write(
                json.dumps(metadata, ensure_ascii=False) + "\n"
            )

    np.save(embeddings_path, embeddings)

    logger.info(f"Saved metadata: {metadata_path}")

    logger.info(f"Saved embeddings: {embeddings_path}")


# --------------------------------------------------
# VALIDATE EMBEDDINGS
# --------------------------------------------------

def validate_embeddings(chunks, embeddings):

    logger.info("Validating embeddings...")

    if len(chunks) != len(embeddings):
        raise ValueError("Chunk and embedding counts do not match.")

    if embeddings.shape[1] != EMBEDDING_DIMENSION:
        raise ValueError("Incorrect embedding dimensions.")

    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings contain invalid numerical values.")

    norms = np.linalg.norm(embeddings, axis=1)

    if not np.allclose(norms, 1.0, atol=1e-4):
        raise ValueError("Embeddings are not properly normalized.")

    logger.info("Embedding validation successful.")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    logger.info("========== EMBEDDING PIPELINE STARTED ==========")

    chunks = load_chunks()

    embeddings = generate_embeddings(chunks)

    validate_embeddings(chunks, embeddings)

    save_embeddings(chunks, embeddings)

    logger.info("========== EMBEDDING PIPELINE COMPLETED ==========")


if __name__ == "__main__":
    main()
