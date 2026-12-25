# 🔨 QuizForge

**Paste study notes → summary, key terms, flashcards, and a quiz. 100% offline, no API key, no account.**

Built solo during **ForgeHacks December 2026** (Dec 20–27, 2026) for the **AI + Education** track, by Kenny Helim, a student and indie creator in Jakarta, Indonesia.

## The problem

Students reread notes passively because turning notes into practice questions takes time they don't have. Cloud AI study tools need accounts, subscriptions, and uploading private notes — a real barrier for students with limited data plans or school devices. QuizForge runs entirely on your own machine: notes never leave the device, and it works with zero internet after download.

## Who it's for

- Students revising lecture/reading notes (English **and** Indonesian notes supported)
- Teachers who want a quick draft quiz from a handout
- Anyone studying on a low-end laptop or offline

## What it does

1. **Extractive summary** — TF-IDF sentence ranking with centroid overlap, lead bias, and redundancy control picks the most informative sentences.
2. **Key terms** — TF-IDF unigrams + frequent bigrams (e.g. "carbon dioxide", "chemical energy").
3. **Cloze flashcards** — each key term is blanked out of a real sentence from your notes.
4. **Multiple-choice quiz** — same cloze stems, with distractors drawn from your other key terms, deterministic with a seed.

## AI approach (honest)

QuizForge uses classic NLP — TF-IDF vectorization, centroid-based extractive summarization, and n-gram term extraction — implemented from scratch in pure Python standard library. There is **no LLM and no API call**: that's a deliberate design choice for privacy, cost ($0 forever), and offline use, at the trade-off that questions are cloze-style rather than free-form. See Limitations.

## How to run

Requires Python 3.10+. No dependencies to install.

```bash
# CLI
python3 quizforge.py analyze --file examples/sample_notes.txt
python3 quizforge.py analyze --file examples/sample_notes.txt --format json
cat my_notes.txt | python3 quizforge.py analyze

# Web UI (local only)
python3 quizforge.py serve --port 8765
# open http://127.0.0.1:8765
```

## Tests

```bash
python3 -m unittest discover -s tests -v
# Ran 9 tests — OK
```

## Project structure

```
quizforge.py            core NLP engine + CLI
server.py               stdlib http.server web UI
tests/test_quizforge.py 9 unit tests
examples/               sample notes + sample text/JSON output
assets/                 screenshots + demo video
DEVPOST_SUBMISSION.md   Devpost submission text
```

## What was built during the event

Everything in this repo was designed and written during the ForgeHacks period (Dec 20–27, 2026): the TF-IDF summarizer, bilingual (EN/ID) stopword handling, key-term/bigram extraction, cloze flashcard and MCQ generators, CLI (text/JSON/HTML output), local web UI, unit tests, sample data, screenshots, and demo video.

## Limitations (honest)

- Cloze questions only — no free-form or reasoning questions (no LLM by design).
- Summary is extractive: it selects your sentences, it does not rewrite them.
- Works best on paragraph-style notes; tables, code, and formulas are not parsed specially.
- Distractors come from the same notes, so quiz difficulty is modest.
- Sentence splitting is heuristic; abbreviations may occasionally split early.

## Next steps

- Spaced-repetition scheduling (SM-2) for flashcards
- PDF/DOCX import
- Optional local-LLM question rewriting for users who have one
- Export to Anki (.apkg / CSV)

## License

MIT — see [LICENSE](LICENSE).
