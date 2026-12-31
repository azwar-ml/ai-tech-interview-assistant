from coach.domain.models import Verdict


def quote_is_present(answer_text: str, quote: str) -> bool:
    return bool(quote) and quote in answer_text


def verify_quote_verdict(answer_text: str, quote: str, verdict: Verdict) -> Verdict:
    if quote_is_present(answer_text, quote):
        return verdict
    return Verdict.MISSED


def score_verdict(verdict: Verdict) -> int:
    if verdict == Verdict.HIT:
        return 2
    if verdict == Verdict.PARTIAL:
        return 1
    return 0


def score_key_points(verdicts: list[Verdict]) -> tuple[int, int]:
    points = sum(score_verdict(verdict) for verdict in verdicts)
    max_points = 2 * len(verdicts)
    return points, max_points


def pooled_score(points_and_maxima: list[tuple[int, int]]) -> float | None:
    points = sum(pair[0] for pair in points_and_maxima)
    max_points = sum(pair[1] for pair in points_and_maxima)
    if max_points == 0:
        return None
    return points / max_points
