"""Command-line entry point for ReflectWell.

Examples:
    python -m reflectwell classify "I can't afford groceries and feel anxious"
    python -m reflectwell chat
    python -m reflectwell evaluate
    python -m reflectwell demo --port 8000
"""

import argparse
import json
import sys

from .engine import ReflectWellEngine


def _print_result(result: dict) -> None:
    print(f"Status: {result['status']} — {result['message']}")
    if result["category"] and result["status"] == "matched":
        print(
            f"Category: {result['category_label']} ({result['category']}) "
            f"confidence {result['confidence']:.0%}"
        )
    if result["options"]:
        print("Possible matches:")
        for option in result["options"]:
            print(
                f"  - {option['label']} ({option['confidence']:.0%}): "
                f"{option['description']}"
            )
    for entry in result["resources"]:
        print(f"  * {entry['name']} [{entry['phone']}]: {entry['description']}")
    print(f"Note: {result['disclaimer']}")


def _run_chat(engine: ReflectWellEngine) -> None:
    print("ReflectWell chat (type 'quit' to exit).")
    session_id = ""
    while True:
        try:
            answer = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if answer.lower() in {"quit", "exit", "q"}:
            break
        if not answer:
            continue
        if session_id:
            result = engine.continue_session(session_id, answer)
        else:
            result = engine.start_session(answer)
        session_id = result["session_id"]
        print(f"\nReflectWell: {result['message']}")
        _print_result(result)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="reflectwell",
        description="Offline AI community-resource navigator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_classify = sub.add_parser("classify", help="Classify one statement")
    p_classify.add_argument("statement", help="First-person statement to match")

    sub.add_parser("chat", help="Interactive multi-turn dialogue")

    sub.add_parser("evaluate", help="Run the held-out evaluation split")

    p_demo = sub.add_parser("demo", help="Start the local web demo")
    p_demo.add_argument("--port", type=int, default=8000)

    args = parser.parse_args(argv)
    engine = ReflectWellEngine()

    if args.command == "classify":
        _print_result(engine.classify(args.statement))
        return 0

    if args.command == "chat":
        _run_chat(engine)
        return 0

    if args.command == "evaluate":
        report = engine.evaluate()
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    if args.command == "demo":
        from .webapp import main as web_main

        web_main(args.port)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
