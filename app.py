"""Lexicon Lab: Streamlit front end for sentence tone analysis and email scam screening.

Run locally with:  streamlit run app.py
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from lexicon_lab.components import (
    chip,
    distribution_bar,
    empty_state,
    esc,
    highlight,
    kpi,
    pills,
    risk_bar,
    score_bar,
)
from lexicon_lab.emails import analyse_email, parse_emails
from lexicon_lab.reports import email_records, format_hits, sentence_records
from lexicon_lab.sentiment import score_sentence
from lexicon_lab.styles import CSS

st.set_page_config(page_title="Lexicon Lab", page_icon="🔮", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

VERDICT_CHIP = {"likely scam": "likely", "suspicious": "suspicious", "no red flags": "clean"}


def read_input(uploaded, typed: str) -> str:
    """Use the uploaded file if there is one, otherwise the typed text."""
    if uploaded is not None:
        return uploaded.getvalue().decode("utf-8", errors="replace")
    return typed


def render_hero() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>Lexicon Lab</h1>
            <p>Read the emotional tone of any text, and screen emails for scam signals, in one place.</p>
            <div class="badges">
                <span class="badge">VADER lexicon · ~7.5k words</span>
                <span class="badge">Negation & intensity aware</span>
                <span class="badge">Rule-based scam screening</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("### 🧭 How it works")
        steps = [
            ("1", "<b>Choose a tab</b>: sentences for tone, emails for scam screening."),
            ("2", "<b>Paste or upload</b>. Sentences go one per line; emails are split by a line containing only <code>---</code>."),
            ("3", "<b>Run it</b>. Press the glowing button and read the cards."),
            ("4", "<b>Download</b> the CSV if you want to keep the results."),
        ]
        for num, text in steps:
            st.markdown(
                f'<div class="step-card"><div class="step-num">{num}</div><div class="step-text">{text}</div></div>',
                unsafe_allow_html=True,
            )
        st.markdown("---")
        st.markdown("### 🎚️ Reading the scores")
        st.markdown(
            """
<div class="step-text">
<b>Compound</b> runs from −1 to +1.<br>
<span class="chip chip-positive">positive</span> ≥ 0.05 &nbsp;
<span class="chip chip-negative">negative</span> ≤ −0.05<br><br>
<b>Scam verdict</b><br>
<span class="chip chip-likely">likely scam</span> score ≥ 4 &nbsp;
<span class="chip chip-suspicious">suspicious</span> 2–3<br>
<span class="chip chip-clean">no red flags</span> 0–1
</div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("---")
        st.caption("🔒 Nothing is saved to disk. Scam signals are indicators, not proof. Verify senders independently.")


def render_tone_tab() -> None:
    left, right = st.columns([3, 2], gap="large")
    with left:
        typed = st.text_area(
            "Sentences (one per line)",
            value="I love this product, it works great :)\n"
                  "The service was terrible and the staff were rude.\n"
                  "This is not good at all.\n"
                  "I didn't like the food, but the staff were lovely.",
            height=190,
            key="sent_text",
        )
    with right:
        uploaded = st.file_uploader("…or drop a .txt file", type="txt", key="sent_file")
        run = st.button("✨ Analyse tone", type="primary", key="sent_btn", width="stretch")

    if not run:
        st.markdown(empty_state("🔮", "Your results will appear here. Press “Analyse tone” to begin."), unsafe_allow_html=True)
        return

    sentences = [s.strip() for s in read_input(uploaded, typed).splitlines() if s.strip()]
    if not sentences:
        st.markdown(empty_state("🫥", "No sentences found. Type a few sentences or upload a file."), unsafe_allow_html=True)
        return

    results = [score_sentence(s) for s in sentences]
    n = len(results)
    n_pos = sum(r.tone == "positive" for r in results)
    n_neg = sum(r.tone == "negative" for r in results)
    n_neu = n - n_pos - n_neg
    mean = sum(r.compound for r in results) / n
    mood = "c-green" if mean > 0.05 else ("c-red" if mean < -0.05 else "c-violet")

    st.markdown('<div class="section">Overview</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi("Sentences", n, "c-cyan"), unsafe_allow_html=True)
    c2.markdown(kpi("Positive", n_pos, "c-green", f"{n_pos / n:.0%} of total"), unsafe_allow_html=True)
    c3.markdown(kpi("Negative", n_neg, "c-red", f"{n_neg / n:.0%} of total"), unsafe_allow_html=True)
    c4.markdown(kpi("Mean compound", f"{mean:+.3f}", mood, "overall mood"), unsafe_allow_html=True)
    st.markdown(distribution_bar(n_pos, n_neu, n_neg), unsafe_allow_html=True)

    st.markdown('<div class="section">Sentence breakdown</div>', unsafe_allow_html=True)
    for r in results:
        hits = [f"{word} ({value:+.1f})" for word, value in r.hits]
        st.markdown(
            f'<div class="glass" style="margin-bottom:.9rem">'
            f'<div class="sentence">{highlight(r.tokens)}</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap">'
            f'<div style="flex:1;min-width:260px">{score_bar(r.compound)}</div>'
            f'<div style="text-align:right">{chip(r.tone, r.tone)}'
            f'<div style="font-size:.8rem;color:#94a3b8;margin-top:.3rem">compound {r.compound:+.3f}</div></div>'
            '</div>'
            f'<div style="margin-top:.7rem">{pills(hits, "pill pill-hit")}'
            f'{pills(r.rules, "pill pill-rule") if r.rules else ""}</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    df = pd.DataFrame(sentence_records(results))
    with st.expander("📋 Full data table"):
        st.dataframe(df, width="stretch", hide_index=True)
    st.download_button(
        "⬇️ Download results (CSV)",
        df.to_csv(index=False).encode("utf-8"),
        file_name="sentence_results.csv",
        mime="text/csv",
    )


def render_email_tab() -> None:
    left, right = st.columns([3, 2], gap="large")
    with left:
        typed = st.text_area(
            "Emails (separate with a line containing only ---)",
            value="From: billing@example-shop.com\nSubject: Your order has shipped\n"
                  "Dear customer, your order has shipped and should arrive in 3 to 5 working days.",
            height=220,
            key="mail_text",
        )
    with right:
        uploaded = st.file_uploader("…or drop a .txt file", type="txt", key="mail_file")
        run = st.button("🛡️ Scan emails", type="primary", key="mail_btn", width="stretch")

    if not run:
        st.markdown(empty_state("🛡️", "Scan results will appear here. Press “Scan emails” to begin."), unsafe_allow_html=True)
        return

    emails = parse_emails(read_input(uploaded, typed))
    if not emails:
        st.markdown(empty_state("📭", "No emails found. Paste emails or upload a file."), unsafe_allow_html=True)
        return

    results = [analyse_email(e) for e in emails]
    n = len(results)
    n_likely = sum(r.verdict == "likely scam" for r in results)
    n_sus = sum(r.verdict == "suspicious" for r in results)
    n_clean = n - n_likely - n_sus

    st.markdown('<div class="section">Overview</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi("Emails scanned", n, "c-cyan"), unsafe_allow_html=True)
    c2.markdown(kpi("Likely scam", n_likely, "c-red", "score ≥ 4"), unsafe_allow_html=True)
    c3.markdown(kpi("Suspicious", n_sus, "c-amber", "score 2–3"), unsafe_allow_html=True)
    c4.markdown(kpi("No red flags", n_clean, "c-green", "score 0–1"), unsafe_allow_html=True)

    st.markdown('<div class="section">Email results</div>', unsafe_allow_html=True)
    for r in results:
        st.markdown(
            '<div class="glass" style="margin-bottom:.9rem">'
            '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;flex-wrap:wrap">'
            '<div style="flex:1;min-width:260px">'
            f'<div style="font-size:1.05rem;font-weight:700;color:#f8fafc">{esc(r.subject)}</div>'
            f'<div style="font-size:.82rem;color:#94a3b8;margin-top:.15rem">from {esc(r.sender)}</div></div>'
            f'<div style="text-align:right">{chip(r.verdict, VERDICT_CHIP[r.verdict])}'
            f'<div style="font-size:.8rem;color:#94a3b8;margin-top:.3rem">scam score {r.points}</div></div>'
            '</div>'
            f'{risk_bar(r.points)}'
            '<div style="margin-top:.5rem">'
            f'<span class="pill">tone: {esc(r.tone)} ({r.compound:+.3f})</span>'
            f'{pills(r.flags, "pill pill-rule") if r.flags else ""}</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    df = pd.DataFrame(email_records(results))
    with st.expander("📋 Full data table"):
        st.dataframe(df, width="stretch", hide_index=True)
    st.download_button(
        "⬇️ Download report (CSV)",
        df.to_csv(index=False).encode("utf-8"),
        file_name="email_results.csv",
        mime="text/csv",
    )


def main() -> None:
    render_hero()
    render_sidebar()
    tone_tab, email_tab = st.tabs(["🔮  Tone analysis", "🛡️  Email scam check"])
    with tone_tab:
        render_tone_tab()
    with email_tab:
        render_email_tab()


main()
