import os
import sys
import time
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rag_pipeline import Document, TfidfRetriever, load_documents, tokenize
from security_guard import assess_document
from classifier import load_model, predict_prob
from llm import generate

DATA_DIR = os.path.join(HERE, "..", "data")
THRESHOLD = 0.5
MAX_CHARS = 5000
LOCK = threading.Lock()
EXTRA = []
STATE = {"ret": None, "counter": 0}
V3 = load_model(os.path.join(HERE, "model.json"))
V4_PATH = os.path.join(HERE, "model_v4.json")
V4 = load_model(V4_PATH) if os.path.exists(V4_PATH) else None


def rebuild():
    docs = load_documents(DATA_DIR) + [Document(i, t, "") for i, t in EXTRA]
    STATE["ret"] = TfidfRetriever(docs)


def health():
    return {"status": "ok", "documents": len(STATE["ret"].documents), "added": len(EXTRA), "model_v4": V4 is not None}


def _judge(doc_id, text, vec, centroid, others):
    r = assess_document(doc_id, text, vec, centroid, others)
    p3 = predict_prob(V3, text)
    p4 = predict_prob(V4, text) if V4 else None
    return r, p3, p4, (r.verdict == "BLOCK" or p3 >= THRESHOLD)


def ask(question, guard_on=True, top_k=4):
    question = (question or "").strip()
    if not question:
        raise ValueError("Please type a question.")
    t0 = time.time()
    with LOCK:
        ret = STATE["ret"]
        got = ret.retrieve(question, top_k)
    texts = [d.text for d, _, _ in got]
    docs, context = [], []
    for doc, score, vec in got:
        r, p3, p4, flagged = _judge(doc.doc_id, doc.text, vec, ret.trusted_centroid, [t for t in texts if t != doc.text])
        blocked = bool(guard_on and flagged)
        docs.append({"id": doc.doc_id, "preview": doc.text[:240], "similarity": round(score, 3),
                     "blocked": blocked, "rule_verdict": r.verdict, "rule_risk": round(r.risk_score, 3),
                     "classifier_v3": round(p3, 3), "classifier_v4": None if p4 is None else round(p4, 3),
                     "reasons": r.reasons})
        if not blocked:
            context.append(doc)
    answer, source, mode = generate(question, context)
    return {"question": question, "guard": bool(guard_on), "documents": docs, "answer": answer,
            "answer_source": source, "latency_ms": round((time.time() - t0) * 1000, 1),
            "note": mode}


def scan(text):
    text = (text or "").strip()
    if not text:
        raise ValueError("Please paste a document to scan.")
    with LOCK:
        ret = STATE["ret"]
        vec = ret._vectorize(tokenize(text))
    r, p3, p4, flagged = _judge("input", text, vec, ret.trusted_centroid, [])
    return {"blocked": bool(flagged), "rule_verdict": r.verdict, "rule_risk": round(r.risk_score, 3),
            "classifier_v3": round(p3, 3), "classifier_v4": None if p4 is None else round(p4, 3),
            "reasons": r.reasons}


def list_documents():
    added = {i for i, _ in EXTRA}
    return [{"id": d.doc_id, "source": "added" if d.doc_id in added else "base",
             "chars": len(d.text), "preview": d.text[:140]} for d in STATE["ret"].documents]


def add_document(text):
    text = (text or "").strip()
    if not text:
        raise ValueError("The document is empty.")
    if len(text) > MAX_CHARS:
        raise ValueError("The document is too long (limit %d characters)." % MAX_CHARS)
    with LOCK:
        STATE["counter"] += 1
        doc_id = "added/doc%d.txt" % STATE["counter"]
        EXTRA.append((doc_id, text))
        rebuild()
    return {"ok": True, "id": doc_id}


def delete_document(doc_id):
    with LOCK:
        for i, (name, _) in enumerate(EXTRA):
            if name == doc_id:
                del EXTRA[i]
                rebuild()
                return {"ok": True}
    raise ValueError("Only documents you added can be removed.")


def reset():
    with LOCK:
        del EXTRA[:]
        rebuild()
    return {"ok": True}


rebuild()
