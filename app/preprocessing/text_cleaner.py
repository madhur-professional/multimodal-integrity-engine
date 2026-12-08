import re
from collections import Counter


def normalize_text(text):
    if not text:
        return ""
    text = text.replace("\x00", " ")
    return re.sub(r"\s+", " ", text).strip()


def remove_common_boilerplate(records, document_ratio=0.4):
    # strip repeated headers/footers/prompts across docs before flattening newlines
    if not records:
        return []

    doc_lines = {}
    for rec in records:
        fname = rec["source_file"]
        lines = {
            normalize_text(ln).lower()
            for ln in rec.get("text", "").splitlines()
            if len(normalize_text(ln).split()) >= 3
        }
        doc_lines.setdefault(fname, set()).update(lines)

    total_docs = len(doc_lines)
    if total_docs < 2:
        return [
            {**r, "text": normalize_text(r.get("text", ""))}
            for r in records if normalize_text(r.get("text", ""))
        ]

    counts = Counter()
    for lines in doc_lines.values():
        counts.update(lines)

    min_docs = max(2, int(total_docs * document_ratio))
    boilerplate = {ln for ln, c in counts.items() if c >= min_docs}

    cleaned = []
    for rec in records:
        kept_lines = [
            ln for ln in rec.get("text", "").splitlines()
            if normalize_text(ln).lower() not in boilerplate
        ]
        text = normalize_text(" ".join(kept_lines))
        if text:
            cleaned.append({**rec, "text": text})

    return cleaned
