"""Asymptotic growth figure."""

import math

import plotly.graph_objects as go


def growth_of_work_figure(size: int) -> tuple[go.Figure, str]:
    sizes = [10, 100, 1_000, 10_000, 100_000, 1_000_000]
    traces = [
        ("O(1)", [1] * len(sizes)),
        ("O(log n)", [math.log2(value) for value in sizes]),
        ("O(n)", sizes),
        ("O(n log n)", [value * math.log2(value) for value in sizes]),
        ("O(n squared)", [value * value for value in sizes]),
    ]
    fig = go.Figure()
    for name, values in traces:
        fig.add_trace(go.Scatter(x=sizes, y=values, mode="lines", name=name))
    fig.add_vline(x=size, line_dash="dash")
    fig.update_layout(
        template="tech_coach",
        font={"size": 14},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        modebar={"remove": ["zoom", "pan", "select", "lasso"]},
        xaxis={
            "title": "Input size n",
            "type": "log",
            "range": [1, 6],
            "automargin": True,
        },
        yaxis={
            "title": "Steps",
            "type": "log",
            "automargin": True,
        },
    )
    takeaway = (
        f"At n={size:,}, quadratic work grows far beyond linear and log-linear work."
    )
    return fig, takeaway


make_growth_of_work_figure = growth_of_work_figure
