"""Command-line tool: score every sentence in a text file and save a report.

Usage:
    python analyze_sentences.py                      # uses data/sentences.txt
    python analyze_sentences.py path/to/file.txt     # uses your file
"""

from __future__ import annotations

import argparse
from pathlib import Path

from lexicon_lab.reports import format_sentence_report
from lexicon_lab.sentiment import score_sentence

PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT = PROJECT_DIR / "data" / "sentences.txt"
DEFAULT_OUTPUT = PROJECT_DIR / "outputs" / "sentence_results.txt"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Score each sentence in a text file (one per line).")
    parser.add_argument("input", nargs="?", type=Path, default=DEFAULT_INPUT, help="text file to analyse")
    parser.add_argument("-o", "--output", type=Path, default=DEFAULT_OUTPUT, help="where to save the report")
    args = parser.parse_args(argv)

    lines = args.input.read_text(encoding="utf-8").splitlines()
    results = [score_sentence(line.strip()) for line in lines if line.strip()]

    report = format_sentence_report(results)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(report)
    print(f"Saved report to {args.output}")


if __name__ == "__main__":
    main()
