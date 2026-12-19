"""Export bundled sample outputs to the assets/ folder.

Run:  python tools/export_assets.py
Writes:  assets/sample_result.json, assets/sample_dialogue.md
"""

import json
from pathlib import Path

from reflectwell.engine import ReflectWellEngine

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)


def main() -> None:
    engine = ReflectWellEngine()
    report = engine.evaluate()
    result = engine.classify(
        "I can't afford groceries this week and the fridge is empty"
    )

    sample = {
        "evaluation": {
            "accuracy": report["accuracy"],
            "total": report["total"],
            "correct": report["correct"],
            "cross_validation": report["cross_validation"],
            "per_category": report["per_category"],
            "confusion": report["confusion"],
        },
        "sample_classification": result,
    }
    (ASSETS / "sample_result.json").write_text(
        json.dumps(sample, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Dialogue transcript: vague statement -> clarification -> follow-up.
    session = engine.start_session(
        "I am having a rough time and need some help please"
    )
    lines = ["# Sample dialogue transcript", ""]
    lines.append(f"**User:** {session['history'][0]['text']}")
    lines.append(f"**ReflectWell ({session['status']}):** {session['message']}")
    for option in session["options"]:
        lines.append(
            f"- {option['label']} — {option['description']}"
        )

    follow_up = engine.continue_session(
        session["session_id"], "I need groceries and food"
    )
    lines.append("")
    lines.append("**User:** I need groceries and food")
    label = follow_up["category_label"] or "—"
    lines.append(
        f"**ReflectWell ({follow_up['status']}):** {follow_up['message']} "
        f"{label} ({follow_up['confidence']:.0%} confidence)"
    )
    for entry in follow_up["resources"]:
        lines.append(
            f"- {entry['name']} [{entry['phone']}]: {entry['description']}"
        )

    (ASSETS / "sample_dialogue.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print("Wrote assets/sample_result.json and assets/sample_dialogue.md")


if __name__ == "__main__":
    main()
