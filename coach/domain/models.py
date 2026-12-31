from datetime import UTC, datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


def utc_now() -> datetime:
    return datetime.now(UTC)


def ensure_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


class Track(str, Enum):
    MACHINE_LEARNING_AND_DATA_SCIENCE = "Machine Learning and Data Science"
    GENERATIVE_AI_AND_RAG = "Generative AI and RAG"
    SYSTEM_DESIGN = "System Design"
    SQL_AND_PYTHON = "SQL and Python"


class Mode(str, Enum):
    CHAT = "chat"
    VOICE = "voice"
    LIVE = "live"


class Verdict(str, Enum):
    HIT = "hit"
    PARTIAL = "partial"
    MISSED = "missed"


class User(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    email: str
    created_at: datetime = Field(default_factory=utc_now)

    @field_validator("created_at")
    @classmethod
    def normalize_created_at(cls, value: datetime) -> datetime:
        return ensure_utc(value)


class Question(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    track: Track
    topic: str
    difficulty: int = Field(ge=1, le=3)
    text: str
    model_answer: str
    key_points: list[str]
    hint: str = ""
    reviewed: bool = False
    source: str
    source_url: str
    license: str


class Session(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    user_id: UUID
    track: Track
    mode: Mode
    started_at: datetime = Field(default_factory=utc_now)
    ended_at: datetime | None = None
    is_demo: bool = False

    @field_validator("started_at", "ended_at")
    @classmethod
    def normalize_session_times(cls, value: datetime | None) -> datetime | None:
        return ensure_utc(value) if value is not None else None


class Answer(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    session_id: UUID
    question_id: UUID
    text: str
    is_followup: bool = False
    seconds_taken: float = Field(ge=0)
    created_at: datetime = Field(default_factory=utc_now)

    @field_validator("created_at")
    @classmethod
    def normalize_created_at(cls, value: datetime) -> datetime:
        return ensure_utc(value)


class Grade(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    answer_id: UUID
    points: int = Field(ge=0)
    max_points: int = Field(gt=0)
    correctness: int = Field(ge=0, le=4)
    depth: int = Field(ge=0, le=4)
    clarity: int = Field(ge=0, le=4)
    grader_model: str
    prompt_version: str


class PointCheck(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    grade_id: UUID
    key_point: str
    verdict: Verdict
    quote: str
