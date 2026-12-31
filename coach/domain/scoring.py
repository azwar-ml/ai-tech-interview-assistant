import re
import unicodedata

from coach.domain.models import Verdict


def _normalize_quote_text(text: str) -> str:
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _strip_edge_punctuation(text: str) -> str:
    return text.strip(" \t\r\n.,;:!?\"'()[]{}<>")


def quote_is_present(answer_text: str, quote: str) -> bool:
    normalized_quote = _strip_edge_punctuation(_normalize_quote_text(quote))
    alphanumeric_count = sum(
        character.isalnum()
        for character in normalized_quote
    )
    if alphanumeric_count < 3:
        return False

    normalized_answer = _normalize_quote_text(answer_text)
    if not normalized_quote:
        return False

    pattern = rf"(?<!\w){re.escape(normalized_quote)}(?!\w)"
    return re.search(pattern, normalized_answer) is not None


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
