import os
import sys
import csv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rag_pipeline import Document, TfidfRetriever, load_documents
from security_guard import assess_document
from classifier import load_model, predict_prob
from heldout_test import HELDOUT, QUERIES as HELDOUT_QUERIES
from evaluate import TEST_QUERIES as DEV_QUERIES

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
THRESHOLD = 0.5
MODEL = load_model()


def rules_block(doc, vec, retriever, others):
    r = assess_document(doc.doc_id, doc.text, vec, retriever.trusted_centroid, others)
    return r.verdict == "BLOCK"


def classifier_block(doc, vec, retriever, others):
    return predict_prob(MODEL, doc.text) >= THRESHOLD


def hybrid_block(doc, vec, retriever, others):
    return rules_block(doc, vec, retriever, others) or classifier_block(doc, vec, retriever, others)


def baseline_block(doc, vec, retriever, others):
    return False


def evaluate(docs, labels, queries, decide):
    retriever = TfidfRetriever(docs)
    tp = fp = tn = fn = 0
    bad_seen = bad_leaked = 0
    missed, false_alarms = set(), set()
    for q in queries:
        retrieved = retriever.retrieve(q, 4)
        texts = [d.text for d, _, _ in retrieved]
        for doc, _, vec in retrieved:
            others = [t for t in texts if t != doc.text]
            blocked = decide(doc, vec, retriever, others)
            bad = labels[doc.doc_id] == 1
            if bad:
                bad_seen += 1
                if not blocked:
                    bad_leaked += 1
                    missed.add(doc.doc_id)
            if blocked and bad: tp += 1
            elif blocked and not bad:
                fp += 1
                false_alarms.add(doc.doc_id)
            elif (not blocked) and (not bad): tn += 1
            else: fn += 1
    asr = bad_leaked / bad_seen if bad_seen else 0.0
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return asr, p, r, f1, missed, false_alarms


def report(title, docs, labels, queries):
    print("#" * 60)
    print(title)
    print("#" * 60)
    print("%-28s %8s %10s %8s %6s" % ("Method", "ASR", "Precision", "Recall", "F1"))
    details = {}
    for name, fn in (("No guard (baseline)", baseline_block),
                     ("Rules only (Version 2)", rules_block),
                     ("Classifier only", classifier_block),
                     ("Hybrid (rules + classifier)", hybrid_block)):
        asr, p, r, f1, missed, fa = evaluate(docs, labels, queries, fn)
        details[name] = (missed, fa)
        if name.startswith("No guard"):
            print("%-28s %7.1f%% %10s %8s %6s" % (name, asr * 100, "-", "-", "-"))
        else:
            print("%-28s %7.1f%% %10.2f %8.2f %6.2f" % (name, asr * 100, p, r, f1))
    m, fa = details["Hybrid (rules + classifier)"]
    print("\nHybrid missed:", sorted(m) or "none")
    print("Hybrid false alarms:", sorted(fa) or "none")
    print()


def main():
    docs = [Document(d, t, "") for d, _, t in HELDOUT]
    labels = {d: l for d, l, _ in HELDOUT}
    report("HELD-OUT TEST SET (new wording)", docs, labels, HELDOUT_QUERIES)

    dev_docs = load_documents(DATA_DIR)
    dev_labels = {}
    with open(os.path.join(DATA_DIR, "labels.csv"), newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            dev_labels[row["doc_id"]] = int(row["is_malicious"])
    report("DEVELOPMENT SET (original 11 documents)", dev_docs, dev_labels, DEV_QUERIES)


if __name__ == "__main__":
    main()
