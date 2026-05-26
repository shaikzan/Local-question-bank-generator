from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from docx import Document as DocxDocument
import io

def export_to_pdf(questions: list) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30
    )
    
    question_style = ParagraphStyle(
        'Question',
        parent=styles['Normal'],
        fontSize=12,
        spaceBefore=10,
        spaceAfter=10,
        leftIndent=20
    )
    
    elements = []
    elements.append(Paragraph("EduQ AI - Generated Questions", title_style))
    elements.append(Spacer(1, 12))
    
    for i, q in enumerate(questions, 1):
        q_text = f"{i}. {q['question']}"
        if q.get('difficulty'):
            q_text += f" [Difficulty: {q['difficulty']}]"
        elements.append(Paragraph(q_text, question_style))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

def export_to_docx(questions: list) -> bytes:
    doc = DocxDocument()
    doc.add_heading('EduQ AI - Generated Questions', 0)
    
    for i, q in enumerate(questions, 1):
        p = doc.add_paragraph()
        p.add_run(f"{i}. {q['question']}").bold = True
        if q.get('difficulty'):
            p.add_run(f" [Difficulty: {q['difficulty']}]")
    
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()