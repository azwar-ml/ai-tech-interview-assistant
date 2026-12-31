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


def _normalize_answer_with_map(text: str) -> tuple[str, list[int]]:
    normalized: list[str] = []
    map_to_original: list[int] = []
    previous_was_space = False

    for original_index, character in enumerate(text):
        character = character.replace("\u2018", "'").replace("\u2019", "'")
        character = character.replace("\u201c", '"').replace("\u201d", '"')
        character = unicodedata.normalize("NFKC", character)
        if character.isspace():
            if previous_was_space:
                continue
            character = " "
            previous_was_space = True
        else:
            previous_was_space = False

        folded = character.casefold()
        for folded_character in folded:
            normalized.append(folded_character)
            map_to_original.append(original_index)

    result = "".join(normalized)
    return result, map_to_original


def mark_segments(
    answer: str,
    checks: list,
) -> list[tuple[str, str | None]]:
    normalized_answer, original_map = _normalize_answer_with_map(answer)
    matches: list[tuple[int, int, str, int]] = []

    for check in checks:
        quote = getattr(check, "quote", "")
        verdict = getattr(check, "verdict", None)
        if not quote_is_present(answer, quote):
            continue
        kind = "hit" if verdict == Verdict.HIT else (
            "partial" if verdict == Verdict.PARTIAL else None
        )
        if kind is None:
            continue

        normalized_quote = _strip_edge_punctuation(
            _normalize_quote_text(quote)
        )
        if not normalized_quote:
            continue
        pattern = rf"(?<!\w){re.escape(normalized_quote)}(?!\w)"
        for match in re.finditer(pattern, normalized_answer):
            if match.start() >= len(original_map) or match.end() == 0:
                continue
            start = original_map[match.start()]
            end = original_map[match.end() - 1] + 1
            matches.append((start, end, kind, end - start))

    matches.sort(key=lambda item: (-item[3], item[0], item[1]))
    selected: list[tuple[int, int, str, int]] = []
    occupied: list[tuple[int, int]] = []
    for match in matches:
        start, end, _, _ = match
        if any(start < occupied_end and end > occupied_start
               for occupied_start, occupied_end in occupied):
            continue
        selected.append(match)
        occupied.append((start, end))

    selected.sort(key=lambda item: item[0])
    segments: list[tuple[str, str | None]] = []
    position = 0
    for start, end, kind, _ in selected:
        if start > position:
            segments.append((answer[position:start], None))
        segments.append((answer[start:end], kind))
        position = end
    if position < len(answer):
        segments.append((answer[position:], None))
    if not segments and answer:
        segments.append((answer, None))
    if "".join(text for text, _ in segments) != answer:
        return [(answer, None)]
    return segments
