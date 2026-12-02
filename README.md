# Lexicon Lab

Sentence tone analysis built on VADER's lexicon, plus a rule-based email scam screen. Use it from the command line or as a Streamlit web app.

## Features

- **Tone analysis:** scores each sentence from -1 (very negative) to +1 (very positive). It handles negation, intensifiers, ALL-CAPS, exclamation marks, "but" clauses and emoticons.
- **Custom words:** add your own words and scores in one place.
- **Email scam screen:** flags urgency, credential or money requests, prize bait, mismatched Reply-To addresses and suspicious links.
- **Web app:** both checks on one page, with highlighted words, score bars and CSV downloads.

## Project structure

```
NLP-LexiCon/
├── app.py                  # Streamlit web app (entry point)
├── analyze_sentences.py    # command-line: tone report for a text file
├── check_emails.py         # command-line: scam report for an email file
├── lexicon_lab/            # core package
│   ├── sentiment.py        # VADER scoring, custom lexicon, tokenising, rule detection
│   ├── emails.py           # email parsing and scam rules
│   ├── reports.py          # plain-text reports and CSV records
│   ├── components.py       # HTML building blocks for the UI
│   └── styles.py           # CSS for the web app
├── data/
│   ├── sentences.txt       # sample input: one sentence per line
│   └── emails.txt          # sample input: emails separated by '---'
├── outputs/                # generated reports (created on first run)
├── tests/                  # pytest tests
├── .streamlit/config.toml  # dark theme settings
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.11 or newer
- The packages in `requirements.txt`

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

## Running the web app

```bash
streamlit run app.py
```

Open the address shown in the terminal, usually http://localhost:8501.

- **Tone analysis tab:** type sentences, one per line, or upload a `.txt` file. Press **Analyse tone**.
- **Email scam check tab:** paste emails, or upload a `.txt` file, with emails separated by a line containing only `---`. Press **Scan emails**.
- Download either result as CSV.

## Command-line tools

```bash
python analyze_sentences.py                    # analyses data/sentences.txt
python analyze_sentences.py my_sentences.txt   # analyses your file
python check_emails.py                         # screens data/emails.txt
python check_emails.py my_emails.txt
```

Reports are printed and saved to `outputs/sentence_results.txt` and `outputs/email_results.txt`. Use `-o` to choose a different output file.

## Adding custom words

Open `lexicon_lab/sentiment.py` and add entries to `CUSTOM_LEXICON`:

```python
CUSTOM_LEXICON: dict[str, float] = {
    "awesome": 3.0,
    "meh": -0.5,
}
```

Custom entries override VADER's value for the same word. Valence scores in VADER's lexicon range from -3.9 to +3.4.

## Reading the results

**Tone**

| Compound | Label |
|---|---|
| ≥ 0.05 | positive |
| ≤ -0.05 | negative |
| otherwise | neutral |

**Scam verdict** (score is the sum of matched rule points)

| Score | Verdict |
|---|---|
| ≥ 4 | likely scam |
| 2–3 | suspicious |
| 0–1 | no red flags |

Scam verdicts are indicators, not proof. Confirm a sender through a separate channel, such as the organisation's official website or phone number.

## How scoring works

Tone scores come from VADER's `SentimentIntensityAnalyzer` with the custom lexicon merged in. VADER applies these rules:

- **Negation:** "not", "never", "didn't" and similar words flip the following word.
- **Intensifiers:** "very" and "extremely" increase intensity; "slightly" reduces it.
- **ALL-CAPS and "!":** add emphasis.
- **"but" clauses:** the part after "but" carries more weight.

The report's "Rules applied" column shows which of these were present. It describes the rules; the score itself comes from VADER.

## Deploying

The app runs from `app.py` with the packages in `requirements.txt`, so it works on any host that supports Streamlit.

**Koyeb (example)**
- Builder: buildpack (installs `requirements.txt` automatically)
- Run command: `streamlit run app.py --server.port 8000 --server.address 0.0.0.0`
- Port: 8000

**Streamlit Community Cloud**
- Main file: `app.py`

Pasted emails are processed on the host's servers. Think about privacy before using a public deployment with real emails.

## Testing

```bash
pip install pytest
python -m pytest
```

## Limitations

- Sarcasm, irony and context are not detected.
- Words missing from the lexicon contribute nothing. A sentence with no hits scores 0 and is labelled neutral.
- Misspellings and slang not in the lexicon are missed.
- The lexicon is English only.
- VADER's values were rated on social-media text, so results may differ for reviews, formal writing or survey answers.
- The scam screen uses fixed rules. It produces false positives (for example, a real IT reminder that mentions "password") and misses scams that avoid the listed patterns.

## Troubleshooting

- **Unicode errors on Windows:** set `PYTHONUTF8=1` (Command Prompt: `set PYTHONUTF8=1`; PowerShell: `$env:PYTHONUTF8=1`).
- **`ModuleNotFoundError`:** run `pip install -r requirements.txt` in the active environment.
- **Port already in use:** stop the other server, or run `streamlit run app.py --server.port 8502`.
- **Fonts look like the system default:** the app loads Inter and JetBrains Mono from Google Fonts. Without internet access it uses the fallback font.
