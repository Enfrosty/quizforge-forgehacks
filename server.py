#!/usr/bin/env python3
"""QuizForge local web UI — stdlib http.server only, runs fully offline."""
from __future__ import annotations

import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

from quizforge import analyze, to_html

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QuizForge — notes to quiz, offline</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:860px;margin:2rem auto;
padding:0 1rem;background:#0f1420;color:#e8ecf4}}
h1{{color:#ffb454}} textarea{{width:100%;min-height:220px;border-radius:10px;
padding:1rem;background:#182033;color:#e8ecf4;border:1px solid #2c3a5c}}
button{{background:#ffb454;color:#14100a;border:0;padding:.8rem 1.6rem;
border-radius:10px;font-weight:700;cursor:pointer;margin-top:1rem}}
.card{{background:#182033;border:1px solid #2c3a5c;border-radius:10px;
padding:1rem;margin:.8rem 0}} .err{{color:#ff7b7b}}
small{{color:#93a2c4}}
</style></head><body>
<h1>🔨 QuizForge</h1>
<p>Paste study notes → summary, key terms, flashcards and a quiz.
100% offline, no API key, your notes never leave this device.</p>
<form method="post">
<textarea name="notes" placeholder="Paste your lecture / reading notes here…">{notes}</textarea>
<br><button type="submit">Forge my quiz</button>
</form>
{result}
<p><small>Built solo during ForgeHacks December 2026 · MIT License</small></p>
</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: str) -> None:
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802
        self._send(PAGE.format(notes="", result=""))

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode("utf-8"))
        notes = form.get("notes", [""])[0]
        try:
            result = to_html(analyze(notes))
        except ValueError as exc:
            result = f"<p class='err'>{html.escape(str(exc))}</p>"
        self._send(PAGE.format(notes=html.escape(notes), result=result))

    def log_message(self, *args):  # quiet
        pass


def serve(port: int = 8765) -> int:
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"QuizForge running at http://127.0.0.1:{port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(serve())
