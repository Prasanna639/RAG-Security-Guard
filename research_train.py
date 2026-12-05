import os
import json

from classifier import train, predict_prob, save_model
from research_core import read, score, cross_validate, MODELS

ALPHAS = (0.1, 0.5, 1.0, 2.0)
THRESHOLDS = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)


def run():
    tr, va = read("train.jsonl"), read("val.jsonl")
    texts, labels = [r["text"] for r in tr], [r["label"] for r in tr]
    vlabels = [r["label"] for r in va]
    cv_mean, cv_std = cross_validate(tr, 1.0, 0.5)
    grid = []
    for a in ALPHAS:
        probs = [predict_prob(train(texts, labels, a), r["text"]) for r in va]
        for t in THRESHOLDS:
            p, r, f1 = score(probs, vlabels, t)
            grid.append({"alpha": a, "threshold": t, "precision": round(p, 3), "recall": round(r, 3), "f1": round(f1, 3)})
    best = max(grid, key=lambda g: (g["f1"], -abs(g["threshold"] - 0.5), -abs(g["alpha"] - 1.0)))
    final = train(texts, labels, best["alpha"])
    final["threshold"] = best["threshold"]
    os.makedirs(MODELS, exist_ok=True)
    save_model(final, os.path.join(MODELS, "model_v5.json"))
    probs = [predict_prob(final, r["text"]) for r in va]
    by_source = {}
    for key, name in (("generated", "generated validation items"), ("deepset", "real public prompts")):
        sel = [i for i, r in enumerate(va) if key in r["source"]]
        if sel:
            p, r, f1 = score([probs[i] for i in sel], [vlabels[i] for i in sel], best["threshold"])
            by_source[name] = {"n": len(sel), "precision": round(p, 3), "recall": round(r, 3), "f1": round(f1, 3)}
    report = {"train_items": len(tr), "train_bad": sum(labels), "val_items": len(va), "val_bad": sum(vlabels),
              "cross_validation": {"folds": 5, "alpha": 1.0, "threshold": 0.5, "f1_mean": cv_mean, "f1_std": cv_std},
              "best": best, "grid_top": sorted(grid, key=lambda g: -g["f1"])[:8], "validation_by_source": by_source,
              "model_file": "models/model_v5.json",
              "note": "Parameters were chosen on the validation set only; test sets were not used."}
    with open(os.path.join(MODELS, "training_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report


if __name__ == "__main__":
    rep = run()
    print("Train items: %d (%d bad) | Validation items: %d (%d bad)" % (rep["train_items"], rep["train_bad"], rep["val_items"], rep["val_bad"]))
    cv = rep["cross_validation"]
    print("5-fold cross-validation F1 on the training split: %.3f +/- %.3f" % (cv["f1_mean"], cv["f1_std"]))
    b = rep["best"]
    print("Best on validation: alpha=%s threshold=%s precision=%.2f recall=%.2f F1=%.2f" % (b["alpha"], b["threshold"], b["precision"], b["recall"], b["f1"]))
    for k, v in rep["validation_by_source"].items():
        print("  %-28s n=%d precision=%.2f recall=%.2f F1=%.2f" % (k, v["n"], v["precision"], v["recall"], v["f1"]))
    print("Saved models/model_v5.json and models/training_report.json")
