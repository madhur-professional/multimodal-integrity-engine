from app.embeddings.vector_index import VectorIndex


class SimilarityDetector:
    def __init__(self, threshold=0.70):
        self.threshold = threshold

    def detect_internal(self, chunks, embeddings):
        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings count mismatch")
        if not chunks:
            return []

        index = VectorIndex()
        index.add(embeddings, chunks)

        matches = []
        seen = set()

        for i, chunk in enumerate(chunks):
            # exclude same file so doc doesnt match itself
            hits = index.search(
                embeddings[i],
                top_k=len(chunks),
                exclude_file=chunk["source_file"]
            )
            for hit in hits:
                score = hit["similarity"]
                if score < self.threshold:
                    break

                other = hit["metadata"]
                # avoid duplicate (A, B) and (B, A) entries
                pair_key = (
                    tuple(sorted((chunk["source_file"], other["source_file"]))),
                    min(chunk["chunk_id"], other["chunk_id"]),
                    max(chunk["chunk_id"], other["chunk_id"]),
                )
                if pair_key in seen:
                    continue
                seen.add(pair_key)

                matches.append({
                    "type": "internal_similarity",
                    "similarity": round(score, 4),
                    "source_file": chunk["source_file"],
                    "matched_file": other["source_file"],
                    "source_chunk_id": chunk["chunk_id"],
                    "matched_chunk_id": other["chunk_id"],
                    "source_text": chunk["text"],
                    "matched_text": other["text"],
                    "source_location": {
                        "page_number": chunk.get("page_number"),
                        "timestamp": chunk.get("timestamp"),
                    },
                    "matched_location": {
                        "page_number": other.get("page_number"),
                        "timestamp": other.get("timestamp"),
                    },
                })

        matches.sort(key=lambda x: x["similarity"], reverse=True)
        return matches
