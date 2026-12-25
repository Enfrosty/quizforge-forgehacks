# Devpost Submission — QuizForge

**Title:** QuizForge
**Tagline:** Paste study notes, get a summary, flashcards and a quiz — 100% offline, no API key, notes never leave your device.
**Track:** AI + Education
**Built by:** Kenny Helim (solo), student & indie creator, Jakarta, Indonesia
**Built during:** ForgeHacks December 2026 (Dec 20–27, 2026)
**Repo:** (public GitHub URL to be added by Kenny)
**Demo video:** (public video URL to be added by Kenny, ≤3 min)

## Inspiration

Students reread notes passively because making practice questions takes too long. Cloud AI study tools need accounts, subscriptions, and uploading private notes — a real barrier for students on limited data plans or school devices, including many students in Indonesia. I wanted a study tool that costs $0 forever, works offline, and keeps notes private by design.

## What it does

Paste lecture or reading notes (English or Indonesian) and QuizForge instantly produces:

- an extractive summary of the most informative sentences,
- key terms including multi-word concepts like "carbon dioxide",
- cloze flashcards (key term blanked out of a real sentence from your notes),
- a multiple-choice quiz with distractors drawn from your other key terms.

It runs as a CLI (text / JSON / HTML output) and as a simple local web UI.

## How I built it

Pure Python 3 standard library — zero dependencies, zero API keys. I implemented TF-IDF vectorization from scratch, centroid-based extractive summarization with lead bias and redundancy control, n-gram key-term extraction, and cloze/MCQ generation with deterministic seeding. The web UI uses `http.server` bound to localhost only. A bilingual English/Indonesian stopword list makes it work on Indonesian class notes too. 9 unit tests cover summarization, key terms, flashcards, quiz correctness, determinism, JSON output, and Indonesian input.

## Challenges

- Making TF-IDF summarization pick genuinely informative sentences instead of just long ones — solved with centroid overlap scoring, length penalties, and near-duplicate suppression.
- Generating plausible quiz distractors without an LLM — solved by drawing them from the notes' own key terms, so every option is on-topic.
- Keeping it dependency-free so any student laptop can run it with just Python.

## Accomplishments

- A complete working tool — engine, CLI, web UI, tests, sample data, screenshots, demo video — built solo during the event.
- Truly offline and private: no network calls anywhere in the codebase.
- Works on Indonesian notes, not just English.

## What I learned

Classic NLP (TF-IDF, extractive summarization) still solves real education problems when the constraints are cost, privacy, and connectivity. Designing for "no API key" forced simpler, more robust choices than reaching for a hosted LLM.

## What's next

- Spaced-repetition scheduling (SM-2) for the flashcards
- PDF/DOCX note import
- Anki export
- Optional local-LLM question rewriting for users who run one

## Honest limitations

Cloze questions only (no free-form reasoning questions), extractive rather than abstractive summary, best on paragraph-style notes. These trade-offs are deliberate for offline/$0/private operation and are documented in the README.
