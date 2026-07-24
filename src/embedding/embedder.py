from sentence_transformers import SentenceTransformer


class DrugEmbedder:
    """
    Generates dense embeddings using BAAI/bge-m3.
    """

    def __init__(self):
        print("Loading BGE-M3...")

        self.model = SentenceTransformer(
            "BAAI/bge-m3",
            trust_remote_code=True
        )

        print("Model loaded.")

    def embed(self, text: str):
        """
        Returns a 1024-dimensional embedding.
        """

        return self.model.encode(
            text,
            normalize_embeddings=True
        ).tolist()
  