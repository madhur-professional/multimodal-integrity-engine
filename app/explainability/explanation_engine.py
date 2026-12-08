class ExplainabilityEngine:
    @staticmethod
    def _format_loc(loc):
        if not loc:
            return {}
        out = {}
        if loc.get("page_number") is not None:
            out["page"] = loc["page_number"]
        ts = loc.get("timestamp")
        if ts:
            out["timestamp"] = ts.get("formatted") if isinstance(ts, dict) else str(ts)
        return out

    @staticmethod
    def _orient(match, filename):
        # flip source/matched so current document is always query_passage
        if match.get("source_file") == filename:
            return (
                match.get("matched_file"),
                match.get("source_chunk_id"),
                match.get("source_text", ""),
                match.get("matched_text", ""),
                match.get("source_location") or {},
                match.get("matched_location") or {},
            )
        if match.get("matched_file") == filename:
            return (
                match.get("source_file"),
                match.get("matched_chunk_id"),
                match.get("matched_text", ""),
                match.get("source_text", ""),
                match.get("matched_location") or {},
                match.get("source_location") or {},
            )
        return None

    def _build_entry(self, match, filename):
        oriented = self._orient(match, filename)
        if not oriented:
            return None, None
        matched_file, q_chunk_id, q_text, m_text, q_loc, m_loc = oriented
        q_fmt = self._format_loc(q_loc)
        m_fmt = self._format_loc(m_loc)

        location = {}
        if "page" in q_fmt:
            location["query_page"] = q_fmt["page"]
        if "timestamp" in q_fmt:
            location["query_timestamp"] = q_fmt["timestamp"]
        if "page" in m_fmt:
            location["matched_page"] = m_fmt["page"]
        if "timestamp" in m_fmt:
            location["matched_timestamp"] = m_fmt["timestamp"]

        entry = {
            "matched_file": matched_file,
            "similarity_score": match["similarity"],
            "query_passage": q_text,
            "matched_passage": m_text,
            "location": location,
        }
        return entry, q_chunk_id

    @staticmethod
    def _calc_coverage_pct(chunk_best_scores, total_chunks):
        if not total_chunks:
            return 0.0
        # avg max-similarity across matched chunks normalized by total chunks
        total = sum(chunk_best_scores.values())
        return round((total / total_chunks) * 100, 1)

    def build_document_report(self, filename, internal_matches, external_matches, ai_result, chunk_count):
        peer_matches = []
        multimodal_matches = []
        ext_list = []

        peer_chunk_best = {}
        ext_chunk_best = {}

        for m in internal_matches:
            entry, q_cid = self._build_entry(m, filename)
            if not entry:
                continue
            sim = entry["similarity_score"]
            if q_cid is not None:
                peer_chunk_best[q_cid] = max(peer_chunk_best.get(q_cid, 0.0), sim)

            # separate video-to-text matches from doc-to-doc matches
            is_multimodal = filename.lower().endswith(".mp4") or entry["matched_file"].lower().endswith(".mp4")
            if is_multimodal:
                multimodal_matches.append(entry)
            else:
                peer_matches.append(entry)

        for m in external_matches:
            entry, q_cid = self._build_entry(m, filename)
            if not entry:
                continue
            sim = entry["similarity_score"]
            if q_cid is not None:
                ext_chunk_best[q_cid] = max(ext_chunk_best.get(q_cid, 0.0), sim)
            ext_list.append(entry)

        peer_matches.sort(key=lambda x: x["similarity_score"], reverse=True)
        multimodal_matches.sort(key=lambda x: x["similarity_score"], reverse=True)
        ext_list.sort(key=lambda x: x["similarity_score"], reverse=True)

        peer_pct = self._calc_coverage_pct(peer_chunk_best, chunk_count)
        ext_pct = self._calc_coverage_pct(ext_chunk_best, chunk_count)
        ai_prob = float(ai_result.get("score", 0.0))

        max_sim = max(
            [x["similarity_score"] for x in peer_matches + multimodal_matches + ext_list] or [0.0]
        )

        # risk rules: high if >=50% overlap, >=0.85 chunk match, or >=70% AI signal
        if chunk_count == 0:
            risk = "UNASSESSABLE"
            summary = "No extractable text or audio found (empty/silent/corrupted file)."
        elif peer_pct >= 50 or ext_pct >= 50 or max_sim >= 0.85 or ai_prob >= 70:
            risk = "HIGH"
        elif peer_pct >= 20 or ext_pct >= 20 or ai_prob >= 45:
            risk = "MEDIUM"
        else:
            risk = "LOW"

        if chunk_count > 0:
            parts = []
            if peer_matches or multimodal_matches:
                parts.append(
                    f"{len(peer_matches)} peer match(es) and {len(multimodal_matches)} multimodal match(es) detected (max similarity {max_sim:.2f})."
                )
            if ext_list:
                parts.append(f"{len(ext_list)} external reference match(es) found.")
            if ai_prob >= 45:
                parts.append(f"Elevated AI-pattern signal ({ai_prob}%).")
            summary = " ".join(parts) if parts else "No significant plagiarism or AI-pattern signals detected."

        return {
            "document_id": filename,
            "total_integrity_risk": risk,
            "scores": {
                "peer_similarity_percentage": peer_pct,
                "external_similarity_percentage": ext_pct,
                "ai_generated_probability": ai_prob,
            },
            "peer_matches": peer_matches,
            "multimodal_matches": multimodal_matches,
            "external_matches": ext_list,
            "ai_details": ai_result,
            "chunk_count": chunk_count,
            "explanations": summary,
        }

    @staticmethod
    def to_markdown(report):
        scores = report["scores"]
        lines = [
            f"# Integrity Report: {report['document_id']}",
            "",
            f"- **Total Integrity Risk:** {report['total_integrity_risk']}",
            f"- **Peer Similarity:** {scores['peer_similarity_percentage']}%",
            f"- **External Similarity:** {scores['external_similarity_percentage']}%",
            f"- **AI-Generated Probability:** {scores['ai_generated_probability']}%",
            f"- **Summary:** {report['explanations']}",
            "",
        ]

        for title, key in [
            ("Peer Matches", "peer_matches"),
            ("Multimodal Matches", "multimodal_matches"),
            ("External Reference Matches", "external_matches"),
        ]:
            items = report.get(key, [])
            lines.append(f"## {title} ({len(items)})")
            if not items:
                lines.append("None.")
            for idx, item in enumerate(items, 1):
                loc_str = ", ".join(f"{k}: {v}" for k, v in item["location"].items()) or "N/A"
                lines.extend([
                    f"### Match {idx}: `{item['matched_file']}` ({round(item['similarity_score'] * 100, 1)}%)",
                    f"- **Location:** {loc_str}",
                    f"- **Query Passage:** > {item['query_passage']}",
                    f"- **Matched Passage:** > {item['matched_passage']}",
                    "",
                ])
            lines.append("")

        return "\n".join(lines)
