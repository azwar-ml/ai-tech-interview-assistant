from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as OrmSession

from coach.db.tables import (
    AnswerRecord,
    GradeRecord,
    PointCheckRecord,
    QuestionRecord,
    SessionRecord,
    UserRecord,
)
from coach.domain.models import (
    Answer,
    Grade,
    PointCheck,
    Question,
    Session,
    User,
)


def add_user(engine: Engine, user: User) -> User:
    record = UserRecord(
        id=user.id,
        email=user.email,
        created_at=user.created_at,
    )
    with OrmSession(engine) as orm:
        orm.add(record)
        orm.commit()
    return user


def read_users(engine: Engine) -> list[User]:
    with OrmSession(engine) as orm:
        records = orm.scalars(select(UserRecord)).all()
    return [
        User(id=row.id, email=row.email, created_at=row.created_at)
        for row in records
    ]


def read_user_by_email(engine: Engine, email: str) -> User | None:
    with OrmSession(engine) as orm:
        record = orm.scalar(select(UserRecord).where(UserRecord.email == email))
    if record is None:
        return None
    return User(id=record.id, email=record.email, created_at=record.created_at)


def add_question(engine: Engine, question: Question) -> Question:
    record = QuestionRecord(
        id=question.id,
        track=question.track,
        topic=question.topic,
        difficulty=question.difficulty,
        text=question.text,
        model_answer=question.model_answer,
        key_points=question.key_points,
        hint=question.hint,
        reviewed=question.reviewed,
        source=question.source,
        source_url=question.source_url,
        license=question.license,
    )
    with OrmSession(engine) as orm:
        orm.add(record)
        orm.commit()
    return question


def read_questions(engine: Engine) -> list[Question]:
    with OrmSession(engine) as orm:
        records = orm.scalars(select(QuestionRecord)).all()
    return [
        Question(
            id=row.id,
            track=row.track,
            topic=row.topic,
            difficulty=row.difficulty,
            text=row.text,
            model_answer=row.model_answer,
            key_points=row.key_points,
            hint=row.hint,
            reviewed=row.reviewed,
            source=row.source,
            source_url=row.source_url,
            license=row.license,
        )
        for row in records
    ]


def read_question(engine: Engine, question_id) -> Question | None:
    with OrmSession(engine) as orm:
        record = orm.scalar(
            select(QuestionRecord).where(QuestionRecord.id == question_id)
        )
    if record is None:
        return None
    return Question(
        id=record.id,
        track=record.track,
        topic=record.topic,
        difficulty=record.difficulty,
        text=record.text,
        model_answer=record.model_answer,
        key_points=record.key_points,
        hint=record.hint,
        reviewed=record.reviewed,
        source=record.source,
        source_url=record.source_url,
        license=record.license,
    )


def add_session(engine: Engine, session: Session) -> Session:
    record = SessionRecord(
        id=session.id,
        user_id=session.user_id,
        track=session.track,
        mode=session.mode,
        started_at=session.started_at,
        ended_at=session.ended_at,
        is_demo=session.is_demo,
    )
    with OrmSession(engine) as orm:
        if orm.get(UserRecord, session.user_id) is None:
            raise ValueError("Cannot create a session for an unknown user.")
        orm.add(record)
        orm.commit()
    return session


def read_sessions(engine: Engine, user_id=None) -> list[Session]:
    with OrmSession(engine) as orm:
        statement = select(SessionRecord)
        if user_id is not None:
            statement = statement.where(SessionRecord.user_id == user_id)
        records = orm.scalars(statement).all()
    return [
        Session(
            id=row.id,
            user_id=row.user_id,
            track=row.track,
            mode=row.mode,
            started_at=row.started_at,
            ended_at=row.ended_at,
            is_demo=row.is_demo,
        )
        for row in records
    ]


def add_answer(engine: Engine, answer: Answer) -> Answer:
    record = AnswerRecord(
        id=answer.id,
        session_id=answer.session_id,
        question_id=answer.question_id,
        text=answer.text,
        is_followup=answer.is_followup,
        seconds_taken=answer.seconds_taken,
        created_at=answer.created_at,
    )
    with OrmSession(engine) as orm:
        orm.add(record)
        orm.commit()
    return answer


def read_answers(engine: Engine, session_id=None) -> list[Answer]:
    with OrmSession(engine) as orm:
        statement = select(AnswerRecord)
        if session_id is not None:
            statement = statement.where(AnswerRecord.session_id == session_id)
        records = orm.scalars(statement).all()
    return [
        Answer(
            id=row.id,
            session_id=row.session_id,
            question_id=row.question_id,
            text=row.text,
            is_followup=row.is_followup,
            seconds_taken=row.seconds_taken,
            created_at=row.created_at,
        )
        for row in records
    ]


def add_grade(engine: Engine, grade: Grade) -> Grade:
    record = GradeRecord(
        id=grade.id,
        answer_id=grade.answer_id,
        points=grade.points,
        max_points=grade.max_points,
        correctness=grade.correctness,
        depth=grade.depth,
        clarity=grade.clarity,
        grader_model=grade.grader_model,
        prompt_version=grade.prompt_version,
    )
    with OrmSession(engine) as orm:
        orm.add(record)
        orm.commit()
    return grade


def read_grades(engine: Engine, answer_id=None) -> list[Grade]:
    with OrmSession(engine) as orm:
        statement = select(GradeRecord)
        if answer_id is not None:
            statement = statement.where(GradeRecord.answer_id == answer_id)
        records = orm.scalars(statement).all()
    return [
        Grade(
            id=row.id,
            answer_id=row.answer_id,
            points=row.points,
            max_points=row.max_points,
            correctness=row.correctness,
            depth=row.depth,
            clarity=row.clarity,
            grader_model=row.grader_model,
            prompt_version=row.prompt_version,
        )
        for row in records
    ]


def add_point_check(engine: Engine, point_check: PointCheck) -> PointCheck:
    record = PointCheckRecord(
        id=point_check.id,
        grade_id=point_check.grade_id,
        key_point=point_check.key_point,
        verdict=point_check.verdict,
        quote=point_check.quote,
    )
    with OrmSession(engine) as orm:
        orm.add(record)
        orm.commit()
    return point_check


def read_point_checks(engine: Engine, grade_id=None) -> list[PointCheck]:
    with OrmSession(engine) as orm:
        statement = select(PointCheckRecord)
        if grade_id is not None:
            statement = statement.where(PointCheckRecord.grade_id == grade_id)
        records = orm.scalars(statement).all()
    return [
        PointCheck(
            id=row.id,
            grade_id=row.grade_id,
            key_point=row.key_point,
            verdict=row.verdict,
            quote=row.quote,
        )
        for row in records
    ]


def save_graded_answer(
    engine: Engine,
    answer: Answer,
    grade: Grade,
    point_checks: list[PointCheck],
) -> tuple[Answer, Grade, list[PointCheck]]:
    if grade.answer_id != answer.id:
        raise ValueError("Grade must belong to the answer.")
    if any(check.grade_id != grade.id for check in point_checks):
        raise ValueError("Point check must belong to the grade.")

    try:
        with OrmSession(engine) as orm:
            if orm.get(SessionRecord, answer.session_id) is None:
                raise ValueError("Cannot save an answer for an unknown session.")
            if orm.get(QuestionRecord, answer.question_id) is None:
                raise ValueError("Cannot save an answer for an unknown question.")

            orm.add(
                AnswerRecord(
                    id=answer.id,
                    session_id=answer.session_id,
                    question_id=answer.question_id,
                    text=answer.text,
                    is_followup=answer.is_followup,
                    seconds_taken=answer.seconds_taken,
                    created_at=answer.created_at,
                )
            )
            orm.flush()
            orm.add(
                GradeRecord(
                    id=grade.id,
                    answer_id=grade.answer_id,
                    points=grade.points,
                    max_points=grade.max_points,
                    correctness=grade.correctness,
                    depth=grade.depth,
                    clarity=grade.clarity,
                    grader_model=grade.grader_model,
                    prompt_version=grade.prompt_version,
                )
            )
            orm.flush()
            for check in point_checks:
                orm.add(
                    PointCheckRecord(
                        id=check.id,
                        grade_id=check.grade_id,
                        key_point=check.key_point,
                        verdict=check.verdict,
                        quote=check.quote,
                    )
                )
            orm.commit()
    except IntegrityError as error:
        raise ValueError("Failed to save the graded answer.") from error
    return answer, grade, point_checks
