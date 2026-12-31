"""Shared look and text components for every page."""

from html import escape
from pathlib import Path

import streamlit as st

HERE = Path(__file__).parent

# One piece of an answer and how it was marked: "hit", "partial" or None.
Segment = tuple[str, str | None]


def apply_style() -> None:
    st.html(HERE / "style.css")
    st.logo((HERE / "logo.svg").read_text(encoding="utf-8"), size="large")


def lede(text: str) -> None:
    st.html(f'<p class="tc-lede">{escape(text)}</p>')


def question(text: str) -> None:
    st.html(f'<p class="tc-question">{escape(text)}</p>')


def marked_answer(
    question_text: str,
    segments: list[Segment],
    missed: list[str],
    note: str = "",
) -> None:
    """Show an answer with the words that earned marks, then what was missed."""
    body = "".join(
        escape(text) if kind is None else f'<mark class="{kind}">{escape(text)}</mark>'
        for text, kind in segments
    )
    missed_html = ""
    if missed:
        items = "".join(f"<li>{escape(point)}</li>" for point in missed)
        missed_html = f'<div class="tc-missed"><p>Missed</p><ul>{items}</ul></div>'
    note_html = f'<p class="tc-note">{escape(note)}</p>' if note else ""
    st.html(
        f'<div class="tc-sheet"><p class="tc-question">{escape(question_text)}</p>'
        f'<p class="tc-answer">{body}</p>{missed_html}</div>{note_html}'
    )
