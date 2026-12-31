"""Results dashboard."""

from pathlib import Path

import pandas as pd
import streamlit as st

from coach.services.analytics import (
    build_headline,
    decompose_change,
    shared_topics_for_halves,
    totals_by_topic,
)
from coach.viz.charts import (
    change_split_chart,
    session_score_chart,
    topic_difficulty_heatmap,
    topic_score_chart,
)
from scripts.seed_demo import main as seed_demo

DEMO_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "demo" / "learner.csv"
)


def _own_interview_frame() -> pd.DataFrame:
    rows = []
    for session_number, interview in enumerate(
        st.session_state.get("finished_interviews", []),
        start=1,
    ):
        for result in interview["results"]:
            question = result["question"]
            grade = result["grade"]
            rows.append(
                {
                    "session_number": session_number,
                    "date": "",
                    "period": "",
                    "topic": question.track.value,
                    "difficulty": question.difficulty,
                    "points": grade.points,
                    "max_points": grade.max_points,
                }
            )
    return pd.DataFrame(
        rows,
        columns=[
            "session_number",
            "date",
            "period",
            "topic",
            "difficulty",
            "points",
            "max_points",
        ],
    )


def _demo_frame() -> pd.DataFrame:
    if not DEMO_PATH.exists():
        seed_demo()
    return pd.read_csv(DEMO_PATH)


st.title("Results", anchor=False)

source = st.segmented_control(
    "Source",
    ["My interviews", "Demo learner"],
    default=(
        "Demo learner"
        if not st.session_state.get("finished_interviews")
        else "My interviews"
    ),
)

if source == "My interviews":
    frame = _own_interview_frame()
    if frame.empty:
        st.info("No interview answers are available yet.")
        st.stop()
    is_demo = False
else:
    frame = _demo_frame()
    is_demo = True

if is_demo:
    st.caption("Demo data: an invented learner")

st.title(build_headline(frame), anchor=False)

totals = totals_by_topic(frame)
overall_points = int(frame["points"].sum())
overall_max = int(frame["max_points"].sum())
overall_score = overall_points / overall_max if overall_max else None
answer_count = len(frame)

weak_topics = [
    (topic, points / max_points)
    for topic, (points, max_points) in totals.items()
    if max_points
]
weakest_topic = (
    min(weak_topics, key=lambda item: item[1])[0]
    if weak_topics
    else "No topic"
)

metric1, metric2, metric3 = st.columns(3)
metric1.metric(
    "Overall score",
    f"{overall_score:.0%}" if overall_score is not None else "No score",
)
metric2.metric("Answers marked", answer_count)
metric3.metric("Weakest topic", weakest_topic)

st.header("Did you really improve?", anchor=False)
split_chart = None
if is_demo:
    before = (
        frame[frame["period"] == "before"]
        .pipe(totals_by_topic)
    )
    after = (
        frame[frame["period"] == "after"]
        .pipe(totals_by_topic)
    )
    split = decompose_change(before, after)
    split_chart = split
    st.write(
        f"Overall moved from {split['before_score']:.1%} to "
        f"{split['after_score']:.1%}, a change of "
        f"{split['change']:+.1%}. Performance "
        f"{split['performance']:+.1%}; topic mix "
        f"{split['topic_mix']:+.1%}. "
        "Every topic fell."
    )
else:
    before, after, left_out = shared_topics_for_halves(frame)
    if before and after:
        split = decompose_change(before, after)
        split_chart = split
        st.write(
            f"Overall moved from {split['before_score']:.1%} to "
            f"{split['after_score']:.1%}. Performance "
            f"{split['performance']:+.1%}; topic mix "
            f"{split['topic_mix']:+.1%}."
        )
        if left_out:
            st.caption("Topics left out: " + ", ".join(left_out))
    else:
        st.write(
            "At least 5 answers in each half are needed for topics "
            "with a shared comparison."
        )
        if left_out:
            st.caption("Topics left out: " + ", ".join(left_out))

topics = sorted(frame["topic"].unique())
selected_topic = st.selectbox("Filter by topic", ["All topics", *topics])
if selected_topic != "All topics":
    filtered = frame[frame["topic"] == selected_topic]
else:
    filtered = frame

st.header("Topic score", anchor=False)
ui_finding = (
    f"{weakest_topic} is the weakest topic"
    if weakest_topic != "No topic"
    else "No topic scores are available"
)
st.plotly_chart(
    topic_score_chart(filtered, ui_finding),
    use_container_width=True,
    config={"displayModeBar": False},
)

session_finding = "Session scores vary; the 3-session mean shows the trend"
st.header(session_finding, anchor=False)
st.plotly_chart(
    session_score_chart(filtered, session_finding),
    use_container_width=True,
    config={"displayModeBar": False},
)

if split_chart is not None:
    st.header("The change split", anchor=False)
    st.plotly_chart(
        change_split_chart(
            split_chart["performance"],
            split_chart["topic_mix"],
            "Topic mix explains most of the increase",
        ),
        use_container_width=True,
        config={"displayModeBar": False},
    )

heat_finding = "Topic performance by difficulty"
st.header(heat_finding, anchor=False)
st.plotly_chart(
    topic_difficulty_heatmap(filtered, heat_finding),
    use_container_width=True,
    config={"displayModeBar": False},
)

if selected_topic != "All topics":
    st.header(selected_topic, anchor=False)
    topic_answers = [
        interview
        for interview in st.session_state.get("finished_interviews", [])
        if any(
            result["question"].track.value == selected_topic
            for result in interview["results"]
        )
    ]
    for interview in topic_answers:
        for result in interview["results"]:
            if result["question"].track.value == selected_topic:
                st.write(result["question"].text)
