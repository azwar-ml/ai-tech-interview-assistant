import pandas as pd

from coach.services.analytics import decompose_change, totals_by_topic
from coach.viz.charts import (
    change_split_chart,
    session_score_chart,
    topic_difficulty_heatmap,
    topic_score_chart,
)


def test_demo_totals_and_decomposition():
    frame = pd.read_csv("data/demo/learner.csv")
    before = (
        frame[frame["period"] == "before"]
        .groupby("topic")[["points", "max_points"]]
        .sum()
    )
    after = (
        frame[frame["period"] == "after"]
        .groupby("topic")[["points", "max_points"]]
        .sum()
    )
    before_totals = {
        topic: (int(row.points), int(row.max_points))
        for topic, row in before.iterrows()
    }
    after_totals = {
        topic: (int(row.points), int(row.max_points))
        for topic, row in after.iterrows()
    }
    assert before_totals["SQL and Python"] == (64, 80)
    assert before_totals["Machine Learning and Data Science"] == (58, 96)
    assert before_totals["System Design"] == (90, 224)
    assert after_totals["SQL and Python"] == (187, 240)
    assert after_totals["Machine Learning and Data Science"] == (44, 80)
    assert after_totals["System Design"] == (15, 40)

    split = decompose_change(before_totals, after_totals)
    assert round(split["before_score"] * 100, 1) == 53.0
    assert round(split["after_score"] * 100, 1) == 68.3
    assert round(split["change"] * 100, 1) == 15.3
    assert round(split["performance"] * 100, 1) == -3.1
    assert round(split["topic_mix"] * 100, 1) == 18.4
    assert split["every_topic_fell"] is True


def test_topic_totals_add_to_overall():
    frame = pd.read_csv("data/demo/learner.csv")
    totals = totals_by_topic(frame)
    assert sum(points for points, _ in totals.values()) == int(
        frame["points"].sum()
    )
    assert sum(max_points for _, max_points in totals.values()) == int(
        frame["max_points"].sum()
    )


def test_all_results_charts_render():
    frame = pd.read_csv("data/demo/learner.csv")
    assert topic_score_chart(frame, "Topic finding").data
    assert session_score_chart(frame, "Session finding").data
    assert change_split_chart(-0.031, 0.184, "Change finding").data
    assert topic_difficulty_heatmap(frame, "Difficulty finding").data
