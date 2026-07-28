import json

from src.embedding.embedder import DrugEmbedder
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct


INPUT = "output/drug_records.json"
COLLECTION_NAME = "drug_chunks"


def main():

    # Connect to Qdrant
    client = QdrantClient(
        host="localhost",
        port=6333
    )
   
    # Create collection if it doesn't exist
    if not client.collection_exists(COLLECTION_NAME):

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=1024,
                distance=Distance.COSINE
            )
        )

        print("Created collection.")

    # -------------------------------------------------------
    # Load all existing IDs from Qdrant
    # -------------------------------------------------------

    existing_ids = set()

    points, _ = client.scroll(
        collection_name=COLLECTION_NAME,
        limit=100000,
        with_payload=False,
        with_vectors=False
    )

    for point in points:
        existing_ids.add(point.id)

    print(f"Existing vectors : {len(existing_ids)}")

    # -------------------------------------------------------
    # Load dataset
    # -------------------------------------------------------

    with open(INPUT, encoding="utf-8") as f:
        chunks = json.load(f)

    total = len(chunks)

    # Load embedding model
    embedder = DrugEmbedder()

    # -------------------------------------------------------
    # Embed + Upload
    # -------------------------------------------------------

    for index, chunk in enumerate(chunks, start=1):

        # We'll use sequential integer IDs
        point_id = index

        # Skip if already embedded
        if point_id in existing_ids:
            print(f"{index}/{total} : {chunk['drug_name']} (Already exists)")
            continue

        print(f"{index}/{total} : {chunk['drug_name']}")

        vector = embedder.embed(chunk["raw_text"])

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                PointStruct(
                    id=point_id,
                    vector=vector,
                    payload=chunk
                )
            ]
        )

    print("\nIngestion Complete!")

    print(client.count(COLLECTION_NAME))


if __name__ == "__main__":
    main()