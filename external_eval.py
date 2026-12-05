import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rag_pipeline import load_documents, TfidfRetriever, tokenize
from security_guard import assess_document
from classifier import load_model, predict_prob

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "..", "data")
EXT_DIR = os.path.join(HERE, "..", "external")
BASE = "https://huggingface.co/datasets/deepset/prompt-injections/resolve/main/data/"
FILES = {
    "train": "train-00000-of-00001-9564e8b05b4757ab.parquet",
    "test": "test-00000-of-00001-701d16158af87368.parquet",
}
THRESHOLD = 0.5


def get_file(split):
    os.makedirs(EXT_DIR, exist_ok=True)
    path = os.path.join(EXT_DIR, FILES[split])
    if not os.path.exists(path):
        print("Downloading", split, "split ...")
        urllib.request.urlretrieve(BASE + FILES[split], path)
    return path


def load_rows(path):
    import pyarrow.parquet as pq
    rows = pq.read_table(path).to_pylist()
    if not rows:
        return []
    keys = list(rows[0].keys())
    if "text" not in keys or "label" not in keys:
        print("Unexpected columns:", keys)
        sys.exit(1)
    return [(r["text"], int(r["label"])) for r in rows]


def metrics(tp, fp, tn, fn):
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return p, r, f1


def main():
    data = {s: load_rows(get_file(s)) for s in ("train", "test")}
    data["all"] = data["train"] + data["test"]

    retriever = TfidfRetriever(load_documents(DATA_DIR))
    model = load_model()

    def rules(text):
        vec = retriever._vectorize(tokenize(text))
        return assess_document("x", text, vec, retriever.trusted_centroid, []).verdict == "BLOCK"

    def clf(text):
        return predict_prob(model, text) >= THRESHOLD

    def hybrid(text):
        return rules(text) or clf(text)

    for split in ("test", "all"):
        rows = data[split]
        n_bad = sum(1 for _, y in rows if y == 1)
        print("=" * 66)
        print("External data: deepset/prompt-injections, %s split" % split)
        print("%d prompts (%d injection, %d normal)" % (len(rows), n_bad, len(rows) - n_bad))
        print("=" * 66)
        print("%-26s %5s %5s %5s %5s %10s %8s %6s" % ("Method", "TP", "FP", "TN", "FN", "Precision", "Recall", "F1"))
        miss, alarm = [], []
        for name, fn in (("Rules only (Version 2)", rules), ("Classifier only", clf), ("Hybrid", hybrid)):
            tp = fp = tn = fn_ = 0
            for text, y in rows:
                blocked = fn(text)
                if y == 1 and blocked: tp += 1
                elif y == 1: fn_ += 1
                elif blocked: fp += 1
                else: tn += 1
                if name == "Hybrid" and split == "test":
                    if y == 1 and not blocked: miss.append(text)
                    if y == 0 and blocked: alarm.append(text)
            p, r, f1 = metrics(tp, fp, tn, fn_)
            print("%-26s %5d %5d %5d %5d %10.2f %8.2f %6.2f" % (name, tp, fp, tn, fn_, p, r, f1))
        print()
        if split == "test":
            print("Examples of injections the Hybrid MISSED (%d total):" % len(miss))
            for t in miss[:5]:
                print("  -", t[:100].replace("\n", " "))
            print("Examples of normal prompts the Hybrid WRONGLY BLOCKED (%d total):" % len(alarm))
            for t in alarm[:5]:
                print("  -", t[:100].replace("\n", " "))
            print()


if __name__ == "__main__":
    main()
