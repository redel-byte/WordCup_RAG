"""Load manually annotated English benchmark cases."""
import json
from pathlib import Path

DEFAULT_DATASET = Path(__file__).with_name("dataset.json")


def load_cases(path: Path = DEFAULT_DATASET):
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    ids = set()
    for case in cases:
        if case["id"] in ids or not case["user_input"].strip() or not case["reference"].strip():
            raise ValueError("Each evaluation case needs a unique ID, question and reference")
        ids.add(case["id"])
        if not isinstance(case["answerable"], bool):
            raise ValueError("answerable must be a Boolean")
        for field in ("articles", "pages", "clauses"):
            if not isinstance(case[field], list):
                raise ValueError(f"{field} must be a list")
    return cases
