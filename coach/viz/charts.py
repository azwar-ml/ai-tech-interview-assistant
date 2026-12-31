"""Plotly chart builders."""

import pandas as pd
import plotly.graph_objects as go

from coach.services.analytics import (
    rolling_session_scores,
    totals_by_topic,
)
from coach.viz.theme import TECH_COACH_COLORS


def _layout(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        template="tech_coach",
        title=title,
        font={"size": 14},
        showlegend=False,
        plot_bgcolor=TECH_COACH_COLORS["background"],
        paper_bgcolor=TECH_COACH_COLORS["background"],
        margin={"l": 70, "r": 30, "t": 70, "b": 60},
        height=380,
    )
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    fig.update_layout(modebar={"remove": ["zoom", "pan", "select", "lasso"]})
    return fig


def topic_score_chart(
    frame: pd.DataFrame,
    finding_title: str,
) -> go.Figure:
    counts = frame.groupby("topic").size()
    totals = totals_by_topic(frame)
    rows = []
    for topic, (points, max_points) in totals.items():
        score = points / max_points if max_points else None
        rows.append((topic, score, int(counts.get(topic, 0))))
    rows.sort(key=lambda row: row[1] if row[1] is not None else 1)
    topics = [row[0] for row in rows]
    scores = [row[1] for row in rows]
    labels = [
        "too few answers"
        if row[2] < 5
        else f"{row[1]:.0%}, n={row[2]}"
        for row in rows
    ]
    weakest = rows[0][0] if rows else None
    colors = [
        TECH_COACH_COLORS["accent"]
        if topic == weakest
        else TECH_COACH_COLORS["muted"]
        for topic in topics
    ]
    fig = go.Figure(
        go.Bar(
            x=[score if score is not None else 0 for score in scores],
            y=topics,
            orientation="h",
            marker={"color": colors},
            text=labels,
            textposition="outside",
        )
    )
    fig.update_xaxes(range=[0, 1])
    return _layout(fig, finding_title)


def session_score_chart(
    frame: pd.DataFrame,
    finding_title: str,
) -> go.Figure:
    sessions = rolling_session_scores(frame)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=sessions["session_number"],
            y=sessions["score"],
            mode="markers",
            marker={"color": TECH_COACH_COLORS["muted"]},
            name="Session score",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sessions["session_number"],
            y=sessions["rolling"],
            mode="lines",
            line={"color": TECH_COACH_COLORS["primary"], "width": 3},
            name="3-session rolling mean",
        )
    )
    fig.update_yaxes(range=[0, 1])
    fig.update_layout(showlegend=False)
    return _layout(fig, finding_title)


def change_split_chart(
    performance: float,
    topic_mix: float,
    finding_title: str,
) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=["Performance", "Topic mix"],
            y=[performance, topic_mix],
            marker={
                "color": [
                    TECH_COACH_COLORS["primary"],
                    TECH_COACH_COLORS["accent"]
                    if topic_mix < 0
                    else TECH_COACH_COLORS["primary"],
                ]
            },
            text=[f"{performance:+.1%}", f"{topic_mix:+.1%}"],
            textposition="outside",
        )
    )
    fig.update_yaxes(zeroline=True)
    return _layout(fig, finding_title)


def topic_difficulty_heatmap(
    frame: pd.DataFrame,
    finding_title: str,
) -> go.Figure:
    grouped = frame.groupby(["topic", "difficulty"], as_index=False)[
        ["points", "max_points"]
    ].sum()
    topics = sorted(frame["topic"].unique())
    difficulty_values = [1, 2, 3]
    scores = []
    annotations = []
    for topic_index, topic in enumerate(topics):
        score_row = []
        for difficulty_index, difficulty in enumerate(difficulty_values):
            rows = grouped[
                (grouped["topic"] == topic)
                & (grouped["difficulty"] == difficulty)
            ]
            if rows.empty:
                score_row.append(0)
                annotations.append(
                    {
                        "x": difficulty_index,
                        "y": topic_index,
                        "text": "not tried",
                        "showarrow": False,
                    }
                )
            else:
                row = rows.iloc[0]
                score = row["points"] / row["max_points"]
                score_row.append(score)
                count = int(
                    frame[
                        (frame["topic"] == topic)
                        & (frame["difficulty"] == difficulty)
                    ].shape[0]
                )
                annotations.append(
                    {
                        "x": difficulty_index,
                        "y": topic_index,
                        "text": f"{score:.0%}<br>n={count}",
                        "showarrow": False,
                    }
                )
        scores.append(score_row)
    fig = go.Figure(
        go.Heatmap(
            z=scores,
            x=["Level 1", "Level 2", "Level 3"],
            y=topics,
            colorscale=[
                [0, TECH_COACH_COLORS["background"]],
                [1, TECH_COACH_COLORS["primary"]],
            ],
            zmin=0,
            zmax=1,
            showscale=False,
        )
    )
    fig.update_layout(annotations=annotations)
    return _layout(fig, finding_title)
