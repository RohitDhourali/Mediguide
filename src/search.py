from qdrant_client import QdrantClient
from src.embedding.embedder import DrugEmbedder


client = QdrantClient(
    host="localhost",
    port=6333
)

embedder = DrugEmbedder()


def retrieve(query):

    query_vector = embedder.embed(query)

    results = client.query_points(
        collection_name="drug_chunks",
        query=query_vector,
        limit=3
    )

    context = ""

    for result in results.points:

        context += result.payload["raw_text"]
        context += "\n\n"

    return context


if __name__ == "__main__":

    query = input("Ask a question: ")

    context = retrieve(query)

    print(context)