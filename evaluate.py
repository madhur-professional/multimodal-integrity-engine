import argparse
import json
from itertools import combinations
from pathlib import Path

THRESHOLD = 0.70
MANIFEST_PATH = Path("sample_submissions/dataset_manifest.json")
INPUT_DIR = Path("sample_submissions")
REPORTS_DIR = Path("reports")
OUTPUT_PATH = Path("EVALUATION.md")
SUPPORTED_EXTS = {".pdf", ".docx", ".mp4"}


def init_manifest():
    # build starter manifest from current files in sample_submissions
    files = [
        p for p in sorted(INPUT_DIR.iterdir())
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
    ]
    docs = []
    for p in files:
        is_copy = "copy" in p.stem.lower()
        group = p.stem.lower().replace(" copy", "").replace(" ", "_")
        docs.append({
            "filename": p.name,
            "ground_truth": "exact_copy" if is_copy else "original",
            "group": group,
        })
    MANIFEST_PATH.write_text(
        json.dumps({"documents": docs, "note": "Auto-generated starter manifest; adjust groups as needed."}, indent=4),
        encoding="utf-8",
    )
    print(f"[DONE] Generated starter manifest for {len(docs)} files -> {MANIFEST_PATH}")


def load_reports():
    reports = []
    for p in sorted(REPORTS_DIR.glob("*_report.json")):
        reports.append(json.loads(p.read_text(encoding="utf-8")))
    return reports


def load_manifest_groups():
    if not MANIFEST_PATH.exists():
        return {}
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {
        d["filename"]: d["group"]
        for d in data.get("documents", [])
        if "filename" in d and "group" in d
    }


def evaluate():
    reports = load_reports()
    if not reports:
        print("[WARNING] No *_report.json files found in reports/. Run run_integrity_check.py first.")
        return

    doc_ids = [r.get("document_id") or r.get("document") for r in reports]
    pair_scores = {}

    for r in reports:
        curr = r.get("document_id") or r.get("document")
        for m in r.get("peer_matches", []) + r.get("multimodal_matches", []):
            other = m.get("matched_file")
            if not other or other == curr:
                continue
            pair = tuple(sorted((curr, other)))
            pair_scores[pair] = max(pair_scores.get(pair, 0.0), float(m.get("similarity_score", 0.0)))

    lines = [
        "# Evaluation Report",
        "",
        "## 1. Folder Summary",
        "",
        f"- **Documents evaluated:** {len(reports)}",
        f"- **Similarity threshold:** {THRESHOLD:.2f}",
        "",
        "| Document | Risk | Peer % | External % | AI Prob % |",
        "|---|---|---:|---:|---:|",
    ]
    for r in reports:
        s = r.get("scores", {})
        lines.append(
            f"| {r.get('document_id')} | {r.get('total_integrity_risk')} | "
            f"{s.get('peer_similarity_percentage', 0.0)} | "
            f"{s.get('external_similarity_percentage', 0.0)} | "
            f"{s.get('ai_generated_probability', 0.0)} |"
        )

    # pair-level ground-truth metrics if manifest defines groups for current files
    groups = load_manifest_groups()
    eval_docs = [d for d in doc_ids if d in groups]

    if len(eval_docs) >= 2:
        results = []
        for a, b in combinations(eval_docs, 2):
            pair = tuple(sorted((a, b)))
            actual = int(groups[a] == groups[b])
            score = pair_scores.get(pair, 0.0)
            results.append({"a": a, "b": b, "actual": actual, "pred": int(score >= THRESHOLD), "score": score})

        tp = sum(r["actual"] == 1 and r["pred"] == 1 for r in results)
        fp = sum(r["actual"] == 0 and r["pred"] == 1 for r in results)
        tn = sum(r["actual"] == 0 and r["pred"] == 0 for r in results)
        fn = sum(r["actual"] == 1 and r["pred"] == 0 for r in results)

        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
        acc = (tp + tn) / len(results) if results else 0.0

        lines.extend([
            "",
            "## 2. Ground-Truth Confusion Matrix",
            "",
            "| | Predicted related | Predicted unrelated |",
            "|---|---:|---:|",
            f"| Actually related | TP = {tp} | FN = {fn} |",
            f"| Actually unrelated | FP = {fp} | TN = {tn} |",
            "",
            "## 3. Performance Metrics",
            "",
            "| Metric | Result |",
            "|---|---:|",
            f"| Accuracy | {acc:.4f} |",
            f"| Precision | {precision:.4f} |",
            f"| Recall | {recall:.4f} |",
            f"| F1-score | {f1:.4f} |",
        ])
        print(f"TP={tp} FP={fp} TN={tn} FN={fn} | Precision={precision:.4f} Recall={recall:.4f} F1={f1:.4f}")
    else:
        detected_pairs = [(p, s) for p, s in sorted(pair_scores.items(), key=lambda x: x[1], reverse=True) if s >= THRESHOLD]
        lines.extend([
            "",
            "## 2. Detected High-Similarity Pairs",
            "",
        ])
        if detected_pairs:
            for (a, b), s in detected_pairs:
                lines.append(f"- `{a}` <-> `{b}`: **{s:.2%}** max similarity")
        else:
            lines.append("No pairs exceeded the similarity threshold.")
        lines.append("")
        lines.append("*Note: Add a `\"group\"` field to `sample_submissions/dataset_manifest.json` for these files to compute Precision/Recall/F1.*")
        print(f"Evaluated {len(reports)} reports dynamically. High-similarity pairs: {len(detected_pairs)}")

    lines.extend([
        "",
        "## Failure Analysis",
        "",
        "1. Shared domain wording (false positives): unrelated flow/product docs like `Admin Order Management Flow` vs `Proposal for AI Restaurant & Cafe Assistant` (~70.9% similarity) or generic architecture sections (`AI_Talking_Pet_Master_Blueprint_v2.docx` vs `bazaarx_php_security_audit_report.docx` at ~89.5%) crossed the `0.70` threshold. Fix: raise the peer threshold to `0.78-0.80` or combine embedding similarity with lexical overlap / BM25 re-ranking.",
        "2. Silent video (`video3.mp4`): videos with no audio track fail `ffmpeg` extraction and produce zero transcript chunks. Fix: mark them `UNASSESSABLE` (done) and optionally run OCR on sampled video frames for on-screen text.",
        "",
        "## Trade-offs & Limitations",
        "",
        "- Lower threshold improves recall but flags shared domain terminology as false positives.",
        "- Higher threshold improves precision but can miss heavy paraphrasing.",
        "- Silent/corrupted videos produce no transcript and are marked `UNASSESSABLE`.",
        "- AI likelihood is a heuristic pattern signal, not proof of AI authorship.",
    ])

    OUTPUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[DONE] Updated {OUTPUT_PATH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate integrity reports")
    parser.add_argument("--init-manifest", action="store_true", help="Auto-generate starter dataset_manifest.json from sample_submissions/")
    args = parser.parse_args()

    if args.init_manifest:
        init_manifest()
    else:
        evaluate()
