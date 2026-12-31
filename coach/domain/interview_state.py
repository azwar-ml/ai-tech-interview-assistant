"""Pure interview state transitions."""

from dataclasses import dataclass, field
from enum import Enum

from coach.bank.search import pick_questions
from coach.domain.models import Question, Track


class InterviewStage(str, Enum):
    SETUP = "setup"
    ASKING = "asking"
    MARKING = "marking"
    REPORT = "report"


LEVEL_DIFFICULTIES = {
    "Warm-up": 1,
    "Standard": 2,
    "Hard": 3,
}


@dataclass
class InterviewState:
    track: Track
    stage: InterviewStage = InterviewStage.SETUP
    level: int = 2
    level_name: str = "Standard"
    questions: list[Question] = field(default_factory=list)
    current_index: int = 0
    answers: list[str] = field(default_factory=list)
    grades: list[object] = field(default_factory=list)
    used_question_ids: set[str] = field(default_factory=set)

    @property
    def current_question(self) -> Question | None:
        if self.current_index >= len(self.questions):
            return None
        return self.questions[self.current_index]


def setup_interview(
    track: Track | str,
    starting_level: str = "Standard",
    questions: list[Question] | None = None,
) -> InterviewState:
    selected_track = track if isinstance(track, Track) else Track(track)
    level = LEVEL_DIFFICULTIES.get(starting_level, 2)
    pool = questions or pick_questions(selected_track, 20)
    selected = [
        question
        for question in pool
        if question.track == selected_track
    ]
    selected.sort(
        key=lambda question: (
            abs(question.difficulty - level),
            question.difficulty,
            str(question.id),
        )
    )
    selected = selected[:5]
    return InterviewState(
        track=selected_track,
        stage=InterviewStage.SETUP,
        level=level,
        level_name=starting_level,
        questions=selected,
        used_question_ids=set(),
    )


def create_interview(
    track: Track | str,
    starting_level: str = "Standard",
    questions: list[Question] | None = None,
) -> InterviewState:
    return setup_interview(track, starting_level, questions)


def start_interview(state: InterviewState) -> InterviewState:
    state.stage = InterviewStage.ASKING
    return state


def begin_interview(state: InterviewState) -> InterviewState:
    return start_interview(state)


def next_question(
    state: InterviewState,
) -> Question | None:
    state.stage = InterviewStage.ASKING
    if state.current_index >= len(state.questions):
        state.stage = InterviewStage.REPORT
        return None
    question = state.questions[state.current_index]
    state.used_question_ids.add(str(question.id))
    return question


def advance_interview(
    state: InterviewState,
    performance: float,
    available_questions: list[Question] | None = None,
) -> InterviewState:
    performance = performance * 100 if performance <= 1 else performance
    target_level = state.level
    if performance >= 75:
        target_level = min(3, state.level + 1)
    elif performance < 40:
        target_level = max(1, state.level - 1)

    pool = available_questions or pick_questions(state.track, 20)
    used = state.used_question_ids
    candidates = [
        question
        for question in pool
        if question.track == state.track
        and str(question.id) not in used
    ]
    if candidates:
        candidates.sort(
            key=lambda question: (
                abs(question.difficulty - target_level),
                abs(question.difficulty - state.level),
                str(question.id),
            )
        )
        state.level = target_level
        state.current_index += 1
        if state.current_index < 5:
            state.questions[state.current_index] = candidates[0]
            state.used_question_ids.add(str(candidates[0].id))
            state.stage = InterviewStage.ASKING
        else:
            state.stage = InterviewStage.REPORT
    else:
        state.current_index += 1
        if state.current_index >= 5:
            state.stage = InterviewStage.REPORT
        else:
            state.stage = InterviewStage.ASKING
    return state


def record_answer(state: InterviewState, answer: str) -> InterviewState:
    state.answers.append(answer)
    state.stage = InterviewStage.MARKING
    return state
