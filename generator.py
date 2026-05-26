import streamlit as st
import re

@st.cache_resource
def load_model(local_files_only: bool = True):
    from model import DEFAULT_CACHE_DIR, DEFAULT_MODEL_NAME, load_model_and_tokenizer

    return load_model_and_tokenizer(
        model_name=DEFAULT_MODEL_NAME,
        cache_dir=DEFAULT_CACHE_DIR,
        local_files_only=local_files_only,
    )


def _parse_questions(text: str) -> list[str]:
    lines = [ln.strip(" \t-") for ln in text.splitlines() if ln.strip()]
    cleaned: list[str] = []
    for ln in lines:
        if ln[:2].isdigit() and ln[2:3] in [".", ")"]:
            ln = ln[3:].strip()
        elif ln[:1].isdigit() and ln[1:2] in [".", ")"]:
            ln = ln[2:].strip()
        if ln and ln not in cleaned:
            cleaned.append(ln)
    if cleaned:
        return cleaned
    # Fallback: split on question marks.
    parts = [p.strip() for p in text.split("?") if p.strip()]
    return [p + "?" for p in parts if p]


def _normalize_question(question: str) -> str:
    question = " ".join((question or "").strip().split())
    question = question.rstrip(". ")
    if question and not question.endswith("?"):
        question += "?"
    return question


def _content_units(text: str) -> list[str]:
    clean_text = re.sub(r"\s+", " ", text or "").strip()
    units = [
        unit.strip(" .;:")
        for unit in re.split(r"(?<=[.!?])\s+|;\s+|\n+", clean_text)
        if len(unit.strip()) > 8
    ]
    if units:
        return units
    words = clean_text.split()
    return [" ".join(words[i : i + 12]).strip() for i in range(0, len(words), 12) if words[i : i + 12]]


def _fallback_questions(text: str, needed: int, existing: list[str]) -> list[str]:
    if needed <= 0:
        return []

    existing_set = {q.lower() for q in existing}
    templates = [
        "What does the text say about {unit}?",
        "Explain {unit}.",
        "Why is {unit} important in this context?",
        "Describe {unit} based on the text.",
        "Write a short note on {unit}.",
        "What are the key points about {unit}?",
    ]
    fallback: list[str] = []

    units = [_shorten_unit(unit) for unit in _content_units(text)]
    units = [unit for unit in units if unit]

    for round_index in range(len(templates)):
        for unit_index, unit in enumerate(units):
            template = templates[(round_index + unit_index) % len(templates)]
            question = _normalize_question(template.format(unit=unit))
            key = question.lower()
            if key not in existing_set:
                fallback.append(question)
                existing_set.add(key)
            if len(fallback) >= needed:
                return fallback

    return fallback


def _shorten_unit(unit: str) -> str:
    unit = re.sub(r"^\d+[\).\s]+", "", unit.strip())
    verb_match = re.match(
        r"^(.+?)\s+(is|are|was|were|uses|use|connects|connect|defines|define|forward|forwards|allows|allow|provides|provide)\b",
        unit,
        re.IGNORECASE,
    )
    if verb_match and len(verb_match.group(1).split()) <= 6:
        unit = verb_match.group(1)
    words = unit.split()
    if len(words) > 14:
        unit = " ".join(words[:14])
    return unit[:120].strip(" ,")


def _tiny_text_question(text: str) -> str | None:
    clean_text = " ".join((text or "").strip().split())
    words = clean_text.split()
    if not 3 <= len(words) <= 12:
        return None

    match = re.match(r"^(.+?)\s+(is|are|was|were)\s+(.+?)[.!?]?$", clean_text, re.IGNORECASE)
    if match:
        subject = match.group(1).strip()
        complement = match.group(3).strip()
        if subject.lower() in {"he", "she", "they", "it"}:
            return f"Who is {subject.lower()}?"
        return f"What is {subject}?"

    return f"What does the text say about {' '.join(words[:3])}?"

def generate_questions(
    text: str,
    num_questions: int,
    q_type: str = "descriptive",
    local_files_only: bool = True,
) -> list:
    tiny_question = _tiny_text_question(text)
    if num_questions == 1 and tiny_question:
        return [tiny_question]

    import torch

    model, tokenizer, device = load_model(local_files_only=local_files_only)
    
    chunk_size = 900
    chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)][:2]
    
    questions = []
    
    for chunk in chunks:
        if len(questions) >= num_questions:
            break
            
        word_count = len(chunk.split())
        if num_questions == 1 and word_count <= 12:
            prompt = (
                "Create exactly one simple question that can be answered only from this sentence. "
                "Do not add facts that are not present.\n\n"
                f"SENTENCE: {chunk}\n\n"
                "QUESTION:"
            )
        else:
            prompt = (
                f"Generate {num_questions} {q_type} questions from the text below.\n"
                "Every question must be answerable only from the text. "
                "Return ONLY a numbered list, one question per line.\n\n"
                f"TEXT:\n{chunk}\n\n"
                "QUESTIONS:\n"
                "1."
            )
        
        inputs = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True).to(device)
        
        with torch.inference_mode():
            outputs = model.generate(
                **inputs,
                max_new_tokens=min(180, 28 * max(1, num_questions)),
                num_return_sequences=1,
                do_sample=False,
            )
        
        decoded = tokenizer.decode(outputs[0], skip_special_tokens=True)
        for q in _parse_questions(decoded):
            question = _normalize_question(q)
            if question and question not in questions:
                questions.append(question)
            if len(questions) >= num_questions:
                break
    
    if len(questions) < num_questions:
        questions.extend(_fallback_questions(text, num_questions - len(questions), questions))

    return questions[:num_questions]
