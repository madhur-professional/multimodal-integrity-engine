
def chunk_records(records, tokenizer, chunk_size=300, overlap=50):
    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    chunks = []
    chunk_id = 0

    for record in records:
        text = record["text"].strip()

        if not text:
            continue

        # encode without special tokens so chunk offsets stay accurate
        token_ids = tokenizer.backend_tokenizer.encode(
            text,
            add_special_tokens=False
        ).ids

        if not token_ids:
            continue

        # sliding window with overlap so sentences at boundary arent cut off
        step = chunk_size - overlap

        for start in range(0, len(token_ids), step):
            end = min(start + chunk_size, len(token_ids))

            chunk_tokens = token_ids[start:end]

            chunk_text = tokenizer.decode(
                chunk_tokens,
                skip_special_tokens=True
            ).strip()

            if not chunk_text:
                continue

            chunk_id += 1

            chunks.append({
                "chunk_id": chunk_id,
                "text": chunk_text,
                "source_file": record["source_file"],
                "file_type": record["file_type"],
                "page_number": record.get("page_number"),
                "paragraph_number": record.get("paragraph_number"),
                "table_number": record.get("table_number"),
                "row_number": record.get("row_number"),
                "timestamp": record.get("timestamp"),
                "token_start": start,
                "token_end": end
            })

            if end == len(token_ids):
                break

    return chunks
