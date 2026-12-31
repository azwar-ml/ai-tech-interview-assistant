from coach.domain.models import Verdict
from coach.domain.scoring import (
    pooled_score,
    quote_is_present,
    score_key_points,
    verify_quote_verdict,
)


def test_quote_must_appear_in_answer():
    assert quote_is_present("Use an index to speed reads.", "Use an index") is True
    assert quote_is_present("Use an index to speed reads.", "use an index") is True


def test_quote_matching_normalizes_case_and_punctuation():
    assert quote_is_present("I would use LoRA, so.", "I would use lora") is True


def test_quote_rejects_too_short_quotes():
    assert quote_is_present("Any answer.", ".") is False
    assert quote_is_present("The letter a.", "a") is False


def test_missing_quote_converts_verdict_to_missed():
    assert (
        verify_quote_verdict(
            "Indexes help queries.",
            "The database uses a hash table",
            Verdict.HIT,
        )
        == Verdict.MISSED
    )


def test_key_point_score():
    verdicts = [Verdict.HIT, Verdict.PARTIAL, Verdict.MISSED]
    assert score_key_points(verdicts) == (3, 6)


def test_pooled_score_sums_numerators_and_denominators():
    assert pooled_score([(2, 4), (3, 6)]) == 5 / 10


def test_pooled_score_handles_no_maximum():
    assert pooled_score([]) is None
