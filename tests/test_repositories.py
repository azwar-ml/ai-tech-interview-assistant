from uuid import uuid4

from coach.db.engine import Base, get_engine
from coach.db.repositories import (
    add_answer,
    add_grade,
    add_session,
    read_answers,
    read_grades,
    read_sessions,
)
from coach.domain.models import (
    Answer,
    Grade,
    Mode,
    Session,
    Track,
)


def test_session_answer_and_grade_repositories():
    engine = get_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    user_id = uuid4()
    session = Session(
        user_id=user_id,
        track=Track.SYSTEM_DESIGN,
        mode=Mode.CHAT,
        is_demo=True,
    )
    answer = Answer(
        session_id=session.id,
        question_id=uuid4(),
        text="A load balancer distributes traffic.",
        seconds_taken=42,
    )
    grade = Grade(
        answer_id=answer.id,
        points=2,
        max_points=4,
        correctness=3,
        depth=2,
        clarity=3,
        grader_model="test-model",
        prompt_version="v1",
    )

    add_session(engine, session)
    add_answer(engine, answer)
    add_grade(engine, grade)

    assert read_sessions(engine, user_id) == [session]
    assert read_answers(engine, session.id) == [answer]
    assert read_grades(engine, answer.id) == [grade]
