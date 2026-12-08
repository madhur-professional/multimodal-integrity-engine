# Evaluation Report

## 1. Folder Summary

- **Documents evaluated:** 19
- **Similarity threshold:** 0.70

| Document | Risk | Peer % | External % | AI Prob % |
|---|---|---:|---:|---:|
| Admin Order Management Flow-2026-08-25-074943 copy.pdf | HIGH | 100.0 | 0.0 | 35.0 |
| Admin Order Management Flow-2026-08-25-074943.pdf | HIGH | 100.0 | 0.0 | 35.0 |
| AI Engineer Assignment.pdf | LOW | 0.0 | 0.0 | 40.0 |
| AI_Talking_Pet_Detailed_Monthly_Cost_Scenarios.docx | HIGH | 94.8 | 0.0 | 55.0 |
| AI_Talking_Pet_Master_Blueprint_v2.docx | HIGH | 11.0 | 0.0 | 50.0 |
| AI_Talking_Pet_PRD_TRD_Workflow_Cost_Optimization.docx | HIGH | 100.0 | 0.0 | 55.0 |
| bazaarx_php_security_audit_report.docx | HIGH | 4.9 | 0.0 | 20.0 |
| bazaarx_php_security_report.pdf | HIGH | 45.4 | 0.0 | 20.0 |
| cold_chain_logistics_original.pdf | LOW | 0.0 | 0.0 | 0.0 |
| Copy of Proposal for AI Restaurant & Café Assistant (MVP) copy.pdf | HIGH | 100.0 | 0.0 | 35.0 |
| Copy of Proposal for AI Restaurant & Café Assistant (MVP).pdf | HIGH | 100.0 | 0.0 | 35.0 |
| Customer Interaction Flow-2026-08-25-074813 copy.pdf | HIGH | 100.0 | 0.0 | 35.0 |
| Customer Interaction Flow-2026-08-25-074813.pdf | HIGH | 100.0 | 0.0 | 35.0 |
| meeting_transcript_notes.pdf | HIGH | 73.2 | 0.0 | 0.0 |
| talking_cat_doc.docx | HIGH | 100.0 | 0.0 | 55.0 |
| urban_transit_original.docx | MEDIUM | 0.0 | 0.0 | 45.0 |
| video1.mp4 | LOW | 7.3 | 0.0 | 0.0 |
| video2.mp4 | LOW | 0.0 | 0.0 | 0.0 |
| video3.mp4 | UNASSESSABLE | 0.0 | 0.0 | 0.0 |

## 2. Ground-Truth Confusion Matrix

| | Predicted related | Predicted unrelated |
|---|---:|---:|
| Actually related | TP = 10 | FN = 1 |
| Actually unrelated | FP = 5 | TN = 137 |

## 3. Performance Metrics

| Metric | Result |
|---|---:|
| Accuracy | 0.9608 |
| Precision | 0.6667 |
| Recall | 0.9091 |
| F1-score | 0.7692 |

## Failure Analysis

1. Shared domain wording (false positives): unrelated flow/product docs like `Admin Order Management Flow` vs `Proposal for AI Restaurant & Cafe Assistant` (~70.9% similarity) or generic architecture sections (`AI_Talking_Pet_Master_Blueprint_v2.docx` vs `bazaarx_php_security_audit_report.docx` at ~89.5%) crossed the `0.70` threshold. Fix: raise the peer threshold to `0.78-0.80` or combine embedding similarity with lexical overlap / BM25 re-ranking.
2. Silent video (`video3.mp4`): videos with no audio track fail `ffmpeg` extraction and produce zero transcript chunks. Fix: mark them `UNASSESSABLE` (done) and optionally run OCR on sampled video frames for on-screen text.

## Trade-offs & Limitations

- Lower threshold improves recall but flags shared domain terminology as false positives.
- Higher threshold improves precision but can miss heavy paraphrasing.
- Silent/corrupted videos produce no transcript and are marked `UNASSESSABLE`.
- AI likelihood is a heuristic pattern signal, not proof of AI authorship.
