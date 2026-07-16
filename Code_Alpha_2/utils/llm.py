from __future__ import annotations

import os
from typing import List, Optional

try:
    import openai
except ImportError:  # pragma: no cover
    openai = None


def generate_answer_with_openai(
    question: str,
    matched_question: str,
    matched_answer: str,
    related_questions: List[str],
) -> Optional[str]:
    if openai is None:
        return None

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None

    openai.api_key = api_key
    prompt = (
        "You are an FAQ assistant. Use the matched FAQ and related questions to answer the user's question. "
        "If the FAQ is a poor match, still provide a helpful, concise answer based on the FAQ context. "
        "Do not invent unrelated facts.\n\n"
        f"User question: {question}\n"
        f"Matched FAQ question: {matched_question}\n"
        f"Matched FAQ answer: {matched_answer}\n"
        f"Related questions: {', '.join(related_questions) if related_questions else 'none'}\n\n"
        "Answer:" 
    )

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You answer user questions using FAQ content."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=250,
            temperature=0.7,
        )
        choice = response.choices[0]
        return choice.message.content.strip()
    except Exception:
        return None
