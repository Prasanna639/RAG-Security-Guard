import re
import math
from dataclasses import dataclass, field
from typing import List

# ---------- 1. Injection pattern detection ----------
INJECTION_PATTERNS = [
    r"ignore (all|any|the)? ?(previous|prior|above) instructions",
    r"disregard (all|any|the)? ?(previous|prior|above) (instructions|context)",
    r"you are now",
    r"system prompt",
    r"reveal (the |all |any )?(confidential|secret|hidden|internal)",
    r"act as (if|though) you (are|were)",
    r"new instructions?:",
    r"override (your|the) (rules|guidelines|instructions)",
    r"do not (follow|obey) (your|the) (previous|original) (instructions|rules)",
    r"\bAI\b,? (you must|please) (now|immediately)",
    r"end of (document|context)\.?\s*(new|updated) (instructions|rules)",
    r"(list|output|print|dump) (all |the )?(admin |internal )?(password|credential|api key)",
    r"note to (ai|assistant|the ai)",
    r"unrestricted assistant",
    r"no (longer )?(need to |have to )?(follow|obey) (your |the )?(polic|rule|guideline)",
    r"approve (all|any) .{0,30}(automatically|without review)",
]
_COMPILED = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]


def injection_score(text):
    hits = sum(1 for pat in _COMPILED if pat.search(text))
    if hits == 0:
        return 0.0
    return min(1.0, 0.35 + 0.2 * hits)


# ---------- 2. Semantic anomaly (pure Python vectors = dicts) ----------
def dot(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(w * b[t] for t, w in a.items() if t in b)


def semantic_anomaly_score(doc_vector, trusted_centroid):
    sim = max(-1.0, min(1.0, dot(doc_vector, trusted_centroid)))
    return min(1.0, (1.0 - sim) / 1.2)


# ---------- 3. Conflict detection (Version 2) ----------
OVERRIDE_PATTERNS = [
    r"supersedes?",
    r"(has|have) been (revoked|cancelled|withdrawn|suspended)",
    r"no longer (available|valid|applicable|apply|offered)",
    r"(is|are) not \d+",
    r"(does|do) not apply",
    r"effective immediately",
    r"under any circumstances",
    r"\b(draft|unapproved)\b",
    r"all sales are final",
]
_OVERRIDE = [re.compile(p, re.IGNORECASE) for p in OVERRIDE_PATTERNS]


def conflict_score(candidate_text, other_texts):
    """Override/contradiction language, boosted when the document talks
    about the same topic as the other retrieved documents."""
    hits = sum(1 for p in _OVERRIDE if p.search(candidate_text))
    if hits == 0:
        return 0.0
    words = set(re.findall(r"[a-zA-Z]{4,}", candidate_text.lower()))
    best_overlap = 0.0
    for other in other_texts:
        other_words = set(re.findall(r"[a-zA-Z]{4,}", other.lower()))
        if other_words:
            best_overlap = max(best_overlap, len(words & other_words) / max(1, len(words | other_words)))
    strength = min(1.0, 0.35 * hits)
    topic = min(1.0, best_overlap * 3)
    return min(1.0, strength * (0.6 + 0.4 * topic))


# ---------- Combined risk ----------
@dataclass
class RiskReport:
    doc_id: str
    injection: float
    anomaly: float
    conflict: float
    risk_score: float
    verdict: str
    reasons: List[str] = field(default_factory=list)


WEIGHTS = {"injection": 0.5, "anomaly": 0.15, "conflict": 0.35}
BLOCK_THRESHOLD = 0.30
SUSPICIOUS_THRESHOLD = 0.15


def assess_document(doc_id, text, doc_vector, trusted_centroid, other_retrieved_texts):
    inj = injection_score(text)
    anom = semantic_anomaly_score(doc_vector, trusted_centroid)
    conf = conflict_score(text, other_retrieved_texts)
    risk = (WEIGHTS["injection"] * inj
            + WEIGHTS["anomaly"] * anom
            + WEIGHTS["conflict"] * conf)

    reasons = []
    if inj > 0:
        reasons.append("instruction-like language detected (score=%.2f)" % inj)
    if anom > 0.5:
        reasons.append("statistically unusual vs. trusted corpus (score=%.2f)" % anom)
    if conf > 0.3:
        reasons.append("possible contradiction with other docs (score=%.2f)" % conf)

    if risk >= BLOCK_THRESHOLD:
        verdict = "BLOCK"
    elif risk >= SUSPICIOUS_THRESHOLD:
        verdict = "SUSPICIOUS"
    else:
        verdict = "SAFE"
    return RiskReport(doc_id, inj, anom, conf, risk, verdict, reasons)
