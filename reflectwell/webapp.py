"""Offline stdlib web demo for ReflectWell.

Run:  python -m reflectwell demo [--port 8000]

A visitor types what they are going through and receives matched community
resources. If confidence is low the app asks a clarifying question and offers
candidate categories as buttons. Sessions are kept in memory only. No
external CDN, fonts, APIs, or third-party packages are used.
"""

import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

from .engine import ReflectWellEngine

ENGINE = ReflectWellEngine()

PAGE_SHELL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ReflectWell — Resource Navigator</title>
<style>
  :root {{ color-scheme: light; }}
  body {{ font-family: system-ui, -apple-system, sans-serif; margin: 0;
         background: #f4f6f8; color: #1c2733; }}
  main {{ max-width: 760px; margin: 0 auto; padding: 32px 20px 60px; }}
  h1 {{ font-size: 1.6rem; margin-bottom: 4px; }}
  p.sub {{ color: #51606e; margin-top: 0; }}
  .history {{ margin: 24px 0; display: grid; gap: 16px; }}
  .turn {{ display: grid; gap: 8px; }}
  .bubble {{ max-width: 82%; padding: 12px 16px; border-radius: 14px; line-height: 1.45; }}
  .user .bubble {{ justify-self: end; background: #2563a8; color: #fff; }}
  .assistant .bubble {{ justify-self: start; background: #fff; border: 1px solid #dde5ec; }}
  .tag {{ display: inline-block; background: #e7f0fa; color: #2563a8;
         border-radius: 999px; padding: 3px 12px; font-size: 0.85rem; }}
  .bar {{ background: #e4ebf1; border-radius: 999px; height: 8px; margin: 6px 0; }}
  .bar > span {{ display: block; height: 8px; border-radius: 999px; background: #2563a8; }}
  .card {{ background: #fff; border: 1px solid #dde5ec; border-radius: 14px;
          padding: 16px 18px; }}
  .resource {{ border: 1px solid #e4ebf1; border-radius: 10px; padding: 12px 14px; margin: 10px 0; }}
  .options {{ display: grid; gap: 10px; margin-top: 12px; }}
  .options form {{ display: inline; }}
  .choice-btn {{ width: 100%; text-align: left; padding: 12px 14px; font-size: 0.95rem;
           border: 1px solid #c4cfd8; border-radius: 10px; background: #fff;
           cursor: pointer; color: #1c2733; }}
  .choice-btn:hover {{ background: #f0f5fb; border-color: #2563a8; }}
  .choice-btn .desc {{ display: block; color: #51606e; font-size: 0.85rem; margin-top: 2px; }}
  textarea {{ width: 100%; min-height: 80px; padding: 12px; font-size: 1rem;
             border: 1px solid #c4cfd8; border-radius: 10px; box-sizing: border-box; }}
  button.submit {{ margin-top: 12px; padding: 10px 18px; font-size: 1rem; border: 0;
           border-radius: 10px; background: #2563a8; color: #fff; cursor: pointer; }}
  button.submit:hover {{ background: #1d4f87; }}
  .note {{ font-size: 0.85rem; color: #51606e; border-top: 1px solid #e4ebf1;
          margin-top: 16px; padding-top: 12px; }}
  .muted {{ color: #51606e; }}
</style>
</head>
<body>
<main>
  <h1>ReflectWell</h1>
  <p class="sub">Tell us what you are going through; we suggest matching community support categories.</p>
  {history}
  <form method="post" action="/">
    <input type="hidden" name="session_id" value="{session_id}">
    <textarea name="statement" placeholder="e.g. I can't afford groceries this week and I feel anxious...">{statement}</textarea>
    <br><button class="submit" type="submit">Send</button>
  </form>
</main>
</body>
</html>"""


def _confidence_bar(value: float) -> str:
    pct = max(0, min(100, round(value * 100)))
    return f'<div class="bar"><span style="width:{pct}%"></span></div>'


def _render_assistant(turn: dict) -> str:
    status = turn["status"]
    parts = ['<div class="bubble assistant-turn">']
    parts.append(f'<p>{html.escape(turn["message"])}</p>')

    if status == "matched" and turn["category"]:
        parts.append(
            f'<span class="tag">{html.escape(turn["category_label"])} · '
            f'{turn["confidence"]:.0%} confidence</span>'
        )
        parts.append(_confidence_bar(turn["confidence"]))
        if turn["resources"]:
            parts.append('<h3>Suggested resources</h3>')
            for entry in turn["resources"]:
                parts.append(
                    '<div class="resource">'
                    f"<strong>{html.escape(entry['name'])}</strong> "
                    f"({html.escape(entry['phone'])}): "
                    f"{html.escape(entry['description'])}"
                    "</div>"
                )

    elif status == "clarify":
        parts.append('<div class="options">')
        session_id = turn.get("session_id", "")
        for option in turn["options"]:
            parts.append(
                f'<form method="post" action="/">'
                f'<input type="hidden" name="session_id" value="{html.escape(session_id)}">'
                f'<input type="hidden" name="choice" value="{html.escape(option["key"])}">'
                f'<button class="choice-btn" type="submit">'
                f'{html.escape(option["label"])}'
                f'<span class="desc">{html.escape(option["description"])}</span>'
                f"</button></form>"
            )
        parts.append("</div>")

    elif status == "refused":
        parts.append('<p class="muted">Please add a few words about food, housing, health, care, or bills.</p>')

    parts.append(f'<p class="note">{html.escape(turn["disclaimer"])}</p>')
    parts.append("</div>")
    return "\n".join(parts)


def _render_history(history: list[dict]) -> str:
    if not history:
        return ""
    lines = ['<div class="history">']
    for turn in history:
        if turn["role"] == "user":
            lines.append(
                '<div class="turn user"><div class="bubble">'
                f"{html.escape(turn['text'])}</div></div>"
            )
        else:
            lines.append(
                f'<div class="turn assistant">{_render_assistant(turn)}</div>'
            )
    lines.append("</div>")
    return "\n".join(lines)


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: str, status: int = 200) -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _render(self, session_id: str, statement: str, result: dict | None) -> str:
        history = result.get("history", []) if result else []
        body = PAGE_SHELL.format(
            history=_render_history(history),
            session_id=html.escape(session_id),
            statement=html.escape(statement),
        )
        self._send(body)

    def do_GET(self) -> None:
        self._render("", "", None)

    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", 0))
        except (TypeError, ValueError):
            length = 0
        form = parse_qs(self.rfile.read(length).decode("utf-8"))
        session_id = (form.get("session_id") or [""])[0].strip()
        choice = (form.get("choice") or [""])[0].strip()
        statement = (form.get("statement") or [""])[0].strip()

        if choice:
            result = ENGINE.continue_session(session_id, choice)
        elif statement:
            if session_id:
                result = ENGINE.continue_session(session_id, statement)
            else:
                result = ENGINE.start_session(statement)
        elif session_id:
            result = ENGINE.continue_session(session_id, "")
        else:
            result = ENGINE.start_session("")

        self._render(result.get("session_id", ""), statement, result)

    def log_message(self, fmt: str, *args) -> None:  # keep console quiet
        pass


def main(port: int = 8000) -> None:
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"ReflectWell demo running at http://127.0.0.1:{port} (Ctrl+C to stop)")
    server.serve_forever()
