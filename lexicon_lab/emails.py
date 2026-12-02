"""Rule-based scam screening for emails. Indicators only, not proof of fraud."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .sentiment import analyzer, tone_label

LIKELY_SCAM_SCORE = 4
SUSPICIOUS_SCORE = 2
EMAIL_SEPARATOR = re.compile(r"^\s*---\s*$", re.MULTILINE)


@dataclass(frozen=True)
class Rule:
    description: str
    pattern: str
    points: int


RULES: tuple[Rule, ...] = (
    Rule("urgency / deadline pressure",
         r"\b(urgent|immediately|act now|within 24 hours|within \d+ hours|expires? (today|soon)|last chance|final notice)\b", 2),
    Rule("account threat or suspension",
         r"\b(suspend(ed)?|locked|deactivat\w*|terminat\w*|unauthori[sz]ed (access|activity|login))\b", 2),
    Rule("requests for money or gift cards",
         r"\b(gift cards?|wire transfer|western union|bitcoin|crypto|processing fee|send (us |me )?\$?\d+)\b", 3),
    Rule("requests for credentials or codes",
         r"\b(password|pin number|one[- ]time (code|password)|otp|verify your (account|identity|details)|bank details|card number|cvv)\b", 3),
    Rule("prize, inheritance or lottery bait",
         r"\b(you (have )?won|lottery|jackpot|inheritance|claim your (prize|reward|funds))\b", 3),
    Rule("generic greeting",
         r"\b(dear (customer|user|client|sir|madam)|dear beneficiary)\b", 1),
    Rule("suspicious link wording",
         r"\b(click (here|the link|below)|update your (details|information)|login here)\b", 1),
)

_COMPILED_RULES = tuple((r.description, re.compile(r.pattern, re.IGNORECASE), r.points) for r in RULES)


@dataclass
class ScamResult:
    verdict: str
    points: int
    flags: list[str] = field(default_factory=list)


@dataclass
class EmailResult:
    subject: str
    sender: str
    compound: float
    tone: str
    verdict: str
    points: int
    flags: list[str] = field(default_factory=list)


def parse_emails(text: str) -> list[str]:
    """Split a file into emails. Emails are separated by a line containing only '---'."""
    blocks = EMAIL_SEPARATOR.split(text)
    return [block.strip() for block in blocks if block.strip()]


def header_value(email: str, name: str) -> str | None:
    """Return the value of a header such as From or Subject, or None if it is missing."""
    match = re.search(rf"^{re.escape(name)}:\s*(.+)$", email, re.MULTILINE | re.IGNORECASE)
    return match.group(1).strip() if match else None


def domain_of(address: str | None) -> str | None:
    if not address:
        return None
    match = re.search(r"@([\w.-]+)", address)
    return match.group(1).lower() if match else None


def verdict_for(points: int) -> str:
    if points >= LIKELY_SCAM_SCORE:
        return "likely scam"
    if points >= SUSPICIOUS_SCORE:
        return "suspicious"
    return "no red flags"


def scam_check(email: str) -> ScamResult:
    """Add up rule-based scam points for one email."""
    body = email.lower()
    points = 0
    flags: list[str] = []

    for description, pattern, weight in _COMPILED_RULES:
        if pattern.search(body):
            points += weight
            flags.append(description)

    sender = domain_of(header_value(email, "From"))
    reply_to = domain_of(header_value(email, "Reply-To"))
    if sender and reply_to and sender != reply_to:
        points += 3
        flags.append(f"Reply-To domain ({reply_to}) differs from From domain ({sender})")

    if re.search(r"https?://\d{1,3}(\.\d{1,3}){3}", body):
        points += 3
        flags.append("link points to a raw IP address")
    elif "http://" in body:
        points += 1
        flags.append("link uses plain http")

    return ScamResult(verdict=verdict_for(points), points=points, flags=flags)


def analyse_email(email: str) -> EmailResult:
    """Combine the tone score and the scam check for one email."""
    compound = round(analyzer.polarity_scores(email)["compound"], 3)
    scam = scam_check(email)
    return EmailResult(
        subject=header_value(email, "Subject") or "(no subject)",
        sender=header_value(email, "From") or "—",
        compound=compound,
        tone=tone_label(compound),
        verdict=scam.verdict,
        points=scam.points,
        flags=scam.flags,
    )
