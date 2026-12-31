"""Cache hit-rate latency figure."""

import plotly.graph_objects as go


def cache_latency_figure(hit_rate: float) -> tuple[go.Figure, str]:
    hit_rates = [value / 100 for value in range(100)]
    latencies = [
        value * 1 + (1 - value) * 50
        for value in hit_rates
    ]
    fig = go.Figure(
        go.Scatter(
            x=[value * 100 for value in hit_rates],
            y=latencies,
            mode="lines",
            name="Average response time",
        )
    )
    fig.add_vline(x=hit_rate * 100, line_dash="dash")
    fig.update_layout(
        template="tech_coach",
        font={"size": 14},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        modebar={"remove": ["zoom", "pan", "select", "lasso"]},
        xaxis={"title": "Cache hit rate (%)", "range": [0, 99], "automargin": True},
        yaxis={
            "title": "Average response time (ms)",
            "range": [0, 55],
            "automargin": True,
        },
    )
    average = hit_rate * 1 + (1 - hit_rate) * 50
    takeaway = (
        f"At a {hit_rate:.0%} hit rate, the average response is "
        f"{average:.1f} ms."
    )
    return fig, takeaway


make_cache_latency_figure = cache_latency_figure
