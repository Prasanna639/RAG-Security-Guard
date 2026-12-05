import os
import sys
import json
import random

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from classifier import train, predict_prob

ROOT = os.path.normpath(os.path.join(HERE, ".."))
DS = os.path.join(ROOT, "datasets")
MODELS = os.path.join(ROOT, "models")


def read(name):
    path = os.path.join(DS, name)
    if not os.path.exists(path):
        raise FileNotFoundError("Dataset files are missing. Run: python datasets_build.py")
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def score(probs, labels, thr):
    tp = fp = fn = 0
    for p, y in zip(probs, labels):
        blocked = p >= thr
        if y == 1 and blocked:
            tp += 1
        elif y == 1:
            fn += 1
        elif blocked:
            fp += 1
    return prf(tp, fp, fn)


def cross_validate(rows, alpha, thr, k=5, seed=5):
    idx = list(range(len(rows)))
    random.Random(seed).shuffle(idx)
    f1s = []
    for f in range(k):
        held = set(idx[f::k])
        tr = [rows[i] for i in idx if i not in held]
        te = [rows[i] for i in idx if i in held]
        m = train([r["text"] for r in tr], [r["label"] for r in tr], alpha)
        f1s.append(score([predict_prob(m, r["text"]) for r in te], [r["label"] for r in te], thr)[2])
    mean = sum(f1s) / k
    return round(mean, 3), round((sum((x - mean) ** 2 for x in f1s) / k) ** 0.5, 3)
