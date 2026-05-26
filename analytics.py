import altair as alt
import pandas as pd
import streamlit as st


PALETTE = ["#ff4d55", "#3867ff", "#14a673", "#f7a928", "#8b5cf6", "#06b6d4"]
DIFFICULTY_COLORS = {
    "Easy": "#14a673",
    "Medium": "#f7a928",
    "Hard": "#ff4d55",
}


def create_analytics_charts(analytics: dict) -> None:
    subject_df = _to_frame(analytics.get("by_subject", {}), "Subject")
    difficulty_df = _to_frame(analytics.get("by_difficulty", {}), "Difficulty")
    topic_df = _to_frame(analytics.get("by_topic", {}), "Topic").head(10)

    render_kpis(analytics, subject_df, topic_df)

    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        _chart_card("Questions by subject")
        if subject_df.empty:
            st.info("No subject data yet.")
        else:
            st.altair_chart(subject_bar_chart(subject_df), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        _chart_card("Difficulty split")
        if difficulty_df.empty:
            st.info("No difficulty data yet.")
        else:
            st.altair_chart(difficulty_donut_chart(difficulty_df), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    st.write("")
    _chart_card("Top topics")
    if topic_df.empty:
        st.info("No topic data yet.")
    else:
        st.altair_chart(topic_lollipop_chart(topic_df), width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)


def render_kpis(analytics: dict, subject_df: pd.DataFrame, topic_df: pd.DataFrame) -> None:
    total = analytics.get("total_questions", 0)
    subject_count = len(subject_df)
    topic_count = len(topic_df)
    hardest = analytics.get("by_difficulty", {}).get("Hard", 0)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total questions", total)
    with col2:
        st.metric("Subjects", subject_count)
    with col3:
        st.metric("Tracked topics", topic_count)
    with col4:
        st.metric("Hard questions", hardest)


def subject_bar_chart(df: pd.DataFrame) -> alt.Chart:
    base = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopRight=8, cornerRadiusBottomRight=8)
        .encode(
            x=alt.X("Count:Q", title=None, axis=alt.Axis(grid=False)),
            y=alt.Y("Label:N", sort="-x", title=None, axis=alt.Axis(labelLimit=180)),
            color=alt.Color("Label:N", scale=alt.Scale(range=PALETTE), legend=None),
            tooltip=[
                alt.Tooltip("Label:N", title="Subject"),
                alt.Tooltip("Count:Q", title="Questions"),
            ],
        )
        .properties(height=max(220, min(420, 44 * len(df))))
    )

    text = (
        alt.Chart(df)
        .mark_text(align="left", dx=8, color="#121417", fontWeight="bold")
        .encode(x="Count:Q", y=alt.Y("Label:N", sort="-x"), text="Count:Q")
    )
    return (base + text).configure_view(stroke=None).configure_axis(labelColor="#667085")


def difficulty_donut_chart(df: pd.DataFrame) -> alt.Chart:
    order = ["Easy", "Medium", "Hard"]
    df = df.copy()
    df["Order"] = df["Label"].apply(lambda item: order.index(item) if item in order else 99)
    df = df.sort_values("Order")

    chart = (
        alt.Chart(df)
        .mark_arc(innerRadius=72, outerRadius=118, cornerRadius=8, padAngle=0.025)
        .encode(
            theta=alt.Theta("Count:Q"),
            color=alt.Color(
                "Label:N",
                scale=alt.Scale(domain=list(DIFFICULTY_COLORS.keys()), range=list(DIFFICULTY_COLORS.values())),
                legend=alt.Legend(title=None, orient="bottom"),
            ),
            tooltip=[
                alt.Tooltip("Label:N", title="Difficulty"),
                alt.Tooltip("Count:Q", title="Questions"),
            ],
        )
        .properties(height=320)
    )

    total = pd.DataFrame({"Label": ["Total"], "Count": [int(df["Count"].sum())]})
    center = (
        alt.Chart(total)
        .mark_text(fontSize=32, fontWeight="bold", color="#121417")
        .encode(text="Count:Q")
    )
    return (chart + center).configure_view(stroke=None)


def topic_lollipop_chart(df: pd.DataFrame) -> alt.Chart:
    df = df.sort_values("Count", ascending=True)

    rule = (
        alt.Chart(df)
        .mark_rule(strokeWidth=3, color="#d8dde6")
        .encode(
            x=alt.X("Count:Q", title=None, axis=alt.Axis(grid=False)),
            y=alt.Y("Label:N", title=None, sort=None, axis=alt.Axis(labelLimit=260)),
        )
    )
    points = (
        alt.Chart(df)
        .mark_circle(size=420, opacity=1)
        .encode(
            x="Count:Q",
            y=alt.Y("Label:N", sort=None),
            color=alt.Color("Count:Q", scale=alt.Scale(range=["#3867ff", "#ff4d55"]), legend=None),
            tooltip=[
                alt.Tooltip("Label:N", title="Topic"),
                alt.Tooltip("Count:Q", title="Questions"),
            ],
        )
    )
    labels = (
        alt.Chart(df)
        .mark_text(align="left", dx=16, color="#121417", fontWeight="bold")
        .encode(x="Count:Q", y=alt.Y("Label:N", sort=None), text="Count:Q")
    )
    return (rule + points + labels).properties(height=max(260, min(460, 42 * len(df)))).configure_view(stroke=None)


def _to_frame(values: dict, label_name: str) -> pd.DataFrame:
    rows = [
        {"Label": key if key else "Unspecified", "Count": int(value)}
        for key, value in values.items()
    ]
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["Label", "Count"])
    return df.sort_values("Count", ascending=False).reset_index(drop=True)


def _chart_card(title: str) -> None:
    st.markdown(f'<div class="eduq-chart-card"><h3>{title}</h3>', unsafe_allow_html=True)
