"""Home view."""

import streamlit as st

from coach.domain.models import Track
from views import ui

EXAMPLE_ANSWER: list[ui.Segment] = [
    ("I’d add one when ", None),
    ("a query filters on a column in a large table", "hit"),
    (", because the database can ", None),
    ("find rows without scanning everything", "hit"),
    (". The downside is ", None),
    ("it takes more space", "partial"),
    (".", None),
]

TRACKS = {
    Track.MACHINE_LEARNING_AND_DATA_SCIENCE: "Overfitting, evaluation, experiments",
    Track.GENERATIVE_AI_AND_RAG: "Retrieval, embeddings, fine-tuning, evaluation",
    Track.SYSTEM_DESIGN: "Caching, scaling, queues, consistency",
    Track.SQL_AND_PYTHON: "Joins, indexes, data structures, complexity",
}

intro, example = st.columns([5, 6], gap="large", vertical_alignment="center")

with intro:
    st.title("See what your interview answers are missing", anchor=False)
    ui.lede(
        "Answer real technical questions. Tech Coach marks each answer against "
        "the points an interviewer listens for, and shows you the words that "
        "earned them."
    )
    with st.container(horizontal=True):
        if st.button("Start an interview", type="primary"):
            st.switch_page("views/interview.py")
        if st.button("Study a topic first"):
            st.switch_page("views/prepare.py")

with example:
    ui.marked_answer(
        "When would you use an index, and what does it cost?",
        EXAMPLE_ANSWER,
        [
            "Every insert and update must also update the index",
            "Low-variety columns, such as yes or no, gain little",
        ],
        "Example. Highlighted words earned full marks; a dashed line earned half.",
    )

with st.container(key="tracks"):
    st.header("Choose a track", anchor=False)
    for number, (track, topics) in enumerate(TRACKS.items()):
        with st.container(key=f"track_{number}"):
            name, detail, action = st.columns([4, 6, 2], vertical_alignment="center")
            name.markdown(f"**{track.value}**")
            detail.markdown(topics)
            if action.button("Start", key=f"start_{number}", width="stretch"):
                st.session_state.chosen_track = track
                st.switch_page("views/interview.py")
