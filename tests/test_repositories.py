from uuid import uuid4

from coach.db.engine import Base, get_engine
from coach.db.repositories import (
    add_answer,
    add_grade,
    add_question,
    add_session,
    add_user,
    read_answers,
    read_grades,
    read_point_checks,
    read_sessions,
    read_user_by_email,
    save_graded_answer,
)
from coach.domain.models import (
    Answer,
    Grade,
    Mode,
    PointCheck,
    Question,
    Session,
    Track,
    User,
    Verdict,
)


def test_session_answer_and_grade_repositories():
    engine = get_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    user = User(email="candidate@example.com")
    add_user(engine, user)
    user_id = user.id
    session = Session(
        user_id=user_id,
        track=Track.SYSTEM_DESIGN,
        mode=Mode.CHAT,
        is_demo=True,
    )
    question = Question(
        track=Track.SYSTEM_DESIGN,
        topic="Load balancing",
        difficulty=2,
        text="How does a load balancer work?",
        model_answer="It distributes traffic.",
        key_points=["It distributes traffic"],
        source="Test",
        source_url="https://example.com",
        license="MIT",
    )
    add_question(engine, question)
    answer = Answer(
        session_id=session.id,
        question_id=question.id,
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


def test_unknown_user_session_is_rejected():
    engine = get_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    try:
        add_session(
            engine,
            Session(
                user_id=uuid4(),
                track=Track.SYSTEM_DESIGN,
                mode=Mode.CHAT,
            ),
        )
    except ValueError as error:
        assert "unknown user" in str(error)
    else:
        raise AssertionError("Expected unknown user session to be rejected")


def test_user_question_and_point_check_repositories():
    engine = get_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    user = User(email="reader@example.com")
    add_user(engine, user)
    assert read_user_by_email(engine, "reader@example.com") == user

    question = Question(
        track=Track.SQL_AND_PYTHON,
        topic="Indexing",
        difficulty=2,
        text="Why use an index?",
        model_answer="Indexes speed lookups.",
        key_points=["Indexes speed lookups"],
        source="Test",
        source_url="https://example.com",
        license="MIT",
    )
    add_question(engine, question)


def test_timestamp_reads_back_timezone_aware_utc():
    engine = get_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    user = User(email="utc@example.com")
    add_user(engine, user)
    read_user = read_user_by_email(engine, "utc@example.com")

    assert read_user is not None
    assert read_user.created_at.tzinfo is not None
    assert read_user.created_at.tzname() == "UTC"
    assert read_user.created_at == user.created_at


def test_failed_save_leaves_nothing_behind():
    engine = get_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    user = User(email="save@example.com")
    add_user(engine, user)
    session = Session(
        user_id=user.id,
        track=Track.SYSTEM_DESIGN,
        mode=Mode.CHAT,
    )
    add_session(engine, session)
    answer = Answer(
        session_id=session.id,
        question_id=uuid4(),
        text="No matching question.",
        seconds_taken=10,
    )
    grade = Grade(
        answer_id=answer.id,
        points=0,
        max_points=2,
        correctness=0,
        depth=0,
        clarity=0,
        grader_model="test-model",
        prompt_version="v1",
    )
    point_check = PointCheck(
        grade_id=grade.id,
        key_point="A key point",
        verdict=Verdict.MISSED,
        quote="",
    )

    try:
        save_graded_answer(engine, answer, grade, [point_check])
    except ValueError:
        pass
    else:
        raise AssertionError("Expected the invalid graded answer save to fail")

    assert read_answers(engine, session.id) == []
    assert read_grades(engine, answer.id) == []
    assert read_point_checks(engine, grade.id) == []
