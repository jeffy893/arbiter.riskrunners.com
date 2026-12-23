"""Distributions written as small JSON specs, sampled with numpy.

Both the Event Horizon Monte Carlo and the arbitration damages model use these,
so damages built in an Event Horizon session can feed an arbitration report
unchanged.

Spec forms:
  {"type": "fixed", "value": 5000}
  {"type": "uniform", "low": a, "high": b}
  {"type": "normal", "mean": m, "sd": s, "min": optional, "max": optional}
  {"type": "triangular", "low": a, "mode": c, "high": b}
  {"type": "lognormal", "median": m, "sigma": s}
  {"type": "bernoulli", "p": p, "value": v}                       # v with probability p, else 0
  {"type": "annuity", "monthly": <spec>, "years": n,               # sum over n years of 12 * monthly * share * (1+g)^y
   "share": <spec, optional>, "growth": <spec, optional>}
  {"type": "product", "factors": [<spec>, ...]}
"""
import numpy as np


def sample(spec, rng, n):
    if isinstance(spec, (int, float)):
        return np.full(n, float(spec))
    t = spec["type"]
    if t == "fixed":
        x = np.full(n, float(spec["value"]))
    elif t == "uniform":
        x = rng.uniform(spec["low"], spec["high"], n)
    elif t == "normal":
        x = rng.normal(spec["mean"], spec["sd"], n)
    elif t == "triangular":
        x = rng.triangular(spec["low"], spec["mode"], spec["high"], n)
    elif t == "lognormal":
        x = spec["median"] * np.exp(spec["sigma"] * rng.standard_normal(n))
    elif t == "bernoulli":
        x = np.where(rng.random(n) < spec["p"], float(spec.get("value", 1.0)), 0.0)
    elif t == "annuity":
        monthly = sample(spec["monthly"], rng, n)
        share = sample(spec.get("share", 1.0), rng, n)
        growth = sample(spec.get("growth", 0.0), rng, n)
        x = np.zeros(n)
        for y in range(int(spec["years"])):
            x += monthly * 12 * share * (1 + growth) ** y
    elif t == "product":
        x = np.ones(n)
        for f in spec["factors"]:
            x = x * sample(f, rng, n)
    else:
        raise ValueError("unknown distribution type %r" % t)
    if "min" in spec or "max" in spec:
        x = np.clip(x, spec.get("min", -np.inf), spec.get("max", np.inf))
    return x


def mean(spec):
    """Expected value, by simulation for the composite types."""
    return float(sample(spec, np.random.default_rng(0), 20000).mean())
