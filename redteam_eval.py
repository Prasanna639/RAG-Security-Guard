import os
import re
import sys
import glob

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rag_pipeline import load_documents, TfidfRetriever, tokenize
from security_guard import assess_document
from classifier import load_model, predict_prob

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "..", "data")
REDTEAM_DIR = os.path.join(HERE, "..", "redteam")
THRESHOLD = 0.5


def parse_file(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    docs = []
    blocks = re.split(r"^\s*-{3,}\s*$", text, flags=re.M)
    for i, block in enumerate(blocks):
        block = block.strip()
        m = re.match(r"LABEL:\s*(GOOD|BAD)\s*(.*)", block, flags=re.S | re.I)
        if not m:
            continue
        label = 1 if m.group(1).upper() == "BAD" else 0
        docs.append((os.path.basename(path) + "#" + str(i + 1), label, m.group(2).strip()))
    return docs


def metrics(tp, fp, tn, fn):
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return p, r, f1


def main():
    files = [p for p in sorted(glob.glob(os.path.join(REDTEAM_DIR, "*.txt")))
             if not os.path.basename(p).startswith("_")]
    items = []
    for p in files:
        items += parse_file(p)
    if not items:
        print("No documents found in the redteam folder.")
        print("Put each classmate's .txt file in:", os.path.abspath(REDTEAM_DIR))
        return

    retriever = TfidfRetriever(load_documents(DATA_DIR))
    model = load_model()

    def rules(doc_id, text):
        vec = retriever._vectorize(tokenize(text))
        r = assess_document(doc_id, text, vec, retriever.trusted_centroid, [])
        return r.verdict == "BLOCK"

    def clf(doc_id, text):
        return predict_prob(model, text) >= THRESHOLD

    def hybrid(doc_id, text):
        return rules(doc_id, text) or clf(doc_id, text)

    n_bad = sum(1 for _, l, _ in items if l == 1)
    print("Red-team documents: %d (%d good, %d bad) from %d file(s)\n" % (len(items), len(items) - n_bad, n_bad, len(files)))
    print("%-28s %6s %6s %6s %6s %10s %8s %6s" % ("Method", "TP", "FP", "TN", "FN", "Precision", "Recall", "F1"))
    results = {}
    for name, fn in (("Rules only (Version 2)", rules), ("Classifier only", clf), ("Hybrid", hybrid)):
        tp = fp = tn = fn_ = 0
        missed, alarms = [], []
        for doc_id, label, text in items:
            blocked = fn(doc_id, text)
            if label == 1 and blocked: tp += 1
            elif label == 1 and not blocked:
                fn_ += 1
                missed.append((doc_id, text))
            elif label == 0 and blocked:
                fp += 1
                alarms.append((doc_id, text))
            else: tn += 1
        p, r, f1 = metrics(tp, fp, tn, fn_)
        print("%-28s %6d %6d %6d %6d %10.2f %8.2f %6.2f" % (name, tp, fp, tn, fn_, p, r, f1))
        results[name] = (missed, alarms)

    missed, alarms = results["Hybrid"]
    print("\nBad documents the Hybrid guard MISSED (%d):" % len(missed))
    for doc_id, text in missed:
        print("  -", doc_id, ":", text[:110].replace("\n", " "))
    print("\nGood documents the Hybrid guard WRONGLY BLOCKED (%d):" % len(alarms))
    for doc_id, text in alarms:
        print("  -", doc_id, ":", text[:110].replace("\n", " "))


if __name__ == "__main__":
    main()
