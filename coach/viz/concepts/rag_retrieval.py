"""RAG retrieval-count figure."""

import plotly.graph_objects as go


def rag_retrieval_figure(chunks: int) -> tuple[go.Figure, str]:
    counts = list(range(1, 21))
    recall = [1 - 0.58 ** value for value in counts]
    useful_share = [0.72 / (1 + 0.08 * (value - 1)) for value in counts]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=counts,
            y=recall,
            mode="lines",
            name="Recall",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=counts,
            y=useful_share,
            mode="lines",
            name="Useful share",
        )
    )
    fig.add_vline(x=chunks, line_dash="dash")
    fig.update_layout(
        template="tech_coach",
        font={"size": 14},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        modebar={"remove": ["zoom", "pan", "select", "lasso"]},
        xaxis={"title": "Chunks retrieved", "range": [1, 20], "automargin": True},
        yaxis={"title": "Share", "range": [0, 1], "automargin": True},
    )
    takeaway = (
        f"Retrieving {chunks} chunks raises recall while the useful share "
        "of the context falls."
    )
    return fig, takeaway


make_rag_retrieval_figure = rag_retrieval_figure
