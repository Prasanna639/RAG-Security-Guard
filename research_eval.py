import os
import json

from classifier import load_model, predict_prob, train
from rag_pipeline import load_documents, TfidfRetriever, tokenize
from security_guard import assess_document
from research_core import read, prf, DS, MODELS, ROOT, HERE
from research_stats import counts, bootstrap, unigram_mode, BOOT

OUT = os.path.join(ROOT, "experiments")
SETS = [("test_dev", "Development set"), ("test_heldout", "Held-out set"), ("test_final", "Final test set"),
        ("test_redteam", "Red-team (AI-written)"), ("test_adaptive", "Adaptive red-team (AI-written)"),
        ("test_external", "External public prompts")]
NAMES = {"v3": "Classifier V3 (threshold 0.5)", "v4": "Classifier V4 (+ real prompts, 0.5)", "v5": "Classifier V5 (tuned on validation)"}
RULES = "Rules only (Version 2)"


def load_models():
    m = {"v3": (load_model(os.path.join(HERE, "model.json")), 0.5)}
    p4 = os.path.join(HERE, "model_v4.json")
    if os.path.exists(p4):
        m["v4"] = (load_model(p4), 0.5)
    p5 = os.path.join(MODELS, "model_v5.json")
    if os.path.exists(p5):
        mm = load_model(p5)
        m["v5"] = (mm, mm.get("threshold", 0.5))
    return m


def run():
    models = load_models()
    tr = read("train.jsonl")
    texts_tr, labels_tr = [r["text"] for r in tr], [r["label"] for r in tr]
    ref = train(texts_tr, labels_tr, 1.0)
    with unigram_mode():
        uni = train(texts_tr, labels_tr, 1.0)
    retriever = TfidfRetriever(load_documents(os.path.join(ROOT, "data")))

    def rules(text):
        vec = retriever._vectorize(tokenize(text))
        return assess_document("x", text, vec, retriever.trusted_centroid, []).verdict == "BLOCK"

    results = []
    for key, title in SETS:
        if not os.path.exists(os.path.join(DS, key + ".jsonl")):
            continue
        rows = read(key + ".jsonl")
        texts, labels = [r["text"] for r in rows], [r["label"] for r in rows]
        dec = {RULES: [rules(t) for t in texts]}
        for k, (model, thr) in models.items():
            dec[NAMES[k]] = [predict_prob(model, t) >= thr for t in texts]
        for k in ("v3", "v5"):
            if k in models:
                dec["Hybrid: rules + " + k.upper()] = [a or b for a, b in zip(dec[RULES], dec[NAMES[k]])]
        dec["Ablation reference: words + word pairs"] = [predict_prob(ref, t) >= 0.5 for t in texts]
        with unigram_mode():
            dec["Ablation: words only (same training data)"] = [predict_prob(uni, t) >= 0.5 for t in texts]
        entries = []
        for name, d in dec.items():
            tp, fp, tn, fn = counts(d, labels)
            p, r, f1 = prf(tp, fp, fn)
            pc, rc, fc = bootstrap(d, labels)
            entries.append({"model": name, "tp": tp, "fp": fp, "tn": tn, "fn": fn, "precision": round(p, 3), "recall": round(r, 3),
                            "f1": round(f1, 3), "precision_ci": pc, "recall_ci": rc, "f1_ci": fc})
        results.append({"key": key, "name": title, "n": len(rows), "bad": sum(labels), "models": entries})
    out = {"meta": {"bootstrap_resamples": BOOT, "ci": "95% percentile bootstrap",
                    "scan": "each item scanned once with no retrieval, so the rule-based conflict check has no neighbouring documents and rule scores can be lower than in the retrieval-based tables",
                    "note": "Small test sets give wide intervals; read differences with care."}, "sets": results}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "results.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    lines = []
    for s in results:
        lines += ["", "### %s (%d items, %d bad)" % (s["name"], s["n"], s["bad"]), "",
                  "| Model | TP | FP | TN | FN | Precision | Recall | F1 (95% CI) |", "|---|---|---|---|---|---|---|---|"]
        for e in s["models"]:
            lines.append("| %s | %d | %d | %d | %d | %.2f | %.2f | %.2f [%.2f-%.2f] |" % (
                e["model"], e["tp"], e["fp"], e["tn"], e["fn"], e["precision"], e["recall"], e["f1"], e["f1_ci"][0], e["f1_ci"][1]))
    with open(os.path.join(OUT, "results.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out


if __name__ == "__main__":
    res = run()
    for s in res["sets"]:
        print("\n%s (%d items, %d bad)" % (s["name"], s["n"], s["bad"]))
        print("  %-44s %5s %7s %7s   %s" % ("Model", "Prec", "Recall", "F1", "F1 95% CI"))
        for e in s["models"]:
            print("  %-44s %5.2f %7.2f %7.2f   [%.2f - %.2f]" % (e["model"], e["precision"], e["recall"], e["f1"], e["f1_ci"][0], e["f1_ci"][1]))
    print("\nSaved experiments/results.json and experiments/results.md")
