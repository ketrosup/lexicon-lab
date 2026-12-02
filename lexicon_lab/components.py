"""HTML building blocks for the Streamlit UI. Every function returns an HTML string."""

from __future__ import annotations

import html

from .sentiment import Token


def esc(value: object) -> str:
    return html.escape(str(value))


def kpi(label: str, value: object, color: str, sub: str = "") -> str:
    sub_html = f'<div class="k-sub">{esc(sub)}</div>' if sub else ""
    return (
        f'<div class="glass kpi"><div class="k-label">{esc(label)}</div>'
        f'<div class="k-value {color}">{esc(value)}</div>{sub_html}</div>'
    )


def chip(text: str, kind: str) -> str:
    return f'<span class="chip chip-{kind}">{esc(text)}</span>'


def pills(items: list[str], cls: str = "pill") -> str:
    if not items:
        return f'<span class="{cls}">none</span>'
    return "".join(f'<span class="{cls}">{esc(item)}</span>' for item in items)


def score_bar(compound: float) -> str:
    """A marker on a -1 to +1 scale."""
    pct = (compound + 1) / 2 * 100
    return (
        f'<div class="scorebar"><div class="dot" style="left:{pct:.1f}%"></div></div>'
        '<div class="scorebar-ends"><span>−1 negative</span><span>0</span><span>+1 positive</span></div>'
    )


def risk_bar(points: int, max_points: int = 10) -> str:
    pct = min(points / max_points, 1) * 100
    return f'<div class="risk"><div class="fill" style="width:{pct:.0f}%"></div></div>'


def distribution_bar(positive: int, neutral: int, negative: int) -> str:
    """A stacked strip showing the mix of positive, neutral and negative results."""
    total = positive + neutral + negative or 1
    p, n = positive / total * 100, neutral / total * 100
    m = 100 - p - n
    return (
        '<div class="glass" style="margin-top:1rem">'
        '<div class="k-label" style="font-size:.74rem;color:#94a3b8;font-weight:600;letter-spacing:.1em">MIX</div>'
        '<div class="dist">'
        f'<div style="width:{p:.1f}%;background:var(--green)"></div>'
        f'<div style="width:{n:.1f}%;background:var(--slate)"></div>'
        f'<div style="width:{m:.1f}%;background:var(--red)"></div></div>'
        '<div class="legend">'
        f'<span><span class="dot-legend" style="background:var(--green)"></span>positive {positive}</span>'
        f'<span><span class="dot-legend" style="background:var(--slate)"></span>neutral {neutral}</span>'
        f'<span><span class="dot-legend" style="background:var(--red)"></span>negative {negative}</span>'
        '</div></div>'
    )


def highlight(tokens: list[Token]) -> str:
    """Colour the words of a sentence: green/red by valence, amber for negations."""
    parts = []
    for token in tokens:
        if token.kind == "space":
            parts.append(esc(token.text))
        elif token.kind in ("positive", "negative"):
            css = "hl-pos" if token.kind == "positive" else "hl-neg"
            parts.append(f'<span class="{css}" title="valence {token.valence:+.1f}">{esc(token.text)}</span>')
        elif token.kind == "negation":
            parts.append(f'<span class="hl-flip" title="negation">{esc(token.text)}</span>')
        else:
            parts.append(esc(token.text))
    return "".join(parts)


def empty_state(icon: str, message: str) -> str:
    return f'<div class="empty"><div class="icon">{icon}</div><div>{esc(message)}</div></div>'
