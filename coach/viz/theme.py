"""Visualization theme and registered Plotly template."""

import plotly.graph_objects as go
import plotly.io as pio

TECH_COACH_COLORS = {
    "primary": "#0072B2",
    "text": "#16202E",
    "background": "#FFFFFF",
    "secondary": "#F4F7FA",
    "accent": "#D55E00",
    "muted": "#9AA7B4",
    "grid": "#DFE6EE",
}

TECH_COACH_TEMPLATE = go.layout.Template(
    layout={
        "colorway": [TECH_COACH_COLORS["primary"], TECH_COACH_COLORS["accent"]],
        "font": {"color": TECH_COACH_COLORS["text"]},
        "paper_bgcolor": TECH_COACH_COLORS["background"],
        "plot_bgcolor": TECH_COACH_COLORS["secondary"],
        "xaxis": {"gridcolor": TECH_COACH_COLORS["grid"]},
        "yaxis": {"gridcolor": TECH_COACH_COLORS["grid"]},
    }
)

pio.templates["tech_coach"] = TECH_COACH_TEMPLATE
