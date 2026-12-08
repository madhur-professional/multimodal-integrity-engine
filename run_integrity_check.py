import argparse
import json
from collections import defaultdict
from pathlib import Path

from app.detectors.ai_detector import AILikelihoodDetector
from app.detectors.external_detector import ExternalDetector
from app.detectors.similarity_detector import SimilarityDetector
from app.embeddings.embedding_model import EmbeddingEngine
from app.explainability.explanation_engine import ExplainabilityEngine
from app.extractors.ingestion import extract_directory
from app.preprocessing.chunker import chunk_records
from app.preprocessing.text_cleaner import normalize_text, remove_common_boilerplate

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".mp4"}


def save_report(report, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(report["document_id"]).stem

    json_path = output_dir / f"{stem}_report.json"
    md_path = output_dir / f"{stem}_report.md"

    json_path.write_text(json.dumps(report, indent=4, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(ExplainabilityEngine.to_markdown(report), encoding="utf-8")


def save_summary_matrix(reports, internal_matches, output_dir):
    doc_ids = [r["document_id"] for r in reports]
    pair_max = defaultdict(float)

    # keep highest similarity score per file pair
    for m in internal_matches:
        pair = tuple(sorted((m["source_file"], m["matched_file"])))
        pair_max[pair] = max(pair_max[pair], m["similarity"])

    matrix = {}
    for a in doc_ids:
        matrix[a] = {}
        for b in doc_ids:
            if a == b:
                matrix[a][b] = None
            else:
                matrix[a][b] = round(pair_max.get(tuple(sorted((a, b))), 0.0), 4)

    summary = {
        "total_documents": len(reports),
        "documents": [
            {
                "document_id": r["document_id"],
                "risk": r["total_integrity_risk"],
                **r["scores"],
            }
            for r in reports
        ],
        "pairwise_max_similarity": matrix,
    }

    (output_dir / "summary_matrix.json").write_text(
        json.dumps(summary, indent=4, ensure_ascii=False), encoding="utf-8"
    )

    lines = [
        "# Aggregate Integrity Summary Matrix",
        "",
        "| Document | Risk | Peer % | External % | AI Prob % |",
        "|---|---|---:|---:|---:|",
    ]
    for r in reports:
        s = r["scores"]
        lines.append(
            f"| {r['document_id']} | {r['total_integrity_risk']} | "
            f"{s['peer_similarity_percentage']} | {s['external_similarity_percentage']} | {s['ai_generated_probability']} |"
        )
    (output_dir / "summary_matrix.md").write_text("\n".join(lines), encoding="utf-8")


def run_pipeline(input_dir, output_dir, reference_dir):
    input_dir, output_dir, reference_dir = Path(input_dir), Path(output_dir), Path(reference_dir)
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    files = [
        p for p in sorted(input_dir.iterdir())
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    ]
    if not files:
        print("[WARNING] No supported submissions found.")
        return

    print(f"[STEP 1] Extracting {len(files)} files...")
    raw_records = extract_directory(input_dir)

    # remove repeated headers/prompts before flattening newlines
    cleaned_records = remove_common_boilerplate(raw_records)

    raw_text_by_file = defaultdict(list)
    for rec in raw_records:
        txt = normalize_text(rec.get("text", ""))
        if txt:
            raw_text_by_file[rec["source_file"]].append(txt)

    print("[STEP 2] Loading embedding model & chunking...")
    engine = EmbeddingEngine()
    chunks = chunk_records(cleaned_records, engine.tokenizer, chunk_size=220, overlap=40)
    embeddings = engine.generate_embeddings([c["text"] for c in chunks]) if chunks else []

    print("[STEP 3] Running peer & external similarity...")
    internal_matches = SimilarityDetector(threshold=0.70).detect_internal(chunks, embeddings)
    external_matches = (
        ExternalDetector(engine, threshold=0.55).detect(chunks, reference_dir)
        if reference_dir.exists() else []
    )

    chunk_counts = defaultdict(int)
    for c in chunks:
        chunk_counts[c["source_file"]] += 1

    print("[STEP 4] Writing reports & summary matrix...")
    ai_detector = AILikelihoodDetector()
    explainer = ExplainabilityEngine()
    reports = []

    for path in files:
        fname = path.name
        full_text = " ".join(raw_text_by_file.get(fname, []))
        ai_res = ai_detector.analyze(full_text)
        report = explainer.build_document_report(
            filename=fname,
            internal_matches=internal_matches,
            external_matches=external_matches,
            ai_result=ai_res,
            chunk_count=chunk_counts[fname],
        )
        save_report(report, output_dir)
        reports.append(report)

    save_summary_matrix(reports, internal_matches, output_dir)
    print(f"[DONE] Processed {len(files)} files -> {output_dir.resolve()}")


def main():
    parser = argparse.ArgumentParser(description="Multimodal Submission Integrity Engine")
    parser.add_argument("--input_dir", required=True, help="Folder with PDF, DOCX, MP4 files")
    parser.add_argument("--output_dir", required=True, help="Output folder for reports")
    parser.add_argument("--reference_dir", default="reference_data", help="External reference folder")
    args = parser.parse_args()
    run_pipeline(args.input_dir, args.output_dir, args.reference_dir)


if __name__ == "__main__":
    main()
