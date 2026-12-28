"""The interactive figures of the documentation: plotly charts written as
HTML snippets into docs/_figures when the documentation is built."""
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

import prices
from cydets import detect_cycles
from cydets import find_local_extrema

# the oemof colour (the ring of the logo) for the data, orange and aqua for the extrema
SERIES, MAXIMUM, MINIMUM = "#1f567d", "#f47230", "#00b894"
# neutral inks. The brackets of the cycles are a light grey, so that they stay
# apart from the data and recede behind it.
INK, MUTED, GRID, BRACKET = "#191919", "#666666", "#e6e6e6", "#a6a6a6"
CONFIG = {"displaylogo": False, "responsive": True, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}


def _style(fig, height, **layout):
    fig.update_layout(
        template="plotly_white", height=height, margin=dict(l=64, r=16, t=40, b=48),
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif", size=13, color=INK),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        hoverlabel=dict(font_size=12), **layout)
    fig.update_xaxes(gridcolor=GRID, linecolor=MUTED, zeroline=False, ticks="outside", tickcolor=MUTED)
    fig.update_yaxes(gridcolor=GRID, linecolor=MUTED, zeroline=False)
    return fig


def _cycle_traces(series, cycles, label, describe):
    """Every cycle as a bracket: a dotted line at the height of its lower
    border peak from its start to its end, and from there a line down to its
    minimum - its depth. Hovering the depth line describes the cycle:
    `label(t)` writes a point of the index, `describe(cycle)` its depth."""
    border_x, border_y, depth_x, depth_y, info = [], [], [], [], []
    for _, c in cycles.iterrows():
        # the cycles are positions in the series: its index gives the x values
        start, end, minimum = (int(c[k]) for k in ("t_start", "t_end", "t_minimum"))
        x_start, x_end, x_minimum = series.index[start], series.index[end], series.index[minimum]
        border = min(series.iloc[start], series.iloc[end])
        border_x += [x_start, x_end, None]
        border_y += [border, border, None]
        depth_x += [x_minimum, x_minimum, None]
        depth_y += [series.iloc[minimum], border, None]
        text = f"{label(x_start)} to {label(x_end)}, minimum at {label(x_minimum)}<br>{describe(c)}"
        info += [text, text, None]
    return [
        go.Scatter(x=border_x, y=border_y, mode="lines", name="cycle duration",
                   line=dict(color=BRACKET, width=1.5, dash="dot"), hoverinfo="skip"),
        go.Scatter(x=depth_x, y=depth_y, mode="lines", name="depth of cycle",
                   line=dict(color=BRACKET, width=2), text=info, hovertemplate="%{text}<extra>cycle</extra>"),
    ]


def usage():
    """The small example of the usage page: its extrema and its cycles."""
    series = pd.Series([0, 2, 1, 0.5, 2, 1.5, 3, 1, 0.8, 2.5, 0])
    cycles = detect_cycles(series)
    minima, maxima = find_local_extrema(series)
    span = series.max() - series.min()
    fig = go.Figure(_cycle_traces(series, cycles, str, lambda c: f"doc {c['doc']:.2f}, depth {c['doc'] * span:.2f}"))
    fig.add_trace(go.Scatter(x=series.index, y=series, mode="lines+markers", name="series",
                             line=dict(color=SERIES, width=2), marker=dict(size=6),
                             hovertemplate="index %{x}: %{y}<extra></extra>"))
    fig.add_trace(go.Scatter(x=series.index[maxima], y=series.iloc[maxima], mode="markers", name="local maximum",
                             marker=dict(symbol="triangle-up", size=13, color=MAXIMUM, line=dict(color="white", width=2)),
                             hovertemplate="local maximum at %{x}<extra></extra>"))
    fig.add_trace(go.Scatter(x=series.index[minima], y=series.iloc[minima], mode="markers", name="local minimum",
                             marker=dict(symbol="triangle-down", size=13, color=MINIMUM, line=dict(color="white", width=2)),
                             hovertemplate="local minimum at %{x}<extra></extra>"))
    _style(fig, 400, hovermode="closest")
    fig.update_xaxes(title="index", dtick=1)
    fig.update_yaxes(title="value")
    return fig


def price_timeline(price, cycles):
    fig = go.Figure(_cycle_traces(price, cycles, lambda t: f"{t:%a %d %b %H:%M} UTC",
                                  lambda c: f"depth {c['depth']:.0f} €/MWh, {c['hours']:.0f} h"))
    fig.add_trace(go.Scatter(x=price.index, y=price, mode="lines", name="price",
                             line=dict(color=SERIES, width=1.5),
                             hovertemplate="%{x|%a %d %b %H:%M} UTC: %{y:.1f} €/MWh<extra></extra>"))
    _style(fig, 460, hovermode="closest")
    fig.update_xaxes(title="time (UTC)", rangeslider=dict(visible=True, thickness=0.08))
    fig.update_yaxes(title="price in €/MWh")
    return fig


def price_scatter(cycles):
    fig = go.Figure(go.Scatter(
        x=cycles["hours"], y=cycles["depth"], mode="markers",
        marker=dict(size=8, color=SERIES, opacity=0.85, line=dict(color="white", width=1)),
        text=[f"{a:%d %b %H:%M} to {b:%d %b %H:%M} UTC" for a, b in zip(cycles["start"], cycles["end"])],
        hovertemplate="%{text}<br>%{x:.0f} h, depth %{y:.0f} €/MWh<extra></extra>"))
    _style(fig, 380, showlegend=False)
    fig.update_xaxes(title="duration of the cycle in h", rangemode="tozero")
    fig.update_yaxes(title="depth in €/MWh", rangemode="tozero")
    return fig


#: widths of the histogram bins: depth in €/MWh, duration in hours
DEPTH_BIN, DURATION_BIN = 25, 12


def _histogram(values, size, x_title, unit):
    """A histogram on a linear axis, the bins starting at 0."""
    fig = go.Figure(go.Histogram(
        x=values, xbins=dict(start=0, size=size), marker=dict(color=SERIES, line=dict(color="white", width=2)),
        hovertemplate=f"%{{x}} {unit}: %{{y}} cycles<extra></extra>"))
    _style(fig, 320, bargap=0, showlegend=False)
    fig.update_xaxes(title=x_title, rangemode="tozero")
    fig.update_yaxes(title="number of cycles")
    return fig


def price_depths(cycles):
    """How many cycles have which depth."""
    return _histogram(cycles["depth"], DEPTH_BIN, f"depth of the cycle in €/MWh (bins of {DEPTH_BIN})", "€/MWh")


def price_durations(cycles):
    """How many cycles last how long."""
    return _histogram(cycles["hours"], DURATION_BIN, f"duration of the cycle in h (bins of {DURATION_BIN} h)", "h")


def _snippet(fig, div_id):
    """The HTML of a figure: its div and the call that draws it. The theme
    loads plotly.js at the end of the page, after this snippet, so the figure
    is drawn once the page is read (DOMContentLoaded fires after the scripts
    at the end of the body have run)."""
    return (f'<div class="cydets-figure"><div id="{div_id}" style="height:{fig.layout.height}px; width:100%;"></div>\n'
            f'<script>document.addEventListener("DOMContentLoaded", function () {{\n'
            f'  var fig = {fig.to_json()};\n'
            f'  Plotly.newPlot("{div_id}", fig.data, fig.layout, {json.dumps(CONFIG)});\n'
            f'}});</script></div>\n')


def write_all(folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    price = prices.load()
    cycles = prices.cycles_of(price)
    figures = {"usage": usage(), "price_timeline": price_timeline(price, cycles), "price_scatter": price_scatter(cycles),
               "price_depths": price_depths(cycles), "price_durations": price_durations(cycles)}
    for name, fig in figures.items():
        (folder / f"{name}.html").write_text(_snippet(fig, f"figure-{name}"), encoding="utf-8")
    # the first rows of the table the charts are drawn from, as the example page shows its code
    head = cycles[["start", "end", "minimum", "hours", "depth"]].head().round({"depth": 1})
    (folder / "price_cycles.txt").write_text(head.to_string() + "\n", encoding="utf-8")
