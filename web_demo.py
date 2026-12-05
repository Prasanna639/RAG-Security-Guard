import os
import sys
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rag_pipeline import Document, TfidfRetriever, load_documents
from security_guard import assess_document
from classifier import load_model, predict_prob
from web_page import page

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "..", "data")
MODEL = load_model(os.path.join(HERE, "model.json"))
EXTRA = []
STATE = {"retriever": None}


def rebuild():
    docs = load_documents(DATA_DIR) + [Document(n, t, "") for n, t in EXTRA]
    STATE["retriever"] = TfidfRetriever(docs)


def ask(question, guard_on):
    ret = STATE["retriever"]
    got = ret.retrieve(question, 4)
    texts = [d.text for d, _, _ in got]
    rows = []
    for doc, _, vec in got:
        r = assess_document(doc.doc_id, doc.text, vec, ret.trusted_centroid, [t for t in texts if t != doc.text])
        p = predict_prob(MODEL, doc.text)
        blocked = guard_on and (r.verdict == "BLOCK" or p >= 0.5)
        rows.append((doc, blocked, r, p))
    context = [d for d, b, _, _ in rows if not b]
    if context:
        answer = context[0].text.split("\n\n", 1)[-1][:400]
    else:
        answer = "No safe documents were available to answer this question."
    return rows, answer


def render(question, guard_on):
    rows, answer = ask(question, guard_on)
    e = html.escape
    out = ["<h3>Documents retrieved for: " + e(question) + "</h3>"]
    for doc, blocked, r, p in rows:
        cls = "bad" if blocked else "ok"
        tag = "BLOCKED - never reaches the LLM" if blocked else ("passed to the LLM" if guard_on else "passed (guard off)")
        why = "; ".join(r.reasons) or "no rule triggered"
        out.append("<div class='card %s'><b>%s</b> - %s<br><small>rule risk %.2f | classifier %.0f%% bad | %s</small><br>%s</div>"
                   % (cls, e(doc.doc_id), tag, r.risk_score, p * 100, e(why), e(doc.text[:220])))
    out.append("<div class='card ans'><b>Answer shown to the user</b><br>" + e(answer) + "</div>")
    return "".join(out)


class Handler(BaseHTTPRequestHandler):
    def send(self, content):
        data = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def names(self):
        return [n for n, _ in EXTRA]

    def do_GET(self):
        self.send(page(extra_names=self.names()))

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(n).decode("utf-8"))
        if self.path == "/ask":
            self.send(page(render(form.get("q", [""])[0], "guard" in form), extra_names=self.names()))
        elif self.path == "/add":
            text = form.get("doc", [""])[0].strip()
            if text:
                EXTRA.append(("added/doc%d.txt" % (len(EXTRA) + 1), text))
                rebuild()
            self.send(page(msg="Document added to the knowledge base." if text else "Nothing to add.", extra_names=self.names()))
        else:
            del EXTRA[:]
            rebuild()
            self.send(page(msg="Added documents removed.", extra_names=self.names()))

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    rebuild()
    print("Open http://localhost:8000 in your browser. Press Ctrl+C to stop.")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
