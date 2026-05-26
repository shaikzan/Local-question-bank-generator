import PyPDF2
from docx import Document
import tempfile
import os

def extract_text(file_bytes: bytes, file_name: str) -> str:
    ext = file_name.lower().split('.')[-1]
    
    if ext == 'pdf':
        return _extract_from_pdf(file_bytes)
    elif ext in ['docx', 'doc']:
        return _extract_from_docx(file_bytes)
    elif ext == 'txt':
        return _extract_from_txt(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

def _extract_from_pdf(file_bytes: bytes) -> str:
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name
    
    try:
        text = ""
        with open(tmp_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() or ""
        return _clean_text(text)
    finally:
        os.unlink(tmp_path)

def _extract_from_docx(file_bytes: bytes) -> str:
    with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name
    
    try:
        doc = Document(tmp_path)
        text = ""
        for para in doc.paragraphs:
            text += para.text + "\n"
        return _clean_text(text)
    finally:
        os.unlink(tmp_path)

def _extract_from_txt(file_bytes: bytes) -> str:
    try:
        text = file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        text = file_bytes.decode("latin-1", errors="ignore")
    return _clean_text(text)

def _clean_text(text: str) -> str:
    lines = text.split('\n')
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped:
            cleaned_lines.append(stripped)
    return ' '.join(cleaned_lines)
