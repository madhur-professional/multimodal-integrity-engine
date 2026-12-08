
from pathlib import Path
from app.extractors.ingestion import extract_directory
from app.preprocessing.text_cleaner import normalize_text
from app.embeddings.embedding_model import EmbeddingEngine
from app.preprocessing.chunker import chunk_records


class ExternalDetector:
    def __init__(self, embedding_engine, threshold=0.70):
        self.engine = embedding_engine
        self.threshold = threshold

    def detect(self, submission_chunks, reference_directory):
        reference_records = extract_directory(reference_directory)

        if not reference_records:
            return []

        reference_records = [
            {
                **record,
                "text": normalize_text(record["text"])
            }
            for record in reference_records
            if record.get("text", "").strip()
        ]

        reference_chunks = chunk_records(
            reference_records,
            self.engine.tokenizer,
            chunk_size=220,
            overlap=40
        )

        if not reference_chunks:
            return []

        reference_embeddings = self.engine.generate_embeddings(
            [chunk["text"] for chunk in reference_chunks]
        )

        submission_embeddings = self.engine.generate_embeddings(
            [chunk["text"] for chunk in submission_chunks]
        )

        results = []

        for index, query_embedding in enumerate(submission_embeddings):
            # take best matching reference chunk for each submission chunk
            similarities = reference_embeddings @ query_embedding
            best_index = int(similarities.argmax())
            score = float(similarities[best_index])

            if score < self.threshold:
                continue

            source = submission_chunks[index]
            matched = reference_chunks[best_index]

            results.append({
                "type": "external_similarity",
                "similarity": round(score, 4),
                "source_file": source["source_file"],
                "matched_file": matched["source_file"],
                "source_chunk_id": source["chunk_id"],
                "matched_chunk_id": matched["chunk_id"],
                "source_text": source["text"],
                "matched_text": matched["text"],
                "source_location": {
                    "page_number": source.get("page_number"),
                    "timestamp": source.get("timestamp")
                },
                "matched_location": {
                    "page_number": matched.get("page_number"),
                    "timestamp": matched.get("timestamp")
                }
            })

        return sorted(
            results,
            key=lambda item: item["similarity"],
            reverse=True
        )
