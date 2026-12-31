"""Settings view."""

import streamlit as st
from pydantic import BaseModel

from coach.llm.router import ProviderRouter


class HealthReply(BaseModel):
    ok: bool


st.title("Settings")
st.write("Check which configured AI models are available.")

if st.button("Check connection", use_container_width=True):
    router = ProviderRouter()
    health = router.health()
    for provider in router.providers:
        model_name = provider.model_name
        st.write(f"{model_name}: {health.get(model_name, 'Unavailable')}")
        try:
            provider.structured(
                [{"role": "user", "content": 'Return {"ok": true}'}],
                HealthReply,
            )
            st.caption("Marking works")
        except Exception as error:
            st.caption(f"Marking unavailable: {error}")
