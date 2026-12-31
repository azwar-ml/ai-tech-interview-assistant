"""Home view."""

import streamlit as st

st.title("Tech Coach")
st.write(
    "Move through one loop: prepare a topic, take an interview, "
    "review your results, then return to preparation."
)
st.link_button(
    "Start an interview",
    "/interview",
    icon=":material/forum:",
)
