import json

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct


def main():

    # Connect to Qdrant
    client = QdrantClient(
        host="localhost",
        port=6333
    )

    # Create collection
    client.recreate_collection(
        collection_name="drug_chunks",
        vectors_config=VectorParams(
            size=1024,
            distance=Distance.COSINE
        )
    )

    # Load embeddings
    with open("output/drug_embeddings.json", encoding="utf-8") as f:
        data = json.load(f)

    # Convert to Qdrant points
    points = []

    for index, item in enumerate(data, start=1):
        points.append(
            PointStruct(
                id=index,
                vector=item["vector"],
                payload=item["payload"]
            )
        )

    # Upload all points at once
    client.upsert(
        collection_name="drug_chunks",
        points=points
    )

    print("Upload complete!")
    print(client.count("drug_chunks"))


if __name__ == "__main__":
    main()