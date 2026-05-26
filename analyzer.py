import re
from dataclasses import dataclass


@dataclass
class TextCapacity:
    word_count: int
    sentence_count: int
    question_count: int
    estimated_max_questions: int
    summary: str


def analyze_text_capacity(text: str, source_mode: str = "study") -> TextCapacity:
    raw_text = text or ""
    clean_text = _clean_spacing(text)
    words = re.findall(r"\b[A-Za-z0-9][A-Za-z0-9'-]*\b", clean_text)
    sentences = [
        item.strip()
        for item in re.split(r"(?<=[.!?])\s+|\n+", clean_text)
        if len(item.strip()) > 2
    ]
    question_lines = [
        item
        for item in re.split(r"\n+|(?<=\?)\s+", raw_text)
        if "?" in item or re.match(r"^\s*\d+[\).\s]+", item)
    ]

    word_count = len(words)
    sentence_count = len(sentences)
    question_count = len(question_lines)

    if source_mode == "question_bank" and question_count:
        estimated = max(1, min(20, question_count + word_count // 120))
    elif word_count < 8:
        estimated = 1 if word_count >= 3 else 0
    else:
        concept_signals = len(
            re.findall(
                r"\b(is|are|means|defined|because|therefore|used|process|method|type|example|advantage|difference)\b",
                clean_text.lower(),
            )
        )
        estimated = max(1, min(20, sentence_count + word_count // 90 + concept_signals // 4))

    summary = _build_summary(word_count, sentence_count, question_count, estimated, source_mode)
    return TextCapacity(
        word_count=word_count,
        sentence_count=sentence_count,
        question_count=question_count,
        estimated_max_questions=estimated,
        summary=summary,
    )


def _clean_spacing(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _build_summary(
    word_count: int,
    sentence_count: int,
    question_count: int,
    estimated: int,
    source_mode: str,
) -> str:
    if estimated == 0:
        return "Add a little more text before generating."
    if source_mode == "question_bank" and question_count:
        return f"Detected {question_count} existing question-like lines and estimated {estimated} fresh questions."
    if word_count < 12:
        return "Very small input, so the app will limit generation to one question."
    return f"Detected {sentence_count} content units and estimated {estimated} useful questions."
