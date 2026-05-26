import os
from functools import lru_cache

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

DEFAULT_MODEL_NAME = "google/flan-t5-base"
DEFAULT_CACHE_DIR = os.environ.get("EDUQ_HF_CACHE", "D:/huggingface")


def _configure_hf_cache(cache_dir: str) -> None:
    os.environ.setdefault("HF_HOME", cache_dir)
    os.environ.setdefault("TRANSFORMERS_CACHE", cache_dir)
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")


@lru_cache(maxsize=2)
def load_model_and_tokenizer(
    model_name: str = DEFAULT_MODEL_NAME,
    cache_dir: str = DEFAULT_CACHE_DIR,
    local_files_only: bool = True,
):
    """
    Loads the FLAN-T5 model + tokenizer.

    `local_files_only=True` enforces offline operation (no downloads).
    """
    _configure_hf_cache(cache_dir)

    device = "cuda" if torch.cuda.is_available() else "cpu"

    try:
        tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            cache_dir=cache_dir,
            local_files_only=local_files_only,
        )
        model = AutoModelForSeq2SeqLM.from_pretrained(
            model_name,
            cache_dir=cache_dir,
            local_files_only=local_files_only,
        ).to(device)
    except Exception as exc:
        hint = (
            f"Could not load model '{model_name}' locally from cache '{cache_dir}'. "
            "Ensure it is downloaded into the cache directory, or set "
            "`local_files_only=False` (not recommended for offline mode)."
        )
        raise RuntimeError(hint) from exc

    model.eval()
    if device == "cuda":
        try:
            model = model.half()
        except Exception:
            pass

    return model, tokenizer, device
