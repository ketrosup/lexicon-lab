"""Plain-text and record formats for sentence and email results."""

from __future__ import annotations

from .emails import EmailResult
from .sentiment import SentenceResult


def format_hits(hits: list[tuple[str, float]]) -> str:
    return ", ".join(f"{word} ({value:+.1f})" for word, value in hits) or "none"


def sentence_records(results: list[SentenceResult]) -> list[dict]:
    """Rows for tables and CSV export."""
    return [
        {
            "Sentence": r.text,
            "Compound": r.compound,
            "Label": r.tone,
            "Positive": r.pos,
            "Neutral": r.neu,
            "Negative": r.neg,
            "Lexicon hits": format_hits(r.hits),
            "Rules applied": "; ".join(r.rules) or "none",
        }
        for r in results
    ]


def email_records(results: list[EmailResult]) -> list[dict]:
    """Rows for tables and CSV export."""
    return [
        {
            "Subject": r.subject,
            "From": r.sender,
            "Tone": r.tone,
            "Compound": r.compound,
            "Verdict": r.verdict,
            "Scam score": r.points,
            "Flags": "; ".join(r.flags) or "none",
        }
        for r in results
    ]


def _table(headers: tuple[str, ...], rows: list[tuple]) -> str:
    cells = [[str(c) for c in row] for row in rows]
    widths = [max([len(h)] + [len(row[i]) for row in cells]) for i, h in enumerate(headers)]

    def fmt(values) -> str:
        return " | ".join(str(v).ljust(w) for v, w in zip(values, widths))

    lines = [fmt(headers), "-+-".join("-" * w for w in widths)]
    lines += [fmt(row) for row in cells]
    return "\n".join(lines)


def format_sentence_report(results: list[SentenceResult]) -> str:
    if not results:
        return "No sentences found.\n"

    headers = ("#", "Sentence", "Compound", "Label", "Pos", "Neu", "Neg")
    rows = [(i, r.text, f"{r.compound:+.3f}", r.tone, r.pos, r.neu, r.neg) for i, r in enumerate(results, 1)]

    lines = ["SUMMARY", _table(headers, rows), "", "DETAIL"]
    for i, r in enumerate(results, 1):
        lines += [
            "",
            f"[{i}] {r.text}",
            f"    Compound: {r.compound:+.3f} -> {r.tone}",
            f"    Lexicon hits: {format_hits(r.hits)}",
            f"    Rules applied: {'; '.join(r.rules) or 'none'}",
        ]

    compounds = [r.compound for r in results]
    most_pos = max(results, key=lambda r: r.compound)
    most_neg = min(results, key=lambda r: r.compound)
    no_hits = [str(i) for i, r in enumerate(results, 1) if not r.hits]
    lines += [
        "",
        "STATISTICS",
        f"    Sentences analysed: {len(results)}",
        f"    Positive / Negative / Neutral: "
        f"{sum(r.tone == 'positive' for r in results)} / "
        f"{sum(r.tone == 'negative' for r in results)} / "
        f"{sum(r.tone == 'neutral' for r in results)}",
        f"    Mean compound: {sum(compounds) / len(compounds):+.3f}",
        f"    Most positive: {most_pos.compound:+.3f}  ({most_pos.text})",
        f"    Most negative: {most_neg.compound:+.3f}  ({most_neg.text})",
        f"    Sentences with no lexicon hits: {', '.join(no_hits) or 'none'}",
    ]
    return "\n".join(lines) + "\n"


def format_email_report(results: list[EmailResult]) -> str:
    if not results:
        return "No emails found.\n"

    lines = [
        "EMAIL CHECK REPORT",
        "Scam signals are rule-based indicators, not proof. Verify senders independently.",
        "",
    ]
    for i, r in enumerate(results, 1):
        lines += [
            f"[{i}] Subject: {r.subject}",
            f"    From: {r.sender}",
            f"    Tone: {r.tone} (compound {r.compound:+.3f})",
            f"    Verdict: {r.verdict} (scam score {r.points})",
            f"    Flags: {'; '.join(r.flags) or 'none'}",
            "",
        ]

    lines.append("SUMMARY")
    for verdict in ("likely scam", "suspicious", "no red flags"):
        lines.append(f"    {verdict}: {sum(r.verdict == verdict for r in results)}")
    lines.append(f"    Emails checked: {len(results)}")
    return "\n".join(lines) + "\n"
