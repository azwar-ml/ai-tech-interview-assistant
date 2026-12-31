"""Overfitting polynomial-degree figure."""

import plotly.graph_objects as go


def overfitting_figure(degree: int) -> tuple[go.Figure, str]:
    degrees = list(range(1, 13))
    training = [0.25 * (12 - value) / 11 + 0.02 * value for value in degrees]
    validation = [
        0.12 + abs(value - 4) * 0.025
        for value in degrees
    ]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=degrees,
            y=training,
            mode="lines+markers",
            name="Training error",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=degrees,
            y=validation,
            mode="lines+markers",
            name="Validation error",
        )
    )
    fig.add_vline(x=degree, line_dash="dash")
    fig.update_layout(
        template="tech_coach",
        font={"size": 14},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        showlegend=True,
        modebar={"remove": ["zoom", "pan", "select", "lasso"]},
        xaxis={"title": "Polynomial degree", "automargin": True},
        yaxis={"title": "Error", "range": [0, 0.4], "automargin": True},
    )
    takeaway = (
        "Training error keeps falling while validation error turns up "
        f"when complexity reaches degree {degree}."
    )
    return fig, takeaway


make_overfitting_figure = overfitting_figure
