"""Interview view."""

import streamlit as st

from coach.llm.base import (
    InvalidReplyError,
    MissingKeyError,
    ProviderUnavailableError,
    StreamInterruptedError,
)
from coach.llm.prompts.personas import BASE_GUARDRAIL, INTERVIEW_PERSONAS
from coach.llm.router import ProviderRouter
from views import chat_state as db

db.init_db()
router = ProviderRouter()

if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None

st.title("Interview")
st.caption(
    "Practice interview questions, answers, follow-ups and technical trade-offs."
)

with st.sidebar:
    st.title("AI Coach")
    st.session_state.persona_name = st.selectbox(
        "Select interview type",
        list(INTERVIEW_PERSONAS.keys()),
    )
    st.divider()

    if st.button("New chat", use_container_width=True, type="primary"):
        st.session_state.current_session_id = db.create_session()
        st.rerun()

    st.write("Chat history")
    sessions = db.get_all_sessions()
    if not sessions and st.session_state.current_session_id is None:
        st.session_state.current_session_id = db.create_session()
        st.rerun()

    for session_id, title in sessions:
        col1, col2 = st.columns([0.85, 0.15])
        if col1.button(title, key=f"btn_{session_id}", use_container_width=True):
            st.session_state.current_session_id = session_id
            st.rerun()
        with col2.popover("Options"):
            new_name = st.text_input(
                "Rename",
                value=title,
                key=f"rename_{session_id}",
            )
            if st.button("Save", key=f"save_{session_id}"):
                db.rename_session(session_id, new_name)
                st.rerun()
            if st.button("Delete", key=f"del_{session_id}"):
                db.delete_session(session_id)
                if st.session_state.current_session_id == session_id:
                    st.session_state.current_session_id = None
                st.rerun()

if st.session_state.current_session_id:
    active_messages = db.get_messages(st.session_state.current_session_id)
    for message in active_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(
        f"Ask for a {st.session_state.persona_name} question..."
    )
    if prompt:
        db.save_message(st.session_state.current_session_id, "user", prompt)
        with st.chat_message("user"):
            st.markdown(prompt)
        active_messages.append({"role": "user", "content": prompt})

        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            full_response = ""
            try:
                persona_prompt = INTERVIEW_PERSONAS[
                    st.session_state.persona_name
                ]
                system_prompt = persona_prompt + "\n\n" + BASE_GUARDRAIL
                stream = router.stream(
                    [
                        {"role": "system", "content": system_prompt},
                        *active_messages,
                    ]
                )
                for content in stream:
                    full_response += content
                    response_placeholder.markdown(full_response + "▌")
                response_placeholder.markdown(full_response)
                db.save_message(
                    st.session_state.current_session_id,
                    "assistant",
                    full_response,
                )
            except MissingKeyError:
                response_placeholder.error(
                    "An AI provider API key is missing."
                )
            except StreamInterruptedError:
                response_placeholder.error(
                    "The AI response was interrupted. Please try again."
                )
            except InvalidReplyError:
                response_placeholder.error("The AI returned an invalid reply.")
            except ProviderUnavailableError:
                response_placeholder.error(
                    "No AI provider is currently available."
                )
            except Exception:
                response_placeholder.error(
                    "The AI request could not be completed."
                )
