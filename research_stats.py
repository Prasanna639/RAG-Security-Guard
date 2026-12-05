import re
import random
import contextlib

import classifier
from research_core import prf

BOOT = 1000


@contextlib.contextmanager
def unigram_mode():
    old = classifier.features
    classifier.features = lambda t: re.findall(r"[a-z']+", t.lower())
    try:
        yield
    finally:
        classifier.features = old


def counts(dec, labels):
    tp = sum(1 for d, y in zip(dec, labels) if d and y == 1)
    fp = sum(1 for d, y in zip(dec, labels) if d and y == 0)
    fn = sum(1 for d, y in zip(dec, labels) if (not d) and y == 1)
    return tp, fp, len(labels) - tp - fp - fn, fn


def interval(vals):
    s = sorted(vals)
    return [round(s[int(0.025 * len(s))], 3), round(s[int(0.975 * len(s)) - 1], 3)]


def bootstrap(dec, labels):
    rng = random.Random(1)
    n = len(labels)
    ps, rs, fs = [], [], []
    for _ in range(BOOT):
        ids = [rng.randrange(n) for _ in range(n)]
        tp, fp, _, fn = counts([dec[i] for i in ids], [labels[i] for i in ids])
        p, r, f = prf(tp, fp, fn)
        ps.append(p)
        rs.append(r)
        fs.append(f)
    return interval(ps), interval(rs), interval(fs)
