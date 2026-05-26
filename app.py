import streamlit as st

from analyzer import analyze_text_capacity
from database import (
    delete_questions,
    get_analytics,
    get_questions,
    get_subjects,
    get_topics,
    init_db,
    save_questions,
)

st.set_page_config(page_title="EduQ AI", page_icon="EQ", layout="wide")


@st.cache_data(show_spinner=False)
def cached_extract_text(file_bytes: bytes, file_name: str) -> str:
    from extractor import extract_text

    return extract_text(file_bytes, file_name)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
            :root {
                --eduq-bg: #f7f8fb;
                --eduq-sidebar: #ffffff;
                --eduq-sidebar-soft: #fff0f1;
                --eduq-card: #ffffff;
                --eduq-text: #17191f;
                --eduq-muted: #667085;
                --eduq-line: #dde2ea;
                --eduq-red: #ff4d55;
                --eduq-green: #14a673;
                --eduq-blue: #3867ff;
                --eduq-amber: #f7a928;
            }

            header[data-testid="stHeader"],
            [data-testid="stToolbar"],
            #MainMenu,
            footer {
                visibility: hidden;
                height: 0;
            }

            .stApp {
                background:
                    radial-gradient(circle at top right, rgba(255, 77, 85, .10), transparent 32rem),
                    linear-gradient(180deg, #fbfcff 0%, var(--eduq-bg) 100%);
                color: var(--eduq-text);
                font-family: Inter, "Segoe UI", sans-serif;
                color-scheme: light;
            }

            [data-testid="stSidebar"] {
                background: var(--eduq-sidebar);
                border-radius: 0 26px 26px 0;
                border-right: 1px solid #edf0f5;
                box-shadow: 20px 0 60px rgba(48,52,64,.08);
            }

            [data-testid="stSidebar"] > div:first-child {
                padding: 2rem 1.45rem;
            }

            [data-testid="stSidebar"] h2,
            [data-testid="stSidebar"] p,
            [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] span {
                color: var(--eduq-text) !important;
            }

            [data-testid="stSidebar"] p {
                color: var(--eduq-muted) !important;
            }

            [data-testid="stSidebar"] [role="radiogroup"] label {
                background: transparent;
                border-radius: 14px;
                padding: .38rem .62rem;
                margin: .16rem 0;
                border: 1px solid transparent;
            }

            [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
                background: var(--eduq-sidebar-soft);
                border-color: #ffd4d7;
            }

            .block-container {
                padding: 2.25rem 3.25rem 2.5rem;
                max-width: 1280px;
            }

            h1, h2, h3, p, label {
                letter-spacing: 0;
                color: var(--eduq-text);
            }

            h1 {
                font-size: 2.55rem;
                line-height: 1.1;
                margin: 0 0 1.35rem;
                font-weight: 850;
            }

            h2, h3 {
                font-weight: 800;
            }

            div[data-testid="stMetric"] {
                background: var(--eduq-card);
                border: 1px solid var(--eduq-line);
                border-radius: 16px;
                padding: 1.05rem 1.15rem;
                box-shadow: 0 10px 24px rgba(33,37,48,0.055);
            }

            div[data-testid="stMetric"] label {
                color: var(--eduq-muted) !important;
            }

            div[data-testid="stMetricValue"] {
                color: var(--eduq-text);
                font-size: 2.15rem;
                font-weight: 850;
            }

            .eduq-card {
                background: var(--eduq-card);
                border: 1px solid var(--eduq-line);
                border-radius: 16px;
                padding: 1.2rem 1.25rem;
                min-height: 116px;
                box-shadow: 0 8px 22px rgba(33,37,48,0.05);
            }

            .eduq-card h3 {
                margin: 0 0 .65rem 0;
                font-size: 1.05rem;
            }

            .eduq-muted {
                color: var(--eduq-muted);
                font-size: .92rem;
            }

            .eduq-pill {
                display: inline-flex;
                align-items: center;
                gap: .4rem;
                border-radius: 999px;
                padding: .4rem .72rem;
                background: #eaf8f2;
                color: #08724f;
                font-weight: 700;
                font-size: .86rem;
                border: 1px solid #bfe9da;
            }

            .eduq-warning {
                background: #fff5ef;
                color: #9b5527;
                border-color: #ffd8c1;
            }

            .stButton > button,
            .stDownloadButton > button {
                border-radius: 14px;
                border: 1px solid var(--eduq-line);
                background: var(--eduq-card);
                min-height: 2.8rem;
                font-weight: 700;
                color: var(--eduq-text);
                box-shadow: 0 8px 18px rgba(33,37,48,0.05);
            }

            .stButton > button[kind="primary"],
            .stButton > button[data-testid="baseButton-primary"] {
                background: var(--eduq-red);
                color: white;
                border: 1px solid var(--eduq-red);
                box-shadow: 0 12px 28px rgba(255,77,85,.28);
            }

            .stButton > button:hover,
            .stDownloadButton > button:hover {
                border-color: #cfd4dc;
                transform: translateY(-1px);
                transition: all .16s ease;
            }

            [data-testid="stFileUploader"] section {
                border-radius: 16px;
                background: #ffffff;
                border: 1px dashed #c4cad4;
            }

            [data-testid="stFileUploader"] button {
                background: var(--eduq-red);
                color: white;
                border-radius: 12px;
                border-color: var(--eduq-red);
            }

            [data-testid="stFileUploader"] small,
            [data-testid="stFileUploader"] span,
            [data-testid="stFileUploader"] p {
                color: var(--eduq-muted) !important;
            }

            div[data-baseweb="input"],
            div[data-baseweb="select"] > div,
            textarea {
                border-radius: 14px !important;
                background: #ffffff !important;
                border-color: #d7dbe3 !important;
                color: var(--eduq-text) !important;
            }

            textarea,
            input {
                color: var(--eduq-text) !important;
                background: #ffffff !important;
                -webkit-text-fill-color: var(--eduq-text) !important;
            }

            div[data-baseweb="select"] span {
                color: var(--eduq-text) !important;
            }

            div[data-baseweb="input"] > div,
            div[data-baseweb="textarea"] > div,
            div[data-baseweb="select"] > div {
                background: #ffffff !important;
                border-color: #d7dbe3 !important;
                box-shadow: none !important;
            }

            div[data-baseweb="input"]:focus-within > div,
            div[data-baseweb="textarea"]:focus-within > div,
            div[data-baseweb="select"]:focus-within > div {
                border-color: var(--eduq-red) !important;
                box-shadow: 0 0 0 3px rgba(255,77,85,.12) !important;
            }

            input::placeholder,
            textarea::placeholder {
                color: #98a2b3 !important;
                -webkit-text-fill-color: #98a2b3 !important;
                opacity: 1 !important;
            }

            [data-testid="stDataFrame"] {
                border-radius: 16px;
                overflow: hidden;
                border: 1px solid var(--eduq-line);
            }

            [data-testid="stExpander"] {
                border: 1px solid var(--eduq-line);
                border-radius: 16px;
                background: var(--eduq-card);
            }

            .stTabs [data-baseweb="tab-list"],
            [data-testid="stSegmentedControl"] {
                background: transparent;
            }

            [data-testid="stSegmentedControl"] label {
                color: var(--eduq-text) !important;
                border-radius: 12px !important;
                border-color: #d7dbe3 !important;
                background: #ffffff !important;
            }

            [data-testid="stSegmentedControl"] label:has(input:checked) {
                color: #ffffff !important;
                background: var(--eduq-red) !important;
                border-color: var(--eduq-red) !important;
            }

            [data-testid="stAlert"] {
                border-radius: 16px;
            }

            .eduq-chart-card {
                background: #ffffff;
                border: 1px solid var(--eduq-line);
                border-radius: 18px;
                padding: 1rem 1rem .7rem;
                box-shadow: 0 12px 26px rgba(18,20,23,.055);
            }

            .eduq-chart-card h3 {
                margin: 0 0 .75rem;
                font-size: 1rem;
                font-weight: 800;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    init_db()
    inject_styles()

    st.sidebar.markdown("## EduQ AI")
    st.sidebar.caption("Local question bank generator")

    pages = {
        "Overview": "Overview",
        "Generate": "Generate Questions",
        "Bank": "Question Bank",
        "Analytics": "Analytics",
    }
    page = st.sidebar.radio("Navigate", list(pages.keys()), label_visibility="collapsed")

    st.sidebar.divider()
    offline_mode = st.sidebar.toggle(
        "Offline mode",
        value=True,
        help="Uses the locally cached Hugging Face model only.",
    )

    if page == "Overview":
        overview_page()
    elif page == "Generate":
        generate_page(offline_mode=offline_mode)
    elif page == "Bank":
        bank_page()
    else:
        analytics_page()


def overview_page() -> None:
    import pandas as pd

    analytics = get_analytics()
    questions = get_questions()
    subjects = len(get_subjects())
    topics = len({q["topic"] for q in questions if q.get("topic")})

    st.title("EduQ AI overview")
    st.subheader("Overview")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Question bank", analytics["total_questions"], "stored locally")
    with col2:
        st.metric("Subjects", subjects, "available")
    with col3:
        st.metric("Topics", topics, "indexed")

    st.write("")
    st.subheader("Recent activity")
    if questions:
        recent = pd.DataFrame(questions[:6])
        st.dataframe(
            recent[["question", "subject", "topic", "difficulty", "created_date"]],
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("No questions yet.")


def generate_page(offline_mode: bool) -> None:
    st.title("Generate questions")

    mode = st.segmented_control(
        "Mode",
        ["Study Material", "Question Bank"],
        default="Study Material",
    )
    analyze_difficulty = st.toggle(
        "Analyze difficulty",
        value=False,
        help="Turn this on when you need AI difficulty labels. It adds another model pass.",
    )

    col1, col2 = st.columns([1.08, 0.92], gap="large")

    with col1:
        uploaded_file = st.file_uploader(
            "Upload PDF, DOCX, or TXT",
            type=["pdf", "docx", "txt"],
            help="Use notes in Study Material mode or previous papers in Question Bank mode.",
        )
        pasted_text = st.text_area(
            "Paste text",
            height=220,
            placeholder="Paste notes or previous question bank content here...",
        )

    with col2:
        subjects = get_subjects()
        subject = st.selectbox("Subject", subjects + ["Other"], index=0)
        if subject == "Other":
            subject = st.text_input("Enter subject")

        topics = get_topics(subject if subject and subject != "Other" else None)
        topic = st.selectbox("Topic", [""] + topics + ["Other"])
        if topic == "Other":
            topic = st.text_input("Enter topic")

        subtopic = st.text_input("Subtopic (optional)")
        question_type = st.selectbox("Question type", ["descriptive", "short"], index=0)

    text, source_file = get_input_text(uploaded_file, pasted_text)
    capacity = analyze_text_capacity(text, "question_bank" if mode == "Question Bank" else "study")
    max_questions = max(1, capacity.estimated_max_questions)

    st.write("")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Words", capacity.word_count)
    with c2:
        st.metric("Content units", capacity.sentence_count)
    with c3:
        st.metric("Existing questions", capacity.question_count)
    with c4:
        st.metric("Estimated max", capacity.estimated_max_questions)

    pill_class = "eduq-pill" if capacity.estimated_max_questions > 0 else "eduq-pill eduq-warning"
    st.markdown(f'<span class="{pill_class}">{capacity.summary}</span>', unsafe_allow_html=True)

    if capacity.estimated_max_questions <= 1:
        requested_questions = 1
        st.number_input(
            "Questions to generate",
            min_value=1,
            max_value=1,
            value=1,
            disabled=True,
        )
    else:
        requested_questions = st.slider(
            "Questions to generate",
            min_value=1,
            max_value=max_questions,
            value=min(5, max_questions),
        )

    generate_clicked = st.button(
        "Generate Questions",
        type="primary",
        width="stretch",
        disabled=not text or capacity.estimated_max_questions == 0,
    )

    if generate_clicked:
        run_generation(
            text=text,
            source_file=source_file,
            subject=subject,
            topic=topic,
            subtopic=subtopic,
            question_type=question_type,
            requested_questions=requested_questions,
            mode=mode,
            analyze_difficulty=analyze_difficulty,
            offline_mode=offline_mode,
        )


def get_input_text(uploaded_file, pasted_text: str) -> tuple[str, str]:
    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        return cached_extract_text(file_bytes, uploaded_file.name), uploaded_file.name
    if pasted_text.strip():
        return pasted_text.strip(), "pasted_text"
    return "", ""


def run_generation(
    text: str,
    source_file: str,
    subject: str,
    topic: str,
    subtopic: str,
    question_type: str,
    requested_questions: int,
    mode: str,
    analyze_difficulty: bool,
    offline_mode: bool,
) -> None:
    from generator import generate_questions

    if mode == "Question Bank":
        text = (
            "You are given an existing question bank. Analyze the topics, style, and difficulty, "
            "then generate fresh non-duplicate questions.\n\n"
            f"QUESTION BANK:\n{text}\n"
        )

    try:
        with st.spinner("Generating questions locally..."):
            questions = generate_questions(
                text,
                requested_questions,
                question_type,
                local_files_only=offline_mode,
            )
    except Exception as exc:
        st.error(str(exc))
        st.stop()

    difficulties = ["Medium"] * len(questions)
    if analyze_difficulty and questions:
        from classifier import classify_difficulty_batch

        try:
            with st.spinner("Analyzing difficulty..."):
                difficulties = classify_difficulty_batch(questions, local_files_only=offline_mode)
        except Exception as exc:
            st.error(str(exc))
            st.stop()

    questions_data = [
        {
            "question": question,
            "difficulty": difficulty,
            "question_type": question_type,
            "subject": subject,
            "topic": topic,
            "subtopic": subtopic,
            "source_file": source_file,
        }
        for question, difficulty in zip(questions, difficulties)
    ]

    save_questions(questions_data)
    st.success(f"Generated and saved {len(questions_data)} questions.")

    for item in questions_data:
        with st.expander(item["question"][:92]):
            st.write(item["question"])
            st.caption(f'{item["difficulty"]} | {item["subject"]} | {item["topic"]}')


def bank_page() -> None:
    import pandas as pd

    st.title("Question bank")

    col1, col2, col3 = st.columns(3)
    with col1:
        subject_filter = st.selectbox("Subject", [""] + get_subjects())
    with col2:
        topic_contains = st.text_input("Topic contains", placeholder="Normalization")
    with col3:
        difficulty_filter = st.selectbox("Difficulty", ["", "Easy", "Medium", "Hard"])

    filters = {}
    if subject_filter:
        filters["subject"] = subject_filter
    if topic_contains:
        filters["topic_contains"] = topic_contains
    if difficulty_filter:
        filters["difficulty"] = difficulty_filter

    questions = get_questions(filters)

    if questions:
        df = pd.DataFrame(questions)
        df.insert(0, "Select", False)
        df = df[
            [
                "Select",
                "id",
                "question",
                "subject",
                "topic",
                "subtopic",
                "difficulty",
                "question_type",
                "source_file",
                "created_date",
            ]
        ]

        edited = st.data_editor(
            df,
            hide_index=True,
            width="stretch",
            column_config={
                "id": st.column_config.NumberColumn("ID", disabled=True, width="small"),
                "question": st.column_config.TextColumn("Question", disabled=True, width="large"),
                "created_date": st.column_config.TextColumn("Created", disabled=True),
            },
            disabled=[
                "id",
                "question",
                "subject",
                "topic",
                "subtopic",
                "difficulty",
                "question_type",
                "source_file",
                "created_date",
            ],
        )

        selected_ids = edited.loc[edited["Select"] == True, "id"].tolist()
        selected = [q for q in questions if q["id"] in selected_ids]

        col1, col2, col3 = st.columns(3)
        with col1:
            export_pdf = st.button("Export PDF", width="stretch", disabled=not selected_ids)
        with col2:
            export_docx = st.button("Export DOCX", width="stretch", disabled=not selected_ids)
        with col3:
            delete_btn = st.button("Delete Selected", width="stretch", disabled=not selected_ids)

        if export_pdf:
            from exporter import export_to_pdf

            st.download_button(
                "Download PDF",
                export_to_pdf(selected),
                "questions.pdf",
                "application/pdf",
                width="stretch",
            )

        if export_docx:
            from exporter import export_to_docx

            st.download_button(
                "Download DOCX",
                export_to_docx(selected),
                "questions.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                width="stretch",
            )

        if delete_btn:
            delete_questions(selected_ids)
            st.rerun()
    else:
        st.info("No questions found.")


def analytics_page() -> None:
    from analytics import create_analytics_charts

    st.title("Analytics")

    analytics = get_analytics()
    if analytics["total_questions"] > 0:
        create_analytics_charts(analytics)
    else:
        st.info("No data available.")


if __name__ == "__main__":
    main()
