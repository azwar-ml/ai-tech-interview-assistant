"""Learning-rate gradient-descent figure."""

import plotly.graph_objects as go


def learning_rate_figure(rate: float) -> tuple[go.Figure, str]:
    points = [position / 100 for position in range(-100, 101)]
    loss = [point * point for point in points]
    position = 0.8
    path = [position]
    for _ in range(12):
        position = position - rate * 2 * position
        path.append(position)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=points, y=loss, mode="lines", name="Loss"))
    fig.add_trace(
        go.Scatter(
            x=path,
            y=[value * value for value in path],
            mode="lines+markers",
            name="Gradient descent",
        )
    )
    fig.update_layout(
        template="tech_coach",
        font={"size": 14},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        modebar={"remove": ["zoom", "pan", "select", "lasso"]},
        xaxis={"title": "Parameter", "range": [-1, 1], "automargin": True},
        yaxis={"title": "Loss", "automargin": True},
    )
    if rate < 0.25:
        behavior = "crawls toward"
    elif rate < 1:
        behavior = "converges toward"
    else:
        behavior = "diverges away from"
    takeaway = (
        f"At learning rate {rate:.2f}, gradient descent {behavior} the minimum."
    )
    return fig, takeaway


make_learning_rate_figure = learning_rate_figure
