"""Interview room and browser-only chat."""

import streamlit as st

from coach.bank.search import load_starter_questions
from coach.domain.interview_state import (
    InterviewStage,
    advance_interview,
    setup_interview,
)
from coach.domain.models import Track
from coach.domain.scoring import mark_segments
from coach.llm.base import (
    InvalidReplyError,
    MissingKeyError,
    ProviderUnavailableError,
    StreamInterruptedError,
)
from coach.llm.prompts.personas import BASE_GUARDRAIL, INTERVIEW_PERSONAS
from coach.llm.router import ProviderRouter
from coach.services.grading import grade_answer
from views import chat_state as db
from views import ui

LEVELS = ["Warm-up", "Standard", "Hard"]
TRACK_OPTIONS = [track.value for track in Track]


def _track_from_value(value) -> Track:
    if isinstance(value, Track):
        return value
    return Track(str(value))


def _marking_error(error: Exception) -> str:
    if isinstance(error, MissingKeyError):
        return "An API key is missing. Add the key in Settings, then try again."
    if isinstance(error, StreamInterruptedError):
        return "The marking response was interrupted. Try again."
    if isinstance(error, InvalidReplyError):
        return "The marker returned an invalid reply. Try again."
    if isinstance(error, ProviderUnavailableError):
        return f"{error}. Try again."
    return "Marking could not be completed. Try again."


def _store_finished(state: object, results: list[dict]) -> None:
    finished = st.session_state.setdefault("finished_interviews", [])
    finished.append(
        {
            "track": state.track.value,
            "questions": list(state.questions),
            "results": results,
        }
    )
    st.session_state.finished_interviews = finished[-10:]
    st.session_state.interview_results = results


def _mark_pending_answer(
    state,
    question,
    answer_text: str,
    router: ProviderRouter,
    results: list[dict],
) -> bool:
    st.session_state.pending_answer_text = answer_text
    try:
        with st.spinner("Marking your answer"):
            grade, checks = grade_answer(question, answer_text, router)
        state.stage = InterviewStage.MARKING
        state.answers.append(answer_text)
        state.grades.append(grade)
        state.stage = InterviewStage.ASKING
        results.append(
            {
                "question": question,
                "answer": answer_text,
                "grade": grade,
                "checks": checks,
                "segments": mark_segments(answer_text, checks),
            }
        )
        performance = grade.points / grade.max_points if grade.max_points else 0
        advance_interview(state, performance, load_starter_questions())
        st.session_state.pending_answer_text = ""
        st.session_state.pending_mark_error = ""
        return True
    except Exception as error:
        state.stage = InterviewStage.MARKING
        st.session_state.pending_mark_error = _marking_error(error)
        return False


db.init_db()

with st.container(key="room"):
    st.title("Interview", anchor=False)
    ui.lede("A short mock interview with evidence behind every mark.")

    mode = st.segmented_control(
        "Mode",
        ["Mock interview", "Open chat"],
        default=st.session_state.get("interview_mode", "Mock interview"),
    )
    st.session_state.interview_mode = mode

    if mode == "Open chat":
        if "current_session_id" not in st.session_state:
            st.session_state.current_session_id = None
        st.session_state.persona_name = st.selectbox(
            "Select interview type",
            list(INTERVIEW_PERSONAS.keys()),
        )

        if st.button("New chat", type="primary"):
            st.session_state.current_session_id = db.create_session()
            st.rerun()

        sessions = db.get_all_sessions()
        if not sessions and st.session_state.current_session_id is None:
            st.session_state.current_session_id = db.create_session()
            st.rerun()

        if st.session_state.current_session_id:
            active_messages = db.get_messages(
                st.session_state.current_session_id
            )
            for message in active_messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

            prompt = st.chat_input("Ask a question")
            if prompt:
                db.save_message(
                    st.session_state.current_session_id,
                    "user",
                    prompt,
                )
                with st.chat_message("user"):
                    st.markdown(prompt)
                active_messages.append({"role": "user", "content": prompt})
                try:
                    from coach.llm.router import ProviderRouter

                    system_prompt = (
                        INTERVIEW_PERSONAS[st.session_state.persona_name]
                        + "\n\n"
                        + BASE_GUARDRAIL
                    )
                    full_response = ""
                    with st.chat_message("assistant"):
                        placeholder = st.empty()
                        for text in ProviderRouter().stream(
                            [
                                {"role": "system", "content": system_prompt},
                                *active_messages,
                            ]
                        ):
                            full_response += text
                            placeholder.markdown(full_response + "▌")
                        placeholder.markdown(full_response)
                    db.save_message(
                        st.session_state.current_session_id,
                        "assistant",
                        full_response,
                    )
                except Exception as error:
                    st.error(_marking_error(error))
        st.stop()

    if "interview_state" not in st.session_state:
        chosen = st.session_state.get("chosen_track", Track.SQL_AND_PYTHON)
        st.session_state.interview_state = setup_interview(
            _track_from_value(chosen),
            "Standard",
            load_starter_questions(),
        )
        st.session_state.interview_results = []
        st.session_state.pending_answer_text = ""
        st.session_state.pending_mark_error = ""

    state = st.session_state.interview_state
    results = st.session_state.setdefault("interview_results", [])

    if state.stage == InterviewStage.SETUP:
        chosen = st.session_state.get("chosen_track")
        track_default = chosen.value if isinstance(chosen, Track) else (
            str(chosen) if chosen else TRACK_OPTIONS[0]
        )
        if track_default not in TRACK_OPTIONS:
            track_default = TRACK_OPTIONS[0]

        track = st.selectbox(
            "Track",
            TRACK_OPTIONS,
            index=TRACK_OPTIONS.index(track_default),
        )
        level = st.segmented_control(
            "Starting level",
            LEVELS,
            default="Standard",
        )
        st.write("5 questions, about 15 minutes. Marks appear at the end.")
        if st.button("Start interview", type="primary"):
            st.session_state.interview_state = setup_interview(
                track,
                level,
                load_starter_questions(),
            )
            st.session_state.interview_results = []
            st.session_state.pending_answer_text = ""
            st.session_state.pending_mark_error = ""
            st.rerun()

    elif state.stage in (
        InterviewStage.ASKING,
        InterviewStage.MARKING,
    ):
        question_number = min(state.current_index + 1, 5)
        st.write(f"Question {question_number} of 5")
        question = state.current_question
        if question is None:
            state.stage = InterviewStage.REPORT
            st.rerun()

        ui.question(question.text)
        pending = st.session_state.pending_answer_text
        answer = st.text_area(
            "Your answer",
            value=pending,
            max_chars=2500,
            height=180,
        )

        col_submit, col_hint, col_skip = st.columns([2, 1, 1])
        submitted = col_submit.button("Submit answer", type="primary")
        asked_hint = col_hint.button("Get a hint")
        skipped = col_skip.button("Skip")

        if asked_hint:
            st.info(question.hint or "Compare the key ideas in this question.")

        if skipped:
            try:
                grade, checks = grade_answer(question, "", ProviderRouter())
                state.answers.append("")
                state.grades.append(grade)
                results.append(
                    {
                        "question": question,
                        "answer": "",
                        "grade": grade,
                        "checks": checks,
                        "segments": [( "", None)],
                    }
                )
                advance_interview(
                    state,
                    0,
                    load_starter_questions(),
                )
                if state.stage == InterviewStage.REPORT:
                    _store_finished(state, results)
                st.rerun()
            except Exception as error:
                st.error(_marking_error(error))

        if st.session_state.pending_mark_error:
            st.error(st.session_state.pending_mark_error)
            if st.button("Try again"):
                st.session_state.pending_answer_text = answer
                if _mark_pending_answer(
                    state,
                    question,
                    st.session_state.pending_answer_text,
                    ProviderRouter(),
                    results,
                ):
                    if state.stage == InterviewStage.REPORT:
                        _store_finished(state, results)
                    st.rerun()

        if submitted:
            if len(answer.split()) < 5:
                st.error(
                    "Give a real attempt of at least five words, then submit it."
                )
            else:
                st.session_state.pending_answer_text = answer
                if _mark_pending_answer(
                    state,
                    question,
                    answer,
                    ProviderRouter(),
                    results,
                ):
                    if state.stage == InterviewStage.REPORT:
                        _store_finished(state, results)
                    st.rerun()

    elif state.stage == InterviewStage.REPORT:
        results = st.session_state.get("interview_results", [])
        covered = sum(
            1
            for item in results
            for check in item["checks"]
            if check.verdict.value != "missed"
        )
        total = sum(
            len(item["checks"])
            for item in results
        )
        st.title(
            f"You covered {covered} of {total} key points",
            anchor=False,
        )

        for item in results:
            question = item["question"]
            ui.marked_answer(
                question.text,
                item["segments"],
                [
                    check.key_point
                    for check in item["checks"]
                    if check.verdict.value == "missed"
                ],
            )
            with st.expander("Model answer"):
                st.write(question.model_answer)

        st.write(
            "Results stay in this browser tab until you close it."
        )
        if any(
            not question.reviewed
            for question in [
                item["question"]
                for item in results
            ]
        ):
            st.caption(
                "Starter questions, not yet checked by a person"
            )

        start_again, see_results = st.columns(2)
        if start_again.button("Start another interview", type="primary"):
            st.session_state.interview_state = setup_interview(
                state.track,
                "Standard",
                load_starter_questions(),
            )
            st.session_state.interview_results = []
            st.session_state.pending_answer_text = ""
            st.session_state.pending_mark_error = ""
            st.rerun()
        if see_results.button("See all results"):
            st.switch_page("views/results.py")
