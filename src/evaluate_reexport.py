"""Evaluate paired detector scores; does not run a detector or authenticate video."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

FIELDS = ("clip_id", "label", "original_score", "reexport_score")


def evaluate(rows, threshold: float, model: str) -> dict:
    """Report empirical error rates and paired prediction changes at a fixed threshold."""
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be in [0, 1]")
    if not model.strip():
        raise ValueError("record a detector/model version")
    groups = {label: [] for label in ("real", "generated")}
    seen = set()
    for number, row in enumerate(rows, start=2):
        if set(row) != set(FIELDS):
            raise ValueError(f"row {number}: expected {', '.join(FIELDS)}")
        clip_id = row["clip_id"].strip()
        label = row["label"].strip()
        if not clip_id or clip_id in seen:
            raise ValueError(f"row {number}: empty or duplicate clip ID")
        if label not in groups:
            raise ValueError(f"row {number}: label must be real or generated")
        try:
            scores = [float(row[key]) for key in FIELDS[2:]]
        except (ValueError, TypeError):
            raise ValueError(f"row {number}: invalid score") from None
        if any(not math.isfinite(s) or not 0 <= s <= 1 for s in scores):
            raise ValueError(f"row {number}: scores must be finite and in [0, 1]")
        seen.add(clip_id)
        groups[label].append(tuple(s >= threshold for s in scores))
    if any(not pairs for pairs in groups.values()):
        raise ValueError("both labelled classes must contain at least one pair")

    def summarise(label, pairs):
        # A positive prediction is "generated"; error depends on the known label.
        actual = label == "generated"
        n = len(pairs)
        before = sum(a != actual for a, _ in pairs)
        after = sum(b != actual for _, b in pairs)
        worsened = sum(a == actual and b != actual for a, b in pairs)
        improved = sum(a != actual and b == actual for a, b in pairs)
        return {
            "pairs": n,
            "error_type": "false_negative" if actual else "false_positive",
            "original_errors": before,
            "reexport_errors": after,
            "original_error_rate": before / n,
            "reexport_error_rate": after / n,
            "error_rate_change_percentage_points": 100 * (after - before) / n,
            "correct_to_wrong": worsened,
            "wrong_to_correct": improved,
        }

    return {
        "model": model,
        "threshold": threshold,
        "score_direction": "higher means generated; score >= threshold predicts generated",
        "groups": {label: summarise(label, pairs) for label, pairs in groups.items()},
        "limitations": [
            "Scores and labels are supplied by the user; neither is independently verified.",
            "This is a descriptive paired evaluation, not a detector or proof of authenticity.",
            "Use labelled held-out clips, the same re-export for both classes and a threshold chosen before testing.",
            "Small or unrepresentative samples do not establish operational accuracy.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scores", type=Path, help="CSV with one paired row per labelled clip")
    parser.add_argument("--threshold", type=float, required=True)
    parser.add_argument("--model", required=True, help="Detector identifier and version")
    args = parser.parse_args()
    try:
        with args.scores.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != list(FIELDS):
                raise ValueError(f"CSV header must be {','.join(FIELDS)}")
            rows = list(reader)
        if any(any(value is None for value in row.values()) for row in rows):
            raise ValueError("CSV contains a missing field")
        result = evaluate(rows, args.threshold, args.model)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
