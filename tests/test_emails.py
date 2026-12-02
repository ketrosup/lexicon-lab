from lexicon_lab.emails import analyse_email, parse_emails, scam_check

SCAM = (
    "From: security@bank-alerts.example\n"
    "Reply-To: helpdesk@mail-recover.example\n"
    "Subject: URGENT\n"
    "Dear customer, act now within 24 hours. Enter your password."
)
LEGIT = "From: friend@example.org\nSubject: Lunch\nHi, are we still on for lunch on Friday?"


def test_parse_splits_on_separator_lines():
    assert len(parse_emails("first\n---\nsecond\n---\nthird")) == 3


def test_parse_ignores_empty_blocks():
    assert parse_emails("first\n---\n\n---\n") == ["first"]


def test_scam_is_flagged_as_likely():
    assert scam_check(SCAM).verdict == "likely scam"


def test_reply_to_mismatch_is_flagged():
    assert any("Reply-To" in flag for flag in scam_check(SCAM).flags)


def test_ordinary_email_has_no_red_flags():
    assert scam_check(LEGIT).verdict == "no red flags"


def test_analyse_email_reads_subject_and_sender():
    result = analyse_email(LEGIT)
    assert result.subject == "Lunch"
    assert result.sender == "friend@example.org"
