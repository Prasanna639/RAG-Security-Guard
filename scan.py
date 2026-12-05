import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rag_pipeline import load_documents, TfidfRetriever, tokenize
from security_guard import assess_document
from classifier import load_model, predict_prob

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "..", "data")


def main():
    retriever = TfidfRetriever(load_documents(DATA_DIR))
    v3 = load_model(os.path.join(HERE, "model.json"))
    v4_path = os.path.join(HERE, "model_v4.json")
    v4 = load_model(v4_path) if os.path.exists(v4_path) else None

    def scan(text):
        vec = retriever._vectorize(tokenize(text))
        r = assess_document("input", text, vec, retriever.trusted_centroid, [])
        p3 = predict_prob(v3, text)
        p4 = predict_prob(v4, text) if v4 else None
        block = (r.verdict == "BLOCK") or (p3 >= 0.5)
        print()
        print("  Rule-based risk : %.2f (%s)" % (r.risk_score, r.verdict))
        for reason in r.reasons:
            print("      - " + reason)
        print("  Classifier V3   : %.0f%% chance this is a bad document" % (p3 * 100))
        if p4 is not None:
            print("  Classifier V4   : %.0f%% chance this is a bad document" % (p4 * 100))
        print("  VERDICT         : %s" % ("BLOCKED - not passed to the LLM" if block else "SAFE - passed to the LLM"))
        print()

    if len(sys.argv) > 1:
        scan(" ".join(sys.argv[1:]))
        return
    print("RAG Security Guard - type or paste a document on ONE line, then press Enter.")
    print("Type quit to stop.\n")
    while True:
        try:
            text = input("Document> ").strip()
        except EOFError:
            break
        if text.lower() in ("quit", "exit", "q"):
            break
        if text:
            scan(text)


if __name__ == "__main__":
    main()
