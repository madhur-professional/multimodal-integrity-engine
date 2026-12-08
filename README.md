# Multimodal Submission Integrity & Plagiarism Detection Engine

Python pipeline to extract text from `.pdf`, `.docx`, and `.mp4` submissions, index chunks with sentence embeddings, check internal peer overlap, external reference overlap, and AI-pattern signals, and output JSON + Markdown reports.

## Setup & Run

Requires Python 3.10+ and `ffmpeg` on system PATH (needed for `.mp4` audio extraction).

```bash
pip install -r requirements.txt
python run_integrity_check.py --input_dir ./sample_submissions --output_dir ./reports
```

To run evaluation and update `EVALUATION.md`:

```bash
python evaluate.py
```

If you add new files to `sample_submissions/`, you can generate a starter manifest with:

```bash
python evaluate.py --init-manifest
```

## Project Structure

- `run_integrity_check.py`: main CLI script that runs extraction, chunking, similarity checks, and report generation
- `app/extractors/`: PDF (`PyMuPDF`), DOCX (`python-docx`), and MP4 (`ffmpeg` + `faster-whisper` tiny) extractors
- `app/preprocessing/`: whitespace cleanup, cross-doc boilerplate removal, and token chunking (`220` tokens, `40` overlap)
- `app/embeddings/`: `all-MiniLM-L6-v2` wrapper and `VectorIndex`
- `app/detectors/`: internal peer similarity, external reference check (`reference_data/`), and heuristic AI detector
- `app/explainability/`: builds per-file JSON/Markdown reports matching the output schema
- `sample_submissions/`: 19 test files + `dataset_manifest.json`
- `EVALUATION.md`: metrics, confusion matrix, failure cases, and trade-offs

## How It Works

1. Extract text from PDFs (with page numbers), DOCX (paragraphs + tables), and MP4 audio (Whisper tiny with timestamps). Repeated headers/prompts across documents are stripped before flattening newlines.
2. Chunk cleaned text into 220-token windows with 40-token overlap and encode them with `all-MiniLM-L6-v2` (L2-normalized 384-d vectors).
3. Query `VectorIndex` for each chunk while excluding chunks from the same `source_file` (no self-matches).
4. Run external reference check against `reference_data/` and score AI-pattern likelihood using sentence-length variation, vocabulary diversity, and formal transition markers (kept heuristic so it runs offline on CPU without paid APIs).
5. Save `<name>_report.json`, `<name>_report.md`, plus `summary_matrix.json` and `summary_matrix.md` in `reports/`.

## Assumptions

- Sample MP4 clips are short (10-60s) English audio; silent or broken files are marked `UNASSESSABLE` instead of crashing.
- Similarity `>= 0.70` is treated as a match; `>= 0.85` or `>= 50%` chunk coverage marks risk as `HIGH`.
- External plagiarism check uses local files in `reference_data/` to avoid web-scraping rate limits.
- Used AI coding tools occasionally for debugging and boilerplate; reviewed and tested all code locally.

## Scaling to 10,000 Documents

Running 10,000+ submissions concurrently would overload a single-process script, so in production I would split it into async stages:

- Ingestion & Queues: store uploads in S3/GCS and push jobs to Redis/RabbitMQ. Run separate worker pools: CPU workers for PDF/DOCX and GPU workers for `ffmpeg` + `faster-whisper`.
- Embedding Cache: batch chunk encoding on GPU and cache embeddings by SHA-256 content hash so repeated boilerplate or re-uploads are not encoded twice.
- Vector DB: ~10,000 docs at ~20 chunks each = ~200k vectors (~307 MB raw float32). Replace the in-memory NumPy index with FAISS (`IndexHNSWFlat`) or Qdrant using HNSW so queries stay fast instead of doing `O(N^2)` comparisons.
- Main Bottleneck: video transcription is the slowest and costliest step, so isolating it in its own autoscaling GPU queue keeps text submissions fast.
