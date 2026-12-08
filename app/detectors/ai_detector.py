import re
import numpy as np


AI_MARKERS = {
    "furthermore", "moreover", "therefore", "however", "additionally",
    "consequently", "nevertheless", "in conclusion", "in summary",
    "crucial role", "significantly", "increasingly", "essential",
    "comprehensive", "framework", "leverage", "optimize", "enhance",
}


class AILikelihoodDetector:
    def analyze(self, text):
        if not text or len(text.split()) < 40:
            return {
                "score": 0.0,
                "label": "insufficient_text",
                "method": "heuristic",
                "explanation": "Need at least 40 words to score.",
            }

        words = re.findall(r"\b[\w']+\b", text.lower())
        sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
        sent_lens = [len(s.split()) for s in sentences] or [0]

        unique_ratio = len(set(words)) / max(len(words), 1)
        avg_len = float(np.mean(sent_lens))
        # low variation = uniform sentence lengths (common in LLM text)
        variation = float(np.std(sent_lens) / max(avg_len, 1))
        lower_text = text.lower()
        marker_hits = sum(1 for m in AI_MARKERS if m in lower_text)

        # combine diversity, burstiness, sentence length, and formal markers into 0-100 score
        score = 0.0
        if unique_ratio < 0.55:
            score += 20
        if variation < 0.30:
            score += 30
        if avg_len >= 15:
            score += 15
        if marker_hits >= 2:
            score += min(35, marker_hits * 10)

        score = round(min(score, 100.0), 1)
        if score >= 60:
            label = "high_pattern_signal"
        elif score >= 35:
            label = "moderate_pattern_signal"
        else:
            label = "low_pattern_signal"

        return {
            "score": score,
            "label": label,
            "method": "heuristic_burstiness_and_markers",
            "explanation": "Based on sentence length uniformity and formal transition markers; not proof of AI authorship.",
            "features": {
                "word_count": len(words),
                "unique_word_ratio": round(unique_ratio, 3),
                "avg_sentence_length": round(avg_len, 2),
                "sentence_variation": round(variation, 3),
                "ai_marker_hits": marker_hits,
            },
        }
