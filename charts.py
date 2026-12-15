"""Plotly charts for the private admin dashboard."""
from collections import Counter, OrderedDict

import plotly
import plotly.graph_objects as go

# Plum and gold from the artwork, checked for color-blind readers on #FFFCF7.
COMING = "#8E3A6E"
NOT_COMING = "#B47F26"
NO_REPLY = "#BDB3A8"      # neutral gray: "no reply yet"
LIGHT_PLUM = "#D3A9C2"    # lighter step of COMING (plus-ones, pledged)
PLEDGED = LIGHT_PLUM
TEXT = "#4A2B36"
GRID = "#EFE6DA"
PAPER = "#FFFCF7"

PLOT_CONFIG = {"displayModeBar": False, "responsive": True}


def plotly_script_tag():
    """CDN script matching the installed plotly version."""
    ver = plotly.offline.get_plotlyjs_version()
    return f'<script src="https://cdn.plot.ly/plotly-{ver}.min.js" charset="utf-8"></script>'


def _html(fig, title, height=300, top=46):
    fig.update_layout(
        title=dict(text=title, x=0.01, font=dict(size=15)),
        height=height,
        margin=dict(l=8, r=16, t=top, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Cormorant Garamond, Georgia, serif", color=TEXT, size=13),
        legend=dict(orientation="h", y=-0.12, x=0),
        hoverlabel=dict(bgcolor="white", font_color=TEXT),
        bargap=0.35,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig.to_html(full_html=False, include_plotlyjs=False, config=PLOT_CONFIG,
                       default_width="100%", default_height=f"{height}px")


def _empty(title, msg):
    fig = go.Figure()
    fig.add_annotation(text=msg, showarrow=False, font=dict(size=13, color="#857C72"))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _html(fig, title, height=220)


def rsvp_status(n_coming, n_declined, n_no_reply):
    """Donut of invitations: coming / not coming / no reply yet."""
    labels = ["Coming", "Not coming", "No reply yet"]
    values = [n_coming, n_declined, n_no_reply]
    if sum(values) == 0:
        return _empty("Replies", "No replies yet")
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.62, sort=False,
        marker=dict(colors=[COMING, NOT_COMING, NO_REPLY], line=dict(color=PAPER, width=2)),
        textinfo="label+value", textposition="outside",
        hovertemplate="%{label}: %{value} invitations (%{percent})<extra></extra>",
    ))
    fig.update_layout(showlegend=False)
    return _html(fig, "Replies (by invitation)", height=320, top=80)


def headcount(guests, plus_ones, pending_seats):
    """Stacked bar: confirmed guests, their plus-ones, and seats still waiting on a reply."""
    if guests + plus_ones + pending_seats == 0:
        return _empty("Headcount", "No guests yet")
    fig = go.Figure()
    for val, name, color in [(guests, "Guests", COMING), (plus_ones, "Plus-ones", LIGHT_PLUM),
                             (pending_seats, "Waiting on reply", NO_REPLY)]:
        fig.add_bar(y=["People"], x=[val], name=name, orientation="h",
                    marker=dict(color=color, line=dict(color=PAPER, width=2)),
                    text=[str(val) if val else ""], textposition="inside", insidetextanchor="middle",
                    textfont=dict(color="white" if color == COMING else TEXT),
                    hovertemplate=name + ": %{x}<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_yaxes(visible=False)
    return _html(fig, f"Headcount: {guests + plus_ones} coming", height=190)


def replies_over_time(rows):
    """Cumulative replies by date. rows = [(iso_datetime, attending_bool)]."""
    if not rows:
        return _empty("Replies over time", "No replies yet")
    by_day = OrderedDict()
    for ts, att in sorted(rows):
        day = ts[:10]
        by_day.setdefault(day, [0, 0])
        by_day[day][0 if att else 1] += 1
    days, yes, no = list(by_day), [], []
    cy = cn = 0
    for d in days:
        cy += by_day[d][0]
        cn += by_day[d][1]
        yes.append(cy)
        no.append(cn)
    fig = go.Figure()
    fig.add_scatter(x=days, y=yes, name="Coming", mode="lines+markers",
                    line=dict(color=COMING, width=2, shape="hv"), marker=dict(size=8))
    fig.add_scatter(x=days, y=no, name="Not coming", mode="lines+markers",
                    line=dict(color=NOT_COMING, width=2, shape="hv"), marker=dict(size=8))
    fig.update_layout(hovermode="x unified")
    fig.update_yaxes(title_text="Invitations", rangemode="tozero")
    return _html(fig, "Replies over time")


def registry(items, received, pledged):
    """Per item: received (you confirmed) + pledged (guest said they gave)."""
    if not items:
        return _empty("Registry", "No registry items")
    titles = [i["label"] for i in items]
    rec = [received.get(i["id"], 0) for i in items]
    pen = [pledged.get(i["id"], 0) for i in items]
    fig = go.Figure()
    fig.add_bar(y=titles, x=rec, name="Received (you confirmed)", orientation="h",
                marker=dict(color=COMING, line=dict(color=PAPER, width=2)),
                hovertemplate="%{y}<br>Received: $%{x:,.0f}<extra></extra>")
    fig.add_bar(y=titles, x=pen, name="Pledged (not confirmed yet)", orientation="h",
                marker=dict(color=PLEDGED, line=dict(color=PAPER, width=2)),
                hovertemplate="%{y}<br>Pledged: $%{x:,.0f}<extra></extra>")
    goals = [i.get("goal") or 0 for i in items]
    if any(goals):
        fig.add_scatter(y=titles, x=goals, name="Goal", mode="markers",
                        marker=dict(symbol="line-ns", size=22, line=dict(width=2, color=TEXT)),
                        hovertemplate="%{y}<br>Goal: $%{x:,.0f}<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(tickprefix="$", rangemode="tozero")
    return _html(fig, "Registry", height=120 + 50 * len(items))
