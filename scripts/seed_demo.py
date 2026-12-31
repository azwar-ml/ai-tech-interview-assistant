"""Seed the fixed deterministic demo learner."""

import csv
import random
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "data" / "demo" / "learner.csv"
TRACKS = (
    "SQL and Python",
    "Machine Learning and Data Science",
    "System Design",
)

PERIOD_TOTALS = {
    "before": {
        "SQL and Python": (64, 80),
        "Machine Learning and Data Science": (58, 96),
        "System Design": (90, 224),
    },
    "after": {
        "SQL and Python": (187, 240),
        "Machine Learning and Data Science": (44, 80),
        "System Design": (15, 40),
    },
}


def allocate_points(total: int, answer_count: int, rng: random.Random) -> list[int]:
    points = [0] * answer_count
    remaining = total
    for index in rng.sample(range(answer_count), answer_count):
        if remaining <= 0:
            break
        available = min(8, remaining)
        points[index] = available
        remaining -= available
    if remaining:
        raise ValueError(
            "Could not allocate demo points within eight points per answer"
        )

    for _ in range(answer_count * 4):
        if sum(points) == total:
            break
        index = rng.randrange(answer_count)
        change = rng.choice((-1, 1))
        if 0 <= points[index] + change <= 8:
            points[index] += change
    if sum(points) != total:
        raise ValueError("Demo point allocation did not reach the exact target")
    return points


def main() -> None:
    rng = random.Random(42)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    rows = []

    for period, topic_totals in PERIOD_TOTALS.items():
        for topic, (points, max_points) in topic_totals.items():
            answer_count = max_points // 8
            session_numbers = (
                list(range(1, 11))
                if period == "before"
                else list(range(11, 20))
            )
            topic_points = allocate_points(points, answer_count, rng)
            for answer_index, answer_points in enumerate(topic_points):
                session_number = session_numbers[
                    answer_index % len(session_numbers)
                ]
                session_offset = session_number - 1
                date = f"2026-01-{session_offset + 1:02d}"
                rows.append(
                    {
                        "session_number": session_number,
                        "date": date,
                        "period": period,
                        "topic": topic,
                        "difficulty": 1 + rng.randrange(3),
                        "points": answer_points,
                        "max_points": 8,
                    }
                )

    rng.shuffle(rows)
    with OUTPUT.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=[
                "session_number",
                "date",
                "period",
                "topic",
                "difficulty",
                "points",
                "max_points",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
