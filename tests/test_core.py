import numpy as np

from app.detectors.similarity_detector import SimilarityDetector
from app.explainability.explanation_engine import ExplainabilityEngine
from app.extractors.pdf_extractor import extract_pdf
from app.extractors.video_extractor import extract_video
from app.preprocessing.text_cleaner import remove_common_boilerplate


def test_boilerplate_removal():
    prompt = "Case Study Prompt: Evaluate the supply chain bottlenecks for Q4."
    records = [
        {"source_file": "a.pdf", "text": f"{prompt}\nUnique analysis for doc A."},
        {"source_file": "b.pdf", "text": f"{prompt}\nDifferent analysis for doc B."},
        {"source_file": "c.pdf", "text": f"{prompt}\nAnother original view in doc C."},
    ]
    cleaned = remove_common_boilerplate(records, document_ratio=0.5)
    assert len(cleaned) == 3
    for rec in cleaned:
        assert "Case Study Prompt" not in rec["text"]


def test_self_match_excluded():
    chunks = [
        {"chunk_id": 1, "source_file": "a.pdf", "text": "hello world", "page_number": 1},
        {"chunk_id": 2, "source_file": "a.pdf", "text": "hello world", "page_number": 2},
        {"chunk_id": 3, "source_file": "b.pdf", "text": "hello world", "page_number": 1},
    ]
    embs = np.array([[1.0, 0.0], [1.0, 0.0], [1.0, 0.0]], dtype=np.float32)
    matches = SimilarityDetector(threshold=0.70).detect_internal(chunks, embs)
    assert all(m["source_file"] != m["matched_file"] for m in matches)
    assert len(matches) == 2


def test_degraded_files_handled_gracefully(tmp_path):
    empty_pdf = tmp_path / "empty.pdf"
    empty_pdf.write_bytes(b"")
    missing_mp4 = tmp_path / "missing.mp4"
    assert extract_pdf(empty_pdf) == []
    assert extract_video(missing_mp4) == []


def test_report_schema_and_unassessable():
    engine = ExplainabilityEngine()
    report = engine.build_document_report(
        filename="silent.mp4",
        internal_matches=[],
        external_matches=[],
        ai_result={"score": 0.0},
        chunk_count=0,
    )
    assert report["document_id"] == "silent.mp4"
    assert report["total_integrity_risk"] == "UNASSESSABLE"
    assert set(report["scores"].keys()) == {
        "peer_similarity_percentage",
        "external_similarity_percentage",
        "ai_generated_probability",
    }
