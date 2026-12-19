"""The charts, shared by the dashboard and the README images."""

import pandas as pd
import plotly.graph_objects as go

BLUE = "#257de0"    # every bar, and desktop
ORANGE = "#f47230"  # mobile
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'


def _style(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=8, r=60, t=8, b=8), showlegend=False,
        plot_bgcolor="#ffffff", paper_bgcolor="#ffffff",
        font=dict(family=FONT, size=14, color=INK),
        hoverlabel=dict(bgcolor="#ffffff", font=dict(color=INK)),
    )
    fig.update_yaxes(title=None, showgrid=False, ticks="", automargin=True)
    return fig


def horizontal_bars(labels: list[str], values: list[int], hover: list[str]) -> go.Figure:
    """One bar per label, in the order given, with the count at the end of each bar."""
    fig = go.Figure(
        go.Bar(
            x=values, y=labels, orientation="h", width=0.5,
            marker=dict(color=BLUE, cornerradius=4),
            text=[f"{v:,}" for v in values], textposition="outside",
            textfont=dict(color=INK), cliponaxis=False,
            customdata=hover, hovertemplate="<b>%{y}</b><br>%{customdata}<extra></extra>",
        )
    )
    # Plotly draws the first row at the bottom, so reverse it to read downwards.
    fig.update_yaxes(autorange="reversed")
    # Every bar carries its own number, so the axis and grid are not needed.
    fig.update_xaxes(visible=False, rangemode="tozero")
    return _style(fig, 52 * len(labels) + 20)


def rates_with_intervals(table: pd.DataFrame) -> go.Figure:
    """A dot for each rate and a line for its 95% interval. Needs label, rate, low, high."""
    fig = go.Figure()
    for row in table.itertuples():
        fig.add_trace(
            go.Scatter(
                x=[row.rate * 100], y=[row.label], mode="markers+text",
                marker=dict(size=12, color=row.color, line=dict(width=2, color="#ffffff")),
                error_x=dict(
                    type="data", symmetric=False, thickness=2, width=0, color=row.color,
                    array=[(row.high - row.rate) * 100], arrayminus=[(row.rate - row.low) * 100],
                ),
                text=[f"{row.rate:.1%}"], textposition="top center", textfont=dict(color=INK),
                hovertemplate=(
                    f"<b>{row.label}</b><br>{row.rate:.1%} of {row.n:,} carts"
                    f"<br>95% interval {row.low:.1%} to {row.high:.1%}<extra></extra>"
                ),
            )
        )
    fig.update_xaxes(
        range=[30, 41], ticksuffix="%", dtick=2, gridcolor=GRID, linecolor=AXIS,
        tickfont=dict(color=MUTED), title=None, zeroline=False,
    )
    # Padding above and below, so the labels are not cut off.
    fig.update_yaxes(range=[len(table) - 0.4, -0.7])
    return _style(fig, 190)
