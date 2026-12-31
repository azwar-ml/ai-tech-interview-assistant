from coach.bank.search import load_starter_questions
from coach.domain.models import Verdict
from coach.services.grading import (
    GradingReply,
    PointCheckReply,
    grade_answer,
)


class SequenceRouter:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.model_name = "fake-model"
        self.calls = 0

    def structured(self, messages, schema):
        self.calls += 1
        return next(self.replies)


def first_question():
    for question in load_starter_questions():
        if question.topic == "Overfitting":
            return question
    raise AssertionError("Starter question missing")


def test_correct_quote_scores_hit():
    question = first_question()
    answer = (
        "The gap means overfitting and the model learned noise. "
        "I would use regularisation and cross-validation."
    )
    reply = GradingReply(
        point_checks=[
            PointCheckReply(
                key_point_number=number,
                verdict=Verdict.HIT,
                quote=answer,
            )
            for number in range(1, 5)
        ],
        correctness=4,
        depth=4,
        clarity=4,
    )
    grade, checks = grade_answer(question, answer, SequenceRouter([reply]))
    assert grade.points == 8
    assert all(check.verdict == Verdict.HIT for check in checks)


def test_invented_quote_is_retried_and_failed_quote_is_missed():
    question = first_question()
    answer = "The model is overfitting."
    first = GradingReply(
        point_checks=[
            PointCheckReply(
                key_point_number=number,
                verdict=Verdict.HIT,
                quote="invented evidence",
            )
            for number in range(1, 5)
        ],
        correctness=2,
        depth=2,
        clarity=2,
    )
    retry = GradingReply(
        point_checks=[
            PointCheckReply(
                key_point_number=number,
                verdict=Verdict.MISSED,
                quote="",
            )
            for number in range(1, 5)
        ],
        correctness=2,
        depth=2,
        clarity=2,
    )
    grade, checks = grade_answer(
        question,
        answer,
        SequenceRouter([first, retry]),
    )
    assert grade.points == 0
    assert all(check.quote == "" for check in checks)


def test_retry_can_replace_a_successful_quote():
    question = first_question()
    answer = "The model is overfitting because it learned noise."
    first = GradingReply(
        point_checks=[
            PointCheckReply(
                key_point_number=1,
                verdict=Verdict.HIT,
                quote="not in the answer",
            )
            for _ in range(1)
        ] + [
            PointCheckReply(
                key_point_number=number,
                verdict=Verdict.MISSED,
                quote="",
            )
            for number in range(2, 5)
        ],
        correctness=2,
        depth=2,
        clarity=2,
    )
    retry = GradingReply(
        point_checks=[
            PointCheckReply(
                key_point_number=1,
                verdict=Verdict.HIT,
                quote="learned noise",
            )
        ],
        correctness=2,
        depth=2,
        clarity=2,
    )
    router = SequenceRouter([first, retry])
    grade, checks = grade_answer(question, answer, router)
    assert router.calls == 2
    assert grade.points == 2
    assert checks[0].verdict == Verdict.HIT


def test_skip_scores_zero_without_ai():
    question = first_question()

    class NoAI:
        model_name = "should-not-run"

        def structured(self, messages, schema):
            raise AssertionError("Skipped question called AI")

    grade, checks = grade_answer(question, "", NoAI())
    assert grade.points == 0
    assert grade.max_points == 8
    assert len(checks) == 4
