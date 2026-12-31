"""Precision-recall trade-off figure."""

import plotly.graph_objects as go


def decision_threshold_figure(threshold: float) -> tuple[go.Figure, str]:
    thresholds = [value / 100 for value in range(5, 96, 5)]
    precision = [min(0.9, 0.15 + value * 0.9) for value in thresholds]
    recall = [max(0.05, 0.95 - value * 0.65) for value in thresholds]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=thresholds, y=precision, mode="lines", name="Precision"))
    fig.add_trace(go.Scatter(x=thresholds, y=recall, mode="lines", name="Recall"))
    fig.add_vline(x=threshold, line_dash="dash")
    fig.update_layout(
        template="tech_coach",
        font={"size": 14},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        modebar={"remove": ["zoom", "pan", "select", "lasso"]},
        xaxis={"title": "Decision threshold", "automargin": True},
        yaxis={"title": "Score", "range": [0, 1], "automargin": True},
    )
    takeaway = (
        f"At threshold {threshold:.2f}, precision and recall trade off "
        "when only 5% of cases are positive."
    )
    return fig, takeaway


make_decision_threshold_figure = decision_threshold_figure
