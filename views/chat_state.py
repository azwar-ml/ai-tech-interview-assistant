"""Browser-session-only chat state."""

import uuid
from datetime import datetime

import streamlit as st


def init_db() -> None:
    if "db_sessions" not in st.session_state:
        st.session_state.db_sessions = {}
    if "db_messages" not in st.session_state:
        st.session_state.db_messages = {}


def create_session(title: str = "New Chat Session") -> str:
    session_id = str(uuid.uuid4())
    st.session_state.db_sessions[session_id] = {
        "title": title,
        "updated_at": datetime.now(),
    }
    st.session_state.db_messages[session_id] = []
    return session_id


def get_all_sessions() -> list[tuple[str, str]]:
    sessions = sorted(
        st.session_state.db_sessions.items(),
        key=lambda item: item[1]["updated_at"],
        reverse=True,
    )
    return [(session_id, data["title"]) for session_id, data in sessions]


def rename_session(session_id: str, new_title: str) -> None:
    if session_id in st.session_state.db_sessions:
        st.session_state.db_sessions[session_id]["title"] = new_title


def delete_session(session_id: str) -> None:
    st.session_state.db_sessions.pop(session_id, None)
    st.session_state.db_messages.pop(session_id, None)


def save_message(session_id: str, role: str, content: str) -> None:
    if session_id not in st.session_state.db_messages:
        st.session_state.db_messages[session_id] = []
    st.session_state.db_messages[session_id].append(
        {"role": role, "content": content}
    )
    if session_id in st.session_state.db_sessions:
        st.session_state.db_sessions[session_id]["updated_at"] = datetime.now()


def get_messages(session_id: str) -> list[dict[str, str]]:
    return [
        dict(message)
        for message in st.session_state.db_messages.get(session_id, [])
    ]
