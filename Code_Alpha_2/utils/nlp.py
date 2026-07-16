from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


_WORD_RE = re.compile(r"[^a-z0-9\s]")
_SPACE_RE = re.compile(r"\s+")


def preprocess_text(text: str) -> str:
    text = text.lower().strip()
    text = _WORD_RE.sub(" ", text)
    text = _SPACE_RE.sub(" ", text)
    return text.strip()


@dataclass
class MatchResult:
    question: str
    answer: str
    confidence: float
    category: str
    related_questions: List[str]
    matched: bool


class FAQMatcher:
    def __init__(self) -> None:
        self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self._faq_rows: List[Dict[str, str]] = []
        self._matrix = None

    def build(self, faqs: Sequence[Dict[str, str]]) -> None:
        self._faq_rows = [dict(row) for row in faqs]
        questions = [preprocess_text(row.get("question", "")) for row in self._faq_rows]
        if questions:
            self._matrix = self._vectorizer.fit_transform(questions)
        else:
            self._matrix = None

    def best_match(self, query: str, min_confidence: float = 0.15) -> MatchResult:
        clean_query = preprocess_text(query)
        if not clean_query or not self._faq_rows or self._matrix is None:
            return MatchResult(
                question="",
                answer="I could not find a matching FAQ yet. Please add FAQs to get better answers.",
                confidence=0.0,
                category="General",
                related_questions=[],
                matched=False,
            )

        query_vector = self._vectorizer.transform([clean_query])
        scores = cosine_similarity(query_vector, self._matrix).flatten()
        ranking = scores.argsort()[::-1]
        best_index = int(ranking[0])
        best_score = float(scores[best_index])
        best_row = self._faq_rows[best_index]

        related = []
        for index in ranking[1:4]:
            if index == best_index:
                continue
            candidate = self._faq_rows[int(index)].get("question", "")
            if candidate:
                related.append(candidate)

        matched = best_score >= min_confidence
        # Always return the best-match answer so the user gets a helpful reply.
        # If the confidence is below the threshold, mark it as low-confidence in the text.
        best_answer = best_row.get("answer", "")
        if matched:
            answer = best_answer
        else:
            answer = f"{best_answer}\n\n(Note: low confidence match — try rephrasing the question or add more FAQs.)"
        return MatchResult(
            question=best_row.get("question", "") if matched else "",
            answer=answer,
            confidence=best_score,
            category=best_row.get("category", "General"),
            related_questions=related,
            matched=matched,
        )

    def questions(self) -> List[str]:
        return [row.get("question", "") for row in self._faq_rows if row.get("question")]
