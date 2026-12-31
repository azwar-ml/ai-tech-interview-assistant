"""Preparation page."""

import streamlit as st

from coach.bank.search import lesson_for_question, load_starter_questions
from coach.domain.models import Track
from coach.viz.concepts.cache_latency import cache_latency_figure
from coach.viz.concepts.decision_threshold import decision_threshold_figure
from coach.viz.concepts.growth_of_work import growth_of_work_figure
from coach.viz.concepts.learning_rate import learning_rate_figure
from coach.viz.concepts.overfitting import overfitting_figure
from coach.viz.concepts.rag_retrieval import rag_retrieval_figure

REFERENCES = {
    Track.MACHINE_LEARNING_AND_DATA_SCIENCE: (
        "https://scikit-learn.org/stable/modules/cross_validation.html"
    ),
    Track.GENERATIVE_AI_AND_RAG: (
        "https://learn.microsoft.com/en-us/azure/search/"
        "retrieval-augmented-generation-overview"
    ),
    Track.SYSTEM_DESIGN: (
        "https://github.com/donnemartin/system-design-primer"
    ),
    Track.SQL_AND_PYTHON: (
        "https://docs.python.org/3/tutorial/datastructures.html"
    ),
}


st.title("Prepare", anchor=False)

questions = load_starter_questions()
track_values = [track.value for track in Track]
chosen = st.session_state.get("chosen_track")
default_track = (
    chosen.value
    if isinstance(chosen, Track)
    else str(chosen)
    if chosen
    else track_values[0]
)
if default_track not in track_values:
    default_track = track_values[0]

track_value = st.selectbox(
    "Track",
    track_values,
    index=track_values.index(default_track),
)
track = Track(track_value)
topics = sorted(
    {question.topic for question in questions if question.track == track}
)
topic = st.selectbox("Topic", topics)
question = next(
    item
    for item in questions
    if item.track == track and item.topic == topic
)

st.header(topic, anchor=False)
st.write(lesson_for_question(question))
st.markdown(f"Reference: [{track.value} reference]({REFERENCES[track]})")

figure_topic = {
    "Overfitting": "degree",
    "Evaluation": "threshold",
    "Experiments": "learning-rate",
    "RAG basics": "rag",
    "Caching": "cache",
    "Joins": "growth",
}

figure_key = figure_topic.get(topic)
if figure_key == "degree":
    degree = st.slider("Polynomial degree", 1, 12, 4)
    fig, takeaway = overfitting_figure(degree)
elif figure_key == "threshold":
    threshold = st.slider("Decision threshold", 0.05, 0.95, 0.50, 0.05)
    fig, takeaway = decision_threshold_figure(threshold)
elif figure_key == "learning-rate":
    rate = st.slider("Learning rate", 0.01, 1.10, 0.30, 0.01)
    fig, takeaway = learning_rate_figure(rate)
elif figure_key == "rag":
    chunks = st.slider("Chunks to retrieve", 1, 20, 5)
    fig, takeaway = rag_retrieval_figure(chunks)
elif figure_key == "cache":
    hit_rate = st.slider("Cache hit rate", 0.0, 0.99, 0.80, 0.01)
    fig, takeaway = cache_latency_figure(hit_rate)
elif figure_key == "growth":
    size = st.slider("Input size n", 10, 1_000_000, 1_000)
    fig, takeaway = growth_of_work_figure(size)

if figure_key:
    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
    )
    st.caption("Simulated")
    st.write(takeaway)

st.header("Practice question", anchor=False)
st.write(question.text)

if st.button("Show model answer"):
    st.write(question.model_answer)

if st.button("Practise this in an interview", type="primary"):
    st.session_state.chosen_track = track
    st.switch_page("views/interview.py")
