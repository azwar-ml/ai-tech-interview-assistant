"""Settings view."""

import streamlit as st

from coach.llm.router import ProviderRouter

st.title("Settings")
st.write("Check which configured AI models are available.")

if st.button("Check connection", use_container_width=True):
    for model_name, result in ProviderRouter().health().items():
        st.write(f"{model_name}: {result}")
