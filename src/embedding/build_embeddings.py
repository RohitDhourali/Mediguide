import json

from embedder import DrugEmbedder


INPUT = "output/drug_records.json"
OUTPUT = "output/drug_embeddings.json"


def main():

    with open(INPUT, encoding="utf-8") as f:
        chunks = json.load(f)

    embedder = DrugEmbedder()

    embedded = []

    total = len(chunks)

    for i, chunk in enumerate(chunks, start=1):

        print(f"{i}/{total} : {chunk['drug_name']}")

        vector = embedder.embed(chunk["raw_text"])

        embedded.append(
            {
                "id": chunk["id"],
                "vector": vector,
                "payload": chunk
            }
        )

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(
            embedded,
            f,
            ensure_ascii=False,
            indent=2
        )

    print("Done.")


if __name__ == "__main__":
    main()