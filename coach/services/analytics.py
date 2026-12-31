"""Pure analytics calculations."""


import pandas as pd


def totals_by_topic(frame: pd.DataFrame) -> dict[str, tuple[int, int]]:
    totals: dict[str, tuple[int, int]] = {}
    for topic, group in frame.groupby("topic"):
        totals[str(topic)] = (
            int(group["points"].sum()),
            int(group["max_points"].sum()),
        )
    return totals


def score_topic_totals(frame: pd.DataFrame) -> dict[str, float | None]:
    return {
        topic: (points / max_points if max_points else None)
        for topic, (points, max_points) in totals_by_topic(frame).items()
    }


def decompose_change(
    before: dict[str, tuple[int, int]],
    after: dict[str, tuple[int, int]],
) -> dict[str, object]:
    before_max = sum(max_points for _, max_points in before.values())
    after_max = sum(max_points for _, max_points in after.values())
    if before_max == 0 or after_max == 0:
        raise ValueError("Both periods need a positive maximum score.")

    shared = sorted(set(before) & set(after))
    performance = 0.0
    topic_mix = 0.0
    every_topic_fell = True

    before_score = sum(points for points, _ in before.values()) / before_max
    after_score = sum(points for points, _ in after.values()) / after_max

    for topic in shared:
        before_points, before_topic_max = before[topic]
        after_points, after_topic_max = after[topic]
        w1 = before_topic_max / before_max
        w2 = after_topic_max / after_max
        r1 = before_points / before_topic_max if before_topic_max else 0.0
        r2 = after_points / after_topic_max if after_topic_max else 0.0
        performance += ((w1 + w2) / 2) * (r2 - r1)
        topic_mix += ((r1 + r2) / 2) * (w2 - w1)
        if r2 >= r1:
            every_topic_fell = False

    return {
        "before_score": before_score,
        "after_score": after_score,
        "change": after_score - before_score,
        "performance": performance,
        "topic_mix": topic_mix,
        "every_topic_fell": every_topic_fell,
        "left_out": sorted((set(before) | set(after)) - set(shared)),
    }


def build_headline(frame: pd.DataFrame) -> str:
    totals = totals_by_topic(frame)
    weighted = [
        (topic, points / max_points)
        for topic, (points, max_points) in totals.items()
        if max_points
    ]
    if not weighted:
        return "No interview answers are available"
    weakest_topic, weakest_score = min(
        weighted,
        key=lambda item: item[1],
    )
    answer_count = int(frame.shape[0])
    return (
        f"{weakest_topic} is holding you back: "
        f"{weakest_score:.0%} over {answer_count} answers"
    )


def rolling_session_scores(
    frame: pd.DataFrame,
    window: int = 3,
) -> pd.DataFrame:
    session_totals = (
        frame.groupby("session_number", as_index=False)[["points", "max_points"]]
        .sum()
    )
    session_totals["score"] = (
        session_totals["points"] / session_totals["max_points"]
    )
    session_totals["rolling"] = (
        session_totals["score"].rolling(window, min_periods=1).mean()
    )
    return session_totals


def shared_topics_for_halves(
    frame: pd.DataFrame,
    minimum_answers: int = 5,
) -> tuple[dict[str, tuple[int, int]], dict[str, tuple[int, int]], list[str]]:
    session_numbers = sorted(frame["session_number"].unique())
    if len(session_numbers) < 2:
        return {}, {}, sorted(frame["topic"].unique())
    midpoint = len(session_numbers) // 2
    first_sessions = set(session_numbers[:midpoint])
    second_sessions = set(session_numbers[midpoint:])
    first = frame[frame["session_number"].isin(first_sessions)]
    second = frame[frame["session_number"].isin(second_sessions)]

    first_counts = first.groupby("topic").size()
    second_counts = second.groupby("topic").size()
    shared = [
        topic
        for topic in sorted(set(first_counts.index) & set(second_counts.index))
        if first_counts[topic] >= minimum_answers
        and second_counts[topic] >= minimum_answers
    ]
    left_out = sorted(
        set(frame["topic"].unique()) - set(shared)
    )
    return totals_by_topic(first[first["topic"].isin(shared)]), totals_by_topic(
        second[second["topic"].isin(shared)]
    ), left_out
