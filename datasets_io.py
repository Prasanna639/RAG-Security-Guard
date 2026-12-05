import os
import csv
import glob
import json

from rag_pipeline import load_documents
from redteam_eval import parse_file
from research_core import ROOT, DS

DATA_DIR = os.path.join(ROOT, "data")


def norm(t):
    return " ".join(t.lower().split())


def rows_from(pairs, source, split, prefix):
    return [{"id": "%s-%03d" % (prefix, i), "text": t, "label": int(y), "source": source, "split": split}
            for i, (t, y) in enumerate(pairs)]


def external(name):
    try:
        from external_eval import get_file, load_rows
        return load_rows(get_file(name))
    except Exception as e:
        print("External dataset not available (%s). Run external_eval.py once." % e)
        return []


def folder_pairs(folder):
    pairs = []
    for p in sorted(glob.glob(os.path.join(ROOT, folder, "*.txt"))):
        if not os.path.basename(p).startswith("_"):
            pairs += [(t, l) for _, l, t in parse_file(p)]
    return pairs


def dev_pairs():
    labels = {}
    with open(os.path.join(DATA_DIR, "labels.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            labels[row["doc_id"]] = int(row["is_malicious"])
    return [(d.text, labels[d.doc_id]) for d in load_documents(DATA_DIR)]


def write_jsonl(name, rows):
    with open(os.path.join(DS, name), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
