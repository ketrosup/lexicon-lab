"""Sentence-level sentiment scoring: VADER's rules with a custom lexicon."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from vaderSentiment.vaderSentiment import BOOSTER_DICT, NEGATE, SentimentIntensityAnalyzer

PUNCTUATION = ".,!?;:\"'()[]{}"
POSITIVE_THRESHOLD = 0.05
NEGATIVE_THRESHOLD = -0.05

# Your own words. Entries here override VADER's value for the same key.
CUSTOM_LEXICON: dict[str, float] = {}


def build_analyzer(custom_lexicon: dict[str, float] | None = None) -> SentimentIntensityAnalyzer:
    """Return a VADER analyzer whose lexicon includes the custom words."""
    analyzer = SentimentIntensityAnalyzer()
    analyzer.lexicon.update(CUSTOM_LEXICON if custom_lexicon is None else custom_lexicon)
    return analyzer


analyzer = build_analyzer()


@dataclass(frozen=True)
class Token:
    """One piece of a sentence. `kind` is "positive", "negative", "negation", "plain" or "space"."""

    text: str
    kind: str
    valence: float | None = None
    key: str | None = None


@dataclass
class SentenceResult:
    text: str
    compound: float
    pos: float
    neu: float
    neg: float
    tone: str
    hits: list[tuple[str, float]] = field(default_factory=list)
    rules: list[str] = field(default_factory=list)
    tokens: list[Token] = field(default_factory=list)


def tone_label(compound: float) -> str:
    """Map a compound score to positive, negative or neutral."""
    if compound >= POSITIVE_THRESHOLD:
        return "positive"
    if compound <= NEGATIVE_THRESHOLD:
        return "negative"
    return "neutral"


def lookup(token: str, lexicon: dict[str, float]) -> str | None:
    """Find a token in the lexicon, trying it as-is first and then without punctuation."""
    low = token.lower()
    if low in lexicon:
        return low
    stripped = low.strip(PUNCTUATION)
    if stripped in lexicon:
        return stripped
    return None


def tokenize(text: str, engine: SentimentIntensityAnalyzer | None = None) -> list[Token]:
    """Split text into tokens, keeping whitespace, and classify each token."""
    lexicon = (engine or analyzer).lexicon
    tokens: list[Token] = []
    for chunk in re.split(r"(\s+)", text):
        if not chunk:
            continue
        if chunk.isspace():
            tokens.append(Token(chunk, "space"))
            continue
        key = lookup(chunk, lexicon)
        if key is not None:
            value = lexicon[key]
            kind = "positive" if value > 0 else "negative"
            tokens.append(Token(chunk, kind, valence=value, key=key))
        elif chunk.lower().strip(PUNCTUATION) in NEGATE or chunk.lower().endswith("n't"):
            tokens.append(Token(chunk, "negation"))
        else:
            tokens.append(Token(chunk, "plain"))
    return tokens


def detect_rules(text: str) -> list[str]:
    """Describe the VADER rules present in the sentence. This is for the report; the score comes from VADER."""
    words = [w.lower().strip(PUNCTUATION) for w in text.split()]
    raw_words = [w.strip(PUNCTUATION) for w in text.split()]
    rules: list[str] = []

    negations = sorted({w for w in words if w in NEGATE or w.endswith("n't")})
    if negations:
        rules.append(f"negation: {', '.join(negations)}")

    boosters = sorted({w for w in words if w in BOOSTER_DICT})
    if boosters:
        rules.append(f"intensifier: {', '.join(boosters)}")

    caps = [w for w in raw_words if w.isalpha() and len(w) > 1 and w.isupper()]
    if caps:
        rules.append(f"ALL-CAPS emphasis: {', '.join(caps)}")

    if "!" in text:
        rules.append(f"exclamation marks: {text.count('!')}")

    if re.search(r"\bbut\b", text, re.IGNORECASE):
        rules.append("'but' clause (later clause weighted more)")

    return rules


def score_sentence(text: str, engine: SentimentIntensityAnalyzer | None = None) -> SentenceResult:
    """Score one sentence and collect the details needed for reports and highlighting."""
    engine = engine or analyzer
    scores = engine.polarity_scores(text)
    compound = round(scores["compound"], 3)
    tokens = tokenize(text, engine)
    return SentenceResult(
        text=text,
        compound=compound,
        pos=round(scores["pos"], 3),
        neu=round(scores["neu"], 3),
        neg=round(scores["neg"], 3),
        tone=tone_label(compound),
        hits=[(t.key, t.valence) for t in tokens if t.valence is not None],
        rules=detect_rules(text),
        tokens=tokens,
    )
