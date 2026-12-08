
import numpy as np


class VectorIndex:

    def __init__(self):
        self.embeddings = None
        self.metadata = []

    def add(self, embeddings, metadata):
        if len(embeddings) != len(metadata):
            raise ValueError("Embeddings and metadata count mismatch")

        if len(embeddings) == 0:
            return

        vectors = np.asarray(embeddings, dtype=np.float32)

        # l2 normalize so dot product = cosine similarity
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        vectors = vectors / np.maximum(norms, 1e-12)

        if self.embeddings is None:
            self.embeddings = vectors
        else:
            if self.embeddings.shape[1] != vectors.shape[1]:
                raise ValueError("Embedding dimensions do not match")

            self.embeddings = np.vstack([
                self.embeddings,
                vectors
            ])

        self.metadata.extend(metadata)

    def search(self, query_embedding, top_k=5, exclude_file=None):
        if self.embeddings is None:
            return []

        query = np.asarray(query_embedding, dtype=np.float32)
        query = query / max(np.linalg.norm(query), 1e-12)

        similarities = self.embeddings @ query

        results = []

        for index, score in enumerate(similarities):
            item = self.metadata[index]

            if exclude_file and item["source_file"] == exclude_file:
                continue

            results.append({
                "metadata": item,
                "similarity": float(score)
            })

        results.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        return results[:top_k]

    def save(self, directory):
        import json
        from pathlib import Path

        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)

        if self.embeddings is not None:
            np.save(directory / "embeddings.npy", self.embeddings)

        with open(
            directory / "metadata.json",
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(self.metadata, file, indent=4, ensure_ascii=False)
