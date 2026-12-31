from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session as OrmSession

from coach.db.tables import AnswerRecord, GradeRecord, SessionRecord
from coach.domain.models import Answer, Grade, Session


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
