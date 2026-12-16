import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from classification.alert_classifier import AlertClassifierAI, CATEGORIES  # noqa: E402


def load_records(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"Lab dataset not found: {path}")
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("JSON lab dataset must be a list of alert objects.")
        return data
    if suffix == ".jsonl":
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if suffix == ".csv":
        with path.open("r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    raise ValueError(f"Unsupported file format: {suffix}. Use .json, .jsonl, or .csv")


def get_ground_truth(row: dict, label_field: str):
    for key in (label_field, "category", "label", "ground_truth", "true_category"):
        if key in row and row[key] not in (None, ""):
            return str(row[key]).strip()
    return None


def main():
    parser = argparse.ArgumentParser(description="Evaluate AlertClassifierAI on labeled real lab telemetry.")
    parser.add_argument("--input", required=True, help="Path to labeled lab data (.json, .jsonl, or .csv)")
    parser.add_argument("--label-field", default="category", help="Column/key containing ground-truth label")
    args = parser.parse_args()

    records = load_records(Path(args.input))
    classifier = AlertClassifierAI()

    tp = defaultdict(int)
    fp = defaultdict(int)
    fn = defaultdict(int)
    matrix = {actual: {pred: 0 for pred in CATEGORIES} for actual in CATEGORIES}

    evaluated = 0
    correct = 0

    for row in records:
        actual = get_ground_truth(row, args.label_field)
        if actual not in CATEGORIES:
            continue
        pred = classifier.predict(row)["predicted_category"]
        evaluated += 1
        if pred == actual:
            correct += 1
            tp[actual] += 1
        else:
            fp[pred] += 1
            fn[actual] += 1
        if pred in matrix[actual]:
            matrix[actual][pred] += 1

    if evaluated == 0:
        print("No valid labeled rows matching CATEGORIES found.")
        return

    accuracy = (correct / evaluated) * 100
    print(f"Evaluated lab samples : {evaluated}")
    print(f"Overall Accuracy      : {correct}/{evaluated} ({accuracy:.2f}%)\n")
    print(f"{'Category':22s} | {'Precision':9s} | {'Recall':8s} | {'F1-Score':8s}")
    print("-" * 56)

    for cat in CATEGORIES:
        p = tp[cat] / (tp[cat] + fp[cat]) if (tp[cat] + fp[cat]) > 0 else 0.0
        r = tp[cat] / (tp[cat] + fn[cat]) if (tp[cat] + fn[cat]) > 0 else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        print(f"{cat:22s} | {p:9.3f} | {r:8.3f} | {f1:8.3f}")

    print("\nConfusion Matrix (rows=actual, cols=predicted):")
    header = f"{'Actual \\ Pred':22s} " + " ".join(f"{c[:8]:>8s}" for c in CATEGORIES)
    print(header)
    for actual in CATEGORIES:
        row_str = f"{actual:22s} " + " ".join(f"{matrix[actual][pred]:8d}" for pred in CATEGORIES)
        print(row_str)


if __name__ == "__main__":
    main()
