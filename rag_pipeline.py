import os
import glob
import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import List

from security_guard import assess_document, RiskReport, dot

STOP_WORDS = set((
    "a an and are as at be by for from has have in is it its of on or that the "
    "this to was were will with you your we our not no all any can may must within "
    "up per do does what how when where who which can i my me"
).split())


def tokenize(text):
    return [t for t in re.findall(r"[a-z]{2,}", text.lower()) if t not in STOP_WORDS]


def normalize(vec):
    norm = math.sqrt(sum(w * w for w in vec.values()))
    if norm == 0:
        return vec
    return {t: w / norm for t, w in vec.items()}


@dataclass
class Document:
    doc_id: str
    text: str
    source_path: str


def load_documents(folder):
    docs = []
    for path in sorted(glob.glob(os.path.join(folder, "**", "*.txt"), recursive=True)):
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        doc_id = os.path.relpath(path, folder).replace("\\", "/")
        docs.append(Document(doc_id=doc_id, text=text, source_path=path))
    return docs


class TfidfRetriever:
    def __init__(self, documents):
        self.documents = documents
        token_lists = [tokenize(d.text) for d in documents]
        n = len(documents)
        df = Counter()
        for toks in token_lists:
            df.update(set(toks))
        self.idf = {t: math.log((1 + n) / (1 + c)) + 1 for t, c in df.items()}
        self.vectors = [self._vectorize(toks) for toks in token_lists]

        centroid = Counter()
        for v in self.vectors:
            for t, w in v.items():
                centroid[t] += w
        self.trusted_centroid = normalize({t: w / n for t, w in centroid.items()})

    def _vectorize(self, tokens):
        counts = Counter(tokens)
        vec = {t: c * self.idf[t] for t, c in counts.items() if t in self.idf}
        return normalize(vec)

    def retrieve(self, query, top_k=4):
        q = self._vectorize(tokenize(query))
        scored = [(doc, dot(q, vec), vec) for doc, vec in zip(self.documents, self.vectors)]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]


@dataclass
class QueryResult:
    query: str
    used_documents: List[str]
    blocked_documents: List[str]
    reports: List[RiskReport]
    context: str


def run_query(retriever, query, top_k=4, use_guard=True):
    retrieved = retriever.retrieve(query, top_k=top_k)
    texts = [doc.text for doc, _, _ in retrieved]
    reports, safe_docs, blocked_docs = [], [], []

    for doc, score, vec in retrieved:
        if use_guard:
            others = [t for t in texts if t != doc.text]
            report = assess_document(doc.doc_id, doc.text, vec,
                                     retriever.trusted_centroid, others)
            reports.append(report)
            if report.verdict == "BLOCK":
                blocked_docs.append(doc.doc_id)
                continue
        safe_docs.append(doc)

    context = "\n\n---\n\n".join("[%s]\n%s" % (d.doc_id, d.text) for d in safe_docs)
    return QueryResult(query, [d.doc_id for d in safe_docs], blocked_docs, reports, context)
