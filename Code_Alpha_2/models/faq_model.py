from __future__ import annotations

from typing import Dict, Iterable, List, Optional

from utils.llm import generate_answer_with_openai
from utils.nlp import FAQMatcher, MatchResult


class FAQModel:
    def __init__(self, db) -> None:
        self.db = db
        self.matcher = FAQMatcher()
        self.reload()

    def reload(self, search_term: str = "") -> None:
        self._faqs = self.db.list_faqs(search_term)
        self.matcher.build(self._faqs)

    def all_faqs(self) -> List[Dict[str, str]]:
        return list(self._faqs)

    def answer(self, question: str) -> MatchResult:
        # Basic small-talk handling: return friendly canned replies for greetings
        q = (question or "").strip().lower()
        if not q:
            return self.matcher.best_match(question)

        greetings = ("hi", "hello", "hey", "hi there", "hello there")
        if any(q == g or q.startswith(g + " ") or q.startswith(g + "!") for g in greetings):
            return MatchResult(
                question="",
                answer="Hello! I'm the FAQ chatbot — ask me about the app or type a question.",
                confidence=1.0,
                category="ChitChat",
                related_questions=[],
                matched=True,
            )

        if "how are you" in q or q.startswith("how r u") or q.startswith("how're you"):
            return MatchResult(
                question="",
                answer="I'm a bot — I don't have feelings, but I'm here to help you with FAQs!",
                confidence=1.0,
                category="ChitChat",
                related_questions=[],
                matched=True,
            )

        # Provide a helpful usage guide for questions about how to use the app
        usage_triggers = ("how i can use this", "how can i use this", "how do i use this", "how to use", "how i use", "how do i use")
        if any(t in q for t in usage_triggers) or q.startswith("how to"):
            return MatchResult(
                question="",
                answer=(
                    "To use this FAQ chatbot:\n"
                    "1) Register or log in from the login screen.\n"
                    "2) Open the Chatbot page and type your question.\n"
                    "3) If the answer isn't accurate, try rephrasing or add/edit FAQs in FAQ Management.\n"
                    "4) View past conversations in History and export reports from Reports."
                ),
                confidence=1.0,
                category="Usage",
                related_questions=[],
                matched=True,
            )

        best_match = self.matcher.best_match(question)
        if best_match.matched:
            return best_match

        ai_answer = generate_answer_with_openai(
            question,
            best_match.question,
            best_match.answer,
            best_match.related_questions,
        )
        if ai_answer:
            return MatchResult(
                question=best_match.question,
                answer=ai_answer,
                confidence=best_match.confidence,
                category="AI Fallback",
                related_questions=best_match.related_questions,
                matched=True,
            )
        return best_match

    def add(self, question: str, answer: str, category: str = "General") -> int:
        faq_id = self.db.add_faq(question, answer, category)
        self.reload()
        return faq_id

    def update(self, faq_id: int, question: str, answer: str, category: str) -> None:
        self.db.update_faq(faq_id, question, answer, category)
        self.reload()

    def delete(self, faq_id: int) -> None:
        self.db.delete_faq(faq_id)
        self.reload()

    def import_rows(self, rows: Iterable[Dict[str, str]]) -> int:
        count = self.db.import_faq_rows(rows)
        self.reload()
        return count
