"""Stage P3: thread of intent in a 3-axis meaning space (logos, pathos, ethos).

Method from Begin With The End In Mind (2018): each sentence is a vector; the
sum is the straight shot from intent to the stated end; the cumulative path is
what the listener hears. This module uses a small, transparent keyword
lexicon so every score can be traced to words. LinguaLint's semantic primes
are the planned replacement (see .kiro/context.md, section 9.1).
"""
import re

import numpy as np

AXES = ("logos", "pathos", "ethos")

# Stems matched at word start. Kept short and legible on purpose.
LEXICON = {
    "logos": [
        "because", "therefore", "so that", "if ", "then", "directive", "must", "statute", "regulation",
        "law", "case law", "evidence", "document", "notes", "report", "protocol", "count", "proof",
        "prove", "fact", "number", "percent", "dollar", "$", "ruled", "judge", "court", "claim",
        "discretionary", "immunity", "policy", "procedure", "circuit", "district", "jurisdiction",
        "investigation", "timing", "after", "before", "required", "notify",
    ],
    "pathos": [
        "safe", "safety", "afraid", "fear", "family", "threat", "yell", "violence", "violent", "hurt",
        "injur", "damage", "harm", "stress", "hostile", "escalat", "fight", "scared", "health", "pain",
        "loss", "lost",
    ],
    "ethos": [
        "honest", "respect", "never", "responsib", "duty", "should", "need to", "ought",
        "protect", "justice", "trust", "fair", "care", "equal", "truth", "oversight", "promise",
    ],
}

_SPLIT = re.compile(r"(?<=[.!?])\s+")


def parse_turns(text, speakers):
    """Split a transcript where each turn starts with a line that is exactly a speaker name."""
    names = set(speakers)
    turns, who, buf = [], None, []
    for line in text.splitlines():
        s = line.strip()
        if s in names:
            if who is not None and buf:
                turns.append((who, " ".join(buf).strip()))
            who, buf = s, []
        elif s:
            buf.append(s)
    if who is not None and buf:
        turns.append((who, " ".join(buf).strip()))
    return turns


def speaker_text(turns, speaker):
    """Join one speaker's turns in order. Interruptions split sentences across turns; joining repairs most of them."""
    return " ".join(t for w, t in turns if w == speaker)


def sentences(text):
    out = []
    for s in _SPLIT.split(text):
        s = s.strip()
        if len(s.split()) >= 3:
            out.append(s)
    return out


def lexicon(extra=None):
    """The base lexicon plus case-specific stems from a private case frame ('lexicon_extra')."""
    lex = {ax: list(LEXICON[ax]) for ax in AXES}
    for ax, stems in (extra or {}).items():
        lex[ax].extend(stems)
    return lex


def vector(sentence, lex=None):
    lex = lex or LEXICON
    low = " " + sentence.lower() + " "
    v = []
    for ax in AXES:
        n = 0
        for stem in lex[ax]:
            if stem.startswith("$") or stem.endswith(" ") or " " in stem:
                n += low.count(stem)
            else:
                n += len(re.findall(r"\b" + re.escape(stem), low))
        v.append(float(n))
    return np.array(v)


def thread(sents, lex=None):
    """Vectors for sentences with at least one hit. Sentences with no hits are glue and are dropped."""
    kept, vecs = [], []
    for s in sents:
        v = vector(s, lex)
        if v.sum() > 0:
            kept.append(s)
            vecs.append(v)
    return kept, (np.array(vecs) if vecs else np.zeros((0, 3)))


def metrics(V):
    if len(V) == 0:
        return None
    S = V.sum(axis=0)
    Sn = float(np.linalg.norm(S))
    u = S / Sn if Sn else S
    P = np.cumsum(V, axis=0)
    along = P @ u
    perp = P - np.outer(along, u)
    dev = np.linalg.norm(perp, axis=1)
    norms = np.linalg.norm(V, axis=1)
    cosang = np.clip((V @ u) / np.where(norms == 0, 1, norms), -1, 1)
    ang = np.degrees(np.arccos(cosang))
    counts = {
        "forward": int((ang <= 45).sum()),
        "orthogonal": int(((ang > 45) & (ang <= 135)).sum()),
        "reverse": int((ang > 135).sum()),
    }
    share = S / S.sum() if S.sum() else S
    return {
        "summary": S, "straight": Sn, "path": float(norms.sum()),
        "tortuosity": float(norms.sum() / Sn) if Sn else float("nan"),
        "progress": along / Sn if Sn else along, "deviation": dev,
        "max_dev": float(dev.max()), "angles": ang, "counts": counts,
        "share": dict(zip(AXES, [float(x) for x in share])),
    }


def angle_between(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if not na or not nb:
        return float("nan")
    return float(np.degrees(np.arccos(np.clip(a @ b / (na * nb), -1, 1))))


def clusters(V, size=7):
    """Axis shares per block of `size` kept sentences (the paper's seven-sentence unit)."""
    out = []
    for i in range(0, len(V), size):
        blk = V[i:i + size].sum(axis=0)
        tot = blk.sum()
        out.append(blk / tot if tot else blk)
    return np.array(out)
