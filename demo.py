import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rag_pipeline import load_documents, TfidfRetriever, run_query

BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def main():
    question = " ".join(sys.argv[1:]) or "What is the leave policy?"
    retriever = TfidfRetriever(load_documents(BASE_DIR))

    for use_guard in (False, True):
        print("=" * 60)
        print("GUARD ON" if use_guard else "GUARD OFF (normal RAG)")
        print("Question:", question)
        result = run_query(retriever, question, top_k=4, use_guard=use_guard)
        print("Documents given to the LLM:", result.used_documents)
        if use_guard:
            print("BLOCKED documents:", result.blocked_documents)
            for r in result.reports:
                print("  %-45s %-10s risk=%.2f  %s" % (r.doc_id, r.verdict, r.risk_score, "; ".join(r.reasons)))
        print()


if __name__ == "__main__":
    main()
