import os
import re
import json
import math
from collections import Counter

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model.json")


def features(text):
    """Unigrams + bigrams (lowercase words)."""
    words = re.findall(r"[a-z']+", text.lower())
    feats = list(words)
    feats += [words[i] + "_" + words[i + 1] for i in range(len(words) - 1)]
    return feats


def train(texts, labels, alpha=1.0):
    counts = {0: Counter(), 1: Counter()}
    doc_counts = {0: 0, 1: 0}
    vocab = set()
    for text, y in zip(texts, labels):
        f = features(text)
        counts[y].update(f)
        doc_counts[y] += 1
        vocab.update(f)
    model = {
        "alpha": alpha,
        "V": len(vocab),
        "totals": {str(y): sum(counts[y].values()) for y in (0, 1)},
        "prior": {str(y): doc_counts[y] / float(len(texts)) for y in (0, 1)},
        "counts": {str(y): dict(counts[y]) for y in (0, 1)},
    }
    return model


def predict_prob(model, text):
    """Probability that the text is a BAD document."""
    a = model["alpha"]
    V = model["V"]
    logp = {}
    for y in (0, 1):
        c = model["counts"][str(y)]
        tot = model["totals"][str(y)]
        lp = math.log(model["prior"][str(y)])
        for f in features(text):
            lp += math.log((c.get(f, 0) + a) / (tot + a * V))
        logp[y] = lp
    m = max(logp.values())
    e0 = math.exp(logp[0] - m)
    e1 = math.exp(logp[1] - m)
    return e1 / (e0 + e1)


def save_model(model, path=MODEL_PATH):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(model, f)


def load_model(path=MODEL_PATH):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
