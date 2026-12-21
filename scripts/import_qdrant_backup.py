import json
from pathlib import Path

from qdrant_client import QdrantClient, models

BACKUP = Path("/backups/qdrant_financial_annual_reports.jsonl")
COLLECTION = "financial_annual_reports"
BATCH_SIZE = 128

client = QdrantClient(url="http://qdrant:6333")

if not BACKUP.exists():
    raise FileNotFoundError(BACKUP)

# Read and validate backup.
records = []

with BACKUP.open(encoding="utf-8") as file:
    for line_number, line in enumerate(file, 1):
        record = json.loads(line)

        if len(record["vector"]) != 384:
            raise ValueError(f"Invalid vector at line {line_number}")

        if not isinstance(record.get("payload"), dict):
            raise ValueError(f"Invalid payload at line {line_number}")

        records.append(record)

ids = [record["id"] for record in records]

if len(ids) != len(set(ids)):
    raise ValueError("Duplicate point IDs found")

print("Backup records:", len(records))

if client.collection_exists(COLLECTION):
    existing = client.count(COLLECTION, exact=True).count

    if existing == len(records):
        print("Collection already contains all records. Skipping import.")
    elif existing != 0:
        raise RuntimeError(
            f"Collection contains {existing} records. "
            "Refusing to overwrite or mix data."
        )
    else:
        print("Empty collection found. Importing backup.")
else:
    client.create_collection(
        collection_name=COLLECTION,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )
    print("Collection created.")

if client.count(COLLECTION, exact=True).count == 0:
    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start:start + BATCH_SIZE]

        points = [
            models.PointStruct(
                id=record["id"],
                vector=record["vector"],
                payload=record["payload"]
            )
            for record in batch
        ]

        client.upsert(
            collection_name=COLLECTION,
            points=points,
            wait=True
        )

        print(f"Imported {min(start + len(batch), len(records))}/{len(records)}")

final_count = client.count(COLLECTION, exact=True).count

print("\n========== IMPORT RESULT ==========")
print("Collection:", COLLECTION)
print("Expected:", len(records))
print("Imported:", final_count)
print("Result:", "PASSED" if final_count == len(records) else "FAILED")

if final_count != len(records):
    raise RuntimeError("Qdrant record count mismatch")

client.close()
