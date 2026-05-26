import streamlit as st

@st.cache_resource
def load_model(local_files_only: bool = True):
    from model import DEFAULT_CACHE_DIR, DEFAULT_MODEL_NAME, load_model_and_tokenizer

    return load_model_and_tokenizer(
        model_name=DEFAULT_MODEL_NAME,
        cache_dir=DEFAULT_CACHE_DIR,
        local_files_only=local_files_only,
    )

def classify_difficulty(question: str, local_files_only: bool = True) -> str:
    import torch

    model, tokenizer, device = load_model(local_files_only=local_files_only)
    
    prompt = f"Analyze the difficulty level of this question. Consider the thinking required, knowledge needed, and problem-solving complexity. Answer with only: Easy, Medium, or Hard.\n\nQuestion: {question}\n\nDifficulty:"
    
    inputs = tokenizer(prompt, return_tensors="pt", max_length=200, truncation=True).to(device)
    
    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=3,
            num_return_sequences=1,
            do_sample=False,
        )
    
    result = tokenizer.decode(outputs[0], skip_special_tokens=True).strip().lower()
    
    if "easy" in result:
        return "Easy"
    elif "medium" in result:
        return "Medium"
    elif "hard" in result:
        return "Hard"
    else:
        return "Medium"


def classify_difficulty_batch(questions: list[str], local_files_only: bool = True) -> list[str]:
    if not questions:
        return []

    import torch

    model, tokenizer, device = load_model(local_files_only=local_files_only)

    numbered = "\n".join([f"{i+1}. {q}" for i, q in enumerate(questions)])
    prompt = (
        "Classify the difficulty for each question.\n"
        "Use ONLY one of: Easy, Medium, Hard.\n"
        "Return ONLY a numbered list with the same count.\n\n"
        f"QUESTIONS:\n{numbered}\n\n"
        "DIFFICULTY:\n1."
    )

    inputs = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True).to(device)
    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=min(36, 4 * len(questions) + 4),
            num_return_sequences=1,
            do_sample=False,
        )

    decoded = tokenizer.decode(outputs[0], skip_special_tokens=True)
    lines = [ln.strip() for ln in decoded.splitlines() if ln.strip()]

    results: list[str] = []
    for ln in lines:
        if ln[:2].isdigit() and ln[2:3] in [".", ")"]:
            ln = ln[3:].strip()
        elif ln[:1].isdigit() and ln[1:2] in [".", ")"]:
            ln = ln[2:].strip()
        low = ln.lower()
        if "easy" in low:
            results.append("Easy")
        elif "hard" in low:
            results.append("Hard")
        elif "medium" in low:
            results.append("Medium")

    if len(results) < len(questions):
        results.extend(["Medium"] * (len(questions) - len(results)))
    return results[: len(questions)]
