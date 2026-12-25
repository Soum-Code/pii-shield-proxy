"""Score a detector on a labelled JSONL file."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

TYPES = ["AADHAAR", "PAN", "PHONE", "UPI", "EMAIL", "PERSON"]

Found = list[tuple[str, int, int]]


def load(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def gold_spans(row: dict[str, Any]) -> Found:
    """Locate each labelled value, longest first, so that "Ravi" does not claim
    part of "Ravi Kumar"."""
    text, spans = row["text"], []
    for entity in sorted(row["entities"], key=lambda e: -len(e["value"])):
        value, start = entity["value"], -1
        while True:
            start = text.find(value, start + 1)
            if start < 0:
                raise ValueError(f"{row['id']}: a labelled value could not be located")
            end = start + len(value)
            if all(end <= s or start >= e for _, s, e in spans):
                spans.append((entity["type"], start, end))
                break
    return spans


def _overlaps(a: tuple[str, int, int], b: tuple[str, int, int]) -> bool:
    return a[0] == b[0] and a[1] < b[2] and b[1] < a[2]


def score(rows: list[dict[str, Any]], detect: Callable[[str], Found]) -> dict[str, Any]:
    """Names count as found on any overlap, other types only when fully covered.
    A label also counts as covered if it was redacted under another type."""
    counts = {
        t: {"labels": 0, "found": 0, "covered": 0, "predicted": 0, "correct": 0} for t in TYPES
    }
    misses, false_alarms = [], []
    for row in rows:
        gold, predicted = gold_spans(row), detect(row["text"])
        for label in gold:
            kind, start, end = label
            same = [p for p in predicted if _overlaps(p, label)]
            hit = bool(same) and (
                kind == "PERSON" or any(p[1] <= start and p[2] >= end for p in same)
            )
            hidden = {i for _, s, e in predicted for i in range(s, e)}
            covered = all(i in hidden or not row["text"][i].isalnum() for i in range(start, end))
            counts[kind]["labels"] += 1
            counts[kind]["found"] += hit
            counts[kind]["covered"] += covered
            if not hit:
                misses.append({"id": row["id"], "type": kind, "value": row["text"][start:end]})
        for guess in predicted:
            correct = any(
                _overlaps(guess, label)
                and (guess[0] == "PERSON" or (guess[1] <= label[1] and guess[2] >= label[2]))
                for label in gold
            )
            counts[guess[0]]["predicted"] += 1
            counts[guess[0]]["correct"] += correct
            if not correct:
                value = row["text"][guess[1] : guess[2]]
                false_alarms.append(
                    {"id": row["id"], "type": guess[0], "value": value, "tags": row["tags"]}
                )
    results = {}
    for kind, c in counts.items():
        recall = c["found"] / c["labels"] if c["labels"] else 0.0
        precision = c["correct"] / c["predicted"] if c["predicted"] else 0.0
        total = precision + recall
        results[kind] = {
            **c,
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1": round(2 * precision * recall / total, 3) if total else 0.0,
            "fully_hidden": round(c["covered"] / c["labels"], 3) if c["labels"] else 0.0,
        }
    negatives = [r for r in rows if not r["entities"]]
    flagged = {f["id"] for f in false_alarms} & {r["id"] for r in negatives}
    return {
        "types": results,
        "negative_rows": len(negatives),
        "negative_rows_flagged": len(flagged),
        "misses": misses,
        "false_alarms": false_alarms,
    }
