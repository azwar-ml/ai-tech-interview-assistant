"""Question bank loading and selection."""

import json
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

from coach.domain.models import Question, Track

SOURCE_URL = "https://github.com/azwar-ml/ai-tech-interview-assistant"
STARTER_PATH = Path(__file__).resolve().parents[2] / "data" / "starter_bank.json"


def stable_question_id(text: str) -> UUID:
    return uuid5(NAMESPACE_URL, text.strip())


def load_starter_questions(path: Path | str = STARTER_PATH) -> list[Question]:
    with Path(path).open("r", encoding="utf-8") as bank_file:
        raw_questions = json.load(bank_file)

    questions = []
    for item in raw_questions:
        questions.append(
            Question(
                id=stable_question_id(item["text"]),
                track=Track(item["track"]),
                topic=item["topic"],
                difficulty=item["difficulty"],
                text=item["text"],
                model_answer=item["model_answer"],
                key_points=item["key_points"],
                hint=item.get("hint", ""),
                reviewed=False,
                source="Tech Coach starter set",
                source_url=SOURCE_URL,
                license="Original",
            )
        )
    return questions


def pick_questions(
    track: Track | str,
    count: int,
    difficulty: int | None = None,
    exclude: set[UUID] | list[UUID] | list[str] | None = None,
) -> list[Question]:
    selected_track = track if isinstance(track, Track) else Track(track)
    excluded = set(exclude or [])
    candidates = [
        question
        for question in load_starter_questions()
        if question.track == selected_track
        and question.id not in excluded
        and str(question.id) not in excluded
        and str(question.id) not in {str(item) for item in excluded}
    ]
    if difficulty is not None:
        candidates.sort(
            key=lambda question: (
                abs(question.difficulty - difficulty),
                question.difficulty,
                str(question.id),
            )
        )
    else:
        candidates.sort(key=lambda question: (question.difficulty, str(question.id)))
    return candidates[:count]
