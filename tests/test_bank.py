from coach.bank.search import load_starter_questions, pick_questions, stable_question_id
from coach.domain.models import Track


def test_starter_bank_shape():
    questions = load_starter_questions()
    assert len(questions) == 20
    assert len({stable_question_id(question.text) for question in questions}) == 20
    for track in Track:
        track_questions = [q for q in questions if q.track == track]
        assert len(track_questions) == 5
        assert all(len(question.key_points) == 4 for question in track_questions)


def test_pick_questions_excludes_used_and_matches_track():
    first = pick_questions(Track.SYSTEM_DESIGN, 1, 2)
    assert len(first) == 1
    assert first[0].track == Track.SYSTEM_DESIGN

    remainder = pick_questions(
        Track.SYSTEM_DESIGN,
        5,
        2,
        exclude={first[0].id},
    )
    assert all(question.id != first[0].id for question in remainder)
