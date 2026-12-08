
from sentence_transformers import SentenceTransformer


class EmbeddingEngine:

    def __init__(self):
        print("[INFO] Loading embedding model...")

        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu"
        )

        print("[SUCCESS] Embedding model loaded.")

    @property
    def tokenizer(self):
        return self.model.tokenizer

    def generate_embeddings(self, texts):
        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            batch_size=32,
            show_progress_bar=True,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embeddings
