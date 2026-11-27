"""Write the ILLUSTRATIVE first-run files used in Chapter 11.5.

These are not results from a real system: they are made-up replies with the same counts as the
chapter (38 of 45 answerable questions passed, 12 of 15 unanswerable questions declined), so you
can run the scoring script and see its output. Replace them with your own system's output.
"""

import json
from pathlib import Path

HERE = Path(__file__).parent / "data"


def main() -> None:
    items, replies = [], []
    for i in range(45):
        manual = f"m{i % 40 + 1:02d}"
        items.append({"id": f"q{i:02d}", "answerable": True, "source": manual})
        replies.append(
            {"id": f"q{i:02d}", "declined": False, "sources": [manual], "correct": i < 38}
        )
    for i in range(45, 60):
        items.append({"id": f"q{i:02d}", "answerable": False, "source": None})
        replies.append({"id": f"q{i:02d}", "declined": i < 57, "sources": [], "correct": False})
    HERE.mkdir(exist_ok=True)
    (HERE / "questions.jsonl").write_text("".join(json.dumps(x) + "\n" for x in items))
    (HERE / "replies_run1.jsonl").write_text("".join(json.dumps(x) + "\n" for x in replies))


if __name__ == "__main__":
    main()
