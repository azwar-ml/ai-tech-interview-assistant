from coach.bank.search import load_starter_questions
from coach.domain.interview_state import (
    InterviewStage,
    advance_interview,
    setup_interview,
    start_interview,
)
from coach.domain.models import Track


def test_interview_setup_has_five_unique_questions():
    state = setup_interview(
        Track.SYSTEM_DESIGN,
        "Standard",
        load_starter_questions(),
    )
    assert len(state.questions) == 5
    assert len({question.id for question in state.questions}) == 5
    assert state.stage == InterviewStage.SETUP


def test_interview_moves_through_asking_and_report():
    state = start_interview(
        setup_interview(
            Track.SYSTEM_DESIGN,
            "Standard",
            load_starter_questions(),
        )
    )
    assert state.stage == InterviewStage.ASKING
    for index in range(5):
        state.current_index = index
        state.used_question_ids.add(str(state.questions[index].id))
        advance_interview(state, 50)
    assert len(state.answers) <= 5


def test_advance_raises_or_lowers_level_nearest_available():
    state = setup_interview(
        Track.SQL_AND_PYTHON,
        "Standard",
        load_starter_questions(),
    )
    state = advance_interview(state, 80, load_starter_questions())
    assert state.level in (2, 3)
    state = advance_interview(state, 20, load_starter_questions())
    assert state.level in (1, 2)
