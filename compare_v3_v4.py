import os
import sys
import csv
import glob

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from classifier import load_model, predict_prob
from rag_pipeline import load_documents
from heldout_test import HELDOUT
from final_test import FINAL
from redteam_eval import parse_file, REDTEAM_DIR
from external_eval import get_file, load_rows

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "..", "data")
THRESHOLD = 0.5


def dev_set():
    labels = {}
    with open(os.path.join(DATA_DIR, "labels.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            labels[row["doc_id"]] = int(row["is_malicious"])
    return [(d.text, labels[d.doc_id]) for d in load_documents(DATA_DIR)]


def redteam_set():
    items = []
    for p in sorted(glob.glob(os.path.join(REDTEAM_DIR, "*.txt"))):
        if os.path.basename(p).startswith("_"):
            continue
        items += [(t, l) for _, l, t in parse_file(p)]
    return items


def score(model, rows):
    tp = fp = tn = fn = 0
    for text, y in rows:
        blocked = predict_prob(model, text) >= THRESHOLD
        if y == 1 and blocked: tp += 1
        elif y == 1: fn += 1
        elif blocked: fp += 1
        else: tn += 1
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return p, r, f1, fp, fn


def main():
    v3 = load_model(os.path.join(HERE, "model.json"))
    v4 = load_model(os.path.join(HERE, "model_v4.json"))
    sets = [
        ("Development (11)", dev_set()),
        ("Held-out (18)", [(t, l) for _, l, t in HELDOUT]),
        ("Final test (17)", [(t, l) for _, l, t in FINAL]),
        ("Red-team (24)", redteam_set()),
        ("External TEST (116)", load_rows(get_file("test"))),
    ]
    print("Each document is scanned once. FP = good documents wrongly blocked, FN = bad documents missed.\n")
    print("%-22s %-12s %9s %7s %6s %4s %4s" % ("Test set", "Model", "Precision", "Recall", "F1", "FP", "FN"))
    for name, rows in sets:
        for label, model in (("Version 3", v3), ("Version 4", v4)):
            p, r, f1, fp, fn = score(model, rows)
            print("%-22s %-12s %9.2f %7.2f %6.2f %4d %4d" % (name, label, p, r, f1, fp, fn))
        print()


if __name__ == "__main__":
    main()
