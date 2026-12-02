"""Command-line tool: screen the emails in a text file for scam signals and save a report.

Emails are separated by a line containing only '---'.

Usage:
    python check_emails.py                       # uses data/emails.txt
    python check_emails.py path/to/emails.txt    # uses your file
"""

from __future__ import annotations

import argparse
from pathlib import Path

from lexicon_lab.emails import analyse_email, parse_emails
from lexicon_lab.reports import format_email_report

PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT = PROJECT_DIR / "data" / "emails.txt"
DEFAULT_OUTPUT = PROJECT_DIR / "outputs" / "email_results.txt"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Screen emails for scam signals.")
    parser.add_argument("input", nargs="?", type=Path, default=DEFAULT_INPUT, help="text file of emails")
    parser.add_argument("-o", "--output", type=Path, default=DEFAULT_OUTPUT, help="where to save the report")
    args = parser.parse_args(argv)

    emails = parse_emails(args.input.read_text(encoding="utf-8"))
    results = [analyse_email(e) for e in emails]

    report = format_email_report(results)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(report)
    print(f"Saved report to {args.output}")


if __name__ == "__main__":
    main()
