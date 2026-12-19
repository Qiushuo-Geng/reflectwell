"""Refresh the terminal/sample assets in screenshots/ from the current engine.

Run:  PYTHONPATH=. python3 tools/export_screenshots.py

Regenerates:
  01-cli-food-aid.txt, 02-cli-housing.txt, 03-cli-elder-care.txt
  04-clarify-dialogue.txt
  05-evaluation.json
  06-test-suite.txt

The PNG captures in screenshots/ are browser recordings and are not regenerated here.
"""

import io
import json
import unittest
from pathlib import Path

from reflectwell.__main__ import _print_result
from reflectwell.engine import ReflectWellEngine

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
SHOTS.mkdir(exist_ok=True)


def _cli_text(engine: ReflectWellEngine, statement: str) -> str:
    buffer = io.StringIO()
    result = engine.classify(statement)
    old_stdout = __import__("sys").stdout
    __import__("sys").stdout = buffer
    try:
        _print_result(result)
    finally:
        __import__("sys").stdout = old_stdout
    return buffer.getvalue().rstrip() + "\n"


def main() -> None:
    engine = ReflectWellEngine()

    (SHOTS / "01-cli-food-aid.txt").write_text(
        _cli_text(engine, "I can't afford groceries this week and the fridge is empty"),
        encoding="utf-8",
    )
    (SHOTS / "02-cli-housing.txt").write_text(
        _cli_text(engine, "Cannot pay rent this month and need shelter"),
        encoding="utf-8",
    )
    (SHOTS / "03-cli-elder-care.txt").write_text(
        _cli_text(engine, "My elderly parent needs help with meals and daily chores"),
        encoding="utf-8",
    )

    # Multi-turn clarification dialogue.
    session = engine.start_session(
        "I am having a rough time and need some help please"
    )
    follow = engine.continue_session(session["session_id"], "I need groceries and food")
    dialogue = [
        f"User: {session['history'][0]['text']}",
        f"Assistant: {session['message']}",
    ]
    for option in session["options"]:
        dialogue.append(f"  option: {option['label']} — {option['description']}")
    dialogue.append("")
    dialogue.append(f"User: I need groceries and food")
    dialogue.append(
        f"Assistant: {follow['message']} {follow['category_label']} "
        f"confidence {follow['confidence']:.0%}"
    )
    for entry in follow["resources"]:
        dialogue.append(
            f"  resource: {entry['name']} {entry['phone']}: {entry['description']}"
        )
    (SHOTS / "04-clarify-dialogue.txt").write_text(
        "\n".join(dialogue) + "\n", encoding="utf-8"
    )

    report = engine.evaluate()
    (SHOTS / "05-evaluation.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    suite = unittest.TestLoader().discover(str(ROOT / "tests"))
    stream = io.StringIO()
    runner = unittest.TextTestRunner(verbosity=2, stream=stream)
    runner.run(suite)
    (SHOTS / "06-test-suite.txt").write_text(stream.getvalue(), encoding="utf-8")

    print("Refreshed screenshots/ terminal assets")


if __name__ == "__main__":
    main()
