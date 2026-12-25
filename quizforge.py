#!/usr/bin/env python3
"""QuizForge — offline AI study assistant.

Paste study notes, get back:
  * an extractive summary (TF-IDF sentence ranking),
  * key terms (TF-IDF unigrams + bigrams),
  * cloze flashcards (key term blanked out of its sentence),
  * a multiple-choice quiz (distractors drawn from other key terms).

Pure Python standard library. No API key, no network, no account.
Works on English and Indonesian notes (bilingual stopword list).

Built solo during ForgeHacks December 2026 (Dec 20-27, 2026).
MIT License.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import random
import re
import sys
from collections import Counter
from dataclasses import dataclass, field

__version__ = "1.0.0"

STOPWORDS = set("""
a an the and or but if then else when while of at by for with about against
between into through during before after above below to from up down in out
on off over under again further once here there all any both each few more
most other some such no nor not only own same so than too very can will just
should now is are was were be been being have has had having do does did
use uses used using make makes made take takes get gets also one two first
doing would could shall may might must i you he she it we they me him her us
them my your his its our their this that these those am as
yang dan di ke dari untuk dengan adalah ini itu pada tidak akan juga atau
dalam sebagai oleh karena telah dapat lebih sangat ada mereka kita saya kamu
dia ia kami anda tersebut antara sudah belum hanya jika maka namun tetapi
serta agar supaya ketika saat setelah sebelum tentang seperti menjadi
dilakukan menggunakan berdasarkan terhadap melalui hingga sampai sejak
""".split())

WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ\-']+")
SENT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'“])")


def tokenize(text: str) -> list[str]:
    return [w.lower().strip("-'") for w in WORD_RE.findall(text)]


def content_words(text: str) -> list[str]:
    return [w for w in tokenize(text) if w not in STOPWORDS and len(w) > 2]


def split_sentences(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", text.strip())
    if not flat:
        return []
    parts = [s.strip() for s in SENT_RE.split(flat) if s.strip()]
    # Keep very short fragments merged with the previous sentence.
    merged: list[str] = []
    for p in parts:
        if merged and len(p.split()) < 4:
            merged[-1] = merged[-1] + " " + p
        else:
            merged.append(p)
    return merged


@dataclass
class Analysis:
    sentences: list[str]
    summary: list[str]
    key_terms: list[tuple[str, float]]
    flashcards: list[dict] = field(default_factory=list)
    quiz: list[dict] = field(default_factory=list)


def _tfidf(sentences: list[str]) -> list[Counter]:
    """Per-sentence TF-IDF vectors over content words."""
    docs = [content_words(s) for s in sentences]
    n = max(len(docs), 1)
    df: Counter = Counter()
    for d in docs:
        df.update(set(d))
    vectors: list[Counter] = []
    for d in docs:
        tf = Counter(d)
        vec = Counter()
        for term, count in tf.items():
            idf = math.log((n + 1) / (df[term] + 1)) + 1.0
            vec[term] = (count / max(len(d), 1)) * idf
        vectors.append(vec)
    return vectors


def summarize(sentences: list[str], k: int = 5) -> list[str]:
    if len(sentences) <= k:
        return list(sentences)
    vectors = _tfidf(sentences)
    centroid: Counter = Counter()
    for v in vectors:
        centroid.update(v)
    scores = []
    for i, v in enumerate(vectors):
        # Cosine-ish overlap with centroid + small lead bias (first
        # sentences of notes usually frame the topic).
        overlap = sum(v[t] * centroid[t] for t in v)
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        lead_bias = 1.0 + 0.15 / (i + 1)
        length_penalty = 1.0 if 6 <= len(sentences[i].split()) <= 40 else 0.7
        scores.append((overlap / norm) * lead_bias * length_penalty)
    ranked = sorted(range(len(sentences)), key=lambda i: -scores[i])
    # Greedy pick with redundancy control: skip near-duplicates.
    chosen: list[int] = []
    chosen_words: list[set] = []
    for i in ranked:
        words = set(content_words(sentences[i]))
        if any(len(words & cw) / max(len(words | cw), 1) > 0.6
               for cw in chosen_words):
            continue
        chosen.append(i)
        chosen_words.append(words)
        if len(chosen) >= k:
            break
    return [sentences[i] for i in sorted(chosen)]


def key_terms(text: str, sentences: list[str], k: int = 12) -> list[tuple[str, float]]:
    vectors = _tfidf(sentences) if sentences else []
    scores: Counter = Counter()
    for v in vectors:
        scores.update(v)
    # Bigrams from the raw text, scored by summed unigram score + bonus.
    words = content_words(text)
    bigram_counts = Counter(zip(words, words[1:]))
    for (a, b), c in bigram_counts.items():
        if c >= 2:
            scores[f"{a} {b}"] = (scores.get(a, 0) + scores.get(b, 0)) * 0.9
    return scores.most_common(k)


def _blank(sentence: str, term: str) -> str | None:
    pattern = re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE)
    if not pattern.search(sentence):
        return None
    return pattern.sub("_____", sentence, count=1)


def make_flashcards(sentences: list[str], terms: list[str],
                    k: int = 10) -> list[dict]:
    cards, used = [], set()
    for term in terms:
        if len(cards) >= k:
            break
        for s in sentences:
            if s in used:
                continue
            front = _blank(s, term)
            if front:
                cards.append({"front": front, "back": term,
                              "source_sentence": s})
                used.add(s)
                break
    return cards


def make_quiz(sentences: list[str], terms: list[str], k: int = 8,
              seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    questions, used = [], set()
    for term in terms:
        if len(questions) >= k:
            break
        distractors = [t for t in terms if t != term]
        if len(distractors) < 3:
            break
        for s in sentences:
            if s in used:
                continue
            stem = _blank(s, term)
            if stem:
                options = rng.sample(distractors, 3) + [term]
                rng.shuffle(options)
                questions.append({
                    "question": f"Fill in the blank: {stem}",
                    "options": options,
                    "answer": term,
                    "answer_index": options.index(term),
                })
                used.add(s)
                break
    return questions


def analyze(text: str, summary_sentences: int = 5, terms: int = 12,
            cards: int = 10, questions: int = 8, seed: int = 42) -> Analysis:
    sentences = split_sentences(text)
    if not sentences:
        raise ValueError("No readable sentences found. Paste longer notes.")
    kt = key_terms(text, sentences, k=terms)
    term_names = [t for t, _ in kt]
    return Analysis(
        sentences=sentences,
        summary=summarize(sentences, k=summary_sentences),
        key_terms=kt,
        flashcards=make_flashcards(sentences, term_names, k=cards),
        quiz=make_quiz(sentences, term_names, k=questions, seed=seed),
    )


def to_dict(a: Analysis) -> dict:
    return {
        "sentence_count": len(a.sentences),
        "summary": a.summary,
        "key_terms": [{"term": t, "score": round(s, 4)}
                      for t, s in a.key_terms],
        "flashcards": a.flashcards,
        "quiz": a.quiz,
    }


def to_text(a: Analysis) -> str:
    lines = ["=== SUMMARY ==="]
    lines += [f"• {s}" for s in a.summary]
    lines += ["", "=== KEY TERMS ===",
              ", ".join(t for t, _ in a.key_terms), "",
              "=== FLASHCARDS ==="]
    for i, c in enumerate(a.flashcards, 1):
        lines.append(f"{i}. {c['front']}\n   → {c['back']}")
    lines += ["", "=== QUIZ ==="]
    for i, q in enumerate(a.quiz, 1):
        lines.append(f"{i}. {q['question']}")
        for j, opt in enumerate(q["options"]):
            lines.append(f"   {'ABCD'[j]}. {opt}")
        lines.append(f"   Answer: {'ABCD'[q['answer_index']]}. {q['answer']}")
    return "\n".join(lines)


def to_html(a: Analysis) -> str:
    e = html.escape
    parts = ["<h2>Summary</h2><ul>"]
    parts += [f"<li>{e(s)}</li>" for s in a.summary]
    parts.append("</ul><h2>Key terms</h2><p>" +
                 ", ".join(e(t) for t, _ in a.key_terms) + "</p>")
    parts.append("<h2>Flashcards</h2>")
    for c in a.flashcards:
        parts.append(f"<div class='card'><p>{e(c['front'])}</p>"
                     f"<details><summary>Reveal</summary>"
                     f"<strong>{e(c['back'])}</strong></details></div>")
    parts.append("<h2>Quiz</h2>")
    for i, q in enumerate(a.quiz, 1):
        opts = "".join(f"<li>{e(o)}</li>" for o in q["options"])
        parts.append(f"<div class='card'><p><strong>{i}.</strong> "
                     f"{e(q['question'])}</p><ol type='A'>{opts}</ol>"
                     f"<details><summary>Answer</summary>"
                     f"<strong>{'ABCD'[q['answer_index']]}. "
                     f"{e(q['answer'])}</strong></details></div>")
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="quizforge",
        description="Offline AI study assistant: notes → summary, "
                    "key terms, flashcards, quiz.")
    p.add_argument("--version", action="version",
                   version=f"quizforge {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("analyze", help="Analyze notes text/file")
    pa.add_argument("--file", help="Path to a .txt/.md notes file")
    pa.add_argument("--text", help="Notes text directly")
    pa.add_argument("--format", choices=["text", "json", "html"],
                    default="text")
    pa.add_argument("--summary-sentences", type=int, default=5)
    pa.add_argument("--questions", type=int, default=8)
    pa.add_argument("--seed", type=int, default=42)

    ps = sub.add_parser("serve", help="Run the local web UI")
    ps.add_argument("--port", type=int, default=8765)

    args = p.parse_args(argv)
    if args.cmd == "serve":
        from server import serve
        return serve(args.port)

    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            text = fh.read()
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()
    try:
        result = analyze(text, summary_sentences=args.summary_sentences,
                         questions=args.questions, seed=args.seed)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(to_dict(result), indent=2, ensure_ascii=False))
    elif args.format == "html":
        print(to_html(result))
    else:
        print(to_text(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
