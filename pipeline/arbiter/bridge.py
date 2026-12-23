"""Bridge: Event Horizon results -> arbitration inputs.

An arbitration frame may carry an "event_horizon_link" block:

  "event_horizon_link": {
    "results": "event-horizon-results.json",     # relative to the frame
    "lead_count": "C1",
    "breach_proof": {"technique": "bowtie", "correlation": 0.5},
    "causation":    {"technique": "escalation"},
    "damages":      {"technique": "damages"}
  }

Each mapping is optional. The formulas are deliberately simple and printed in the report:

breach_proof   From the bow tie: required barriers that failed, each with an evidence
               strength (document 0.9, stated 0.6, inferred 0.35). Breach is proven if at
               least one failure is proven. Failures share causes, so n failures count as
               n_eff = n / (1 + rho (n - 1)) independent ones:
                   p = 1 - (1 - mean strength) ** n_eff
               With no failed required barrier, p = 0.05.
causation      From the Markov model: the share of the harm that the failed controls account
               for, (P(harm) - P(harm | controls working)) / P(harm), times an optional
               "weight": the share of the claimed harm that runs through the modeled
               pathway (default 1.0). A Markov chain models one pathway; say how much of
               the claim it covers rather than letting it stand for all of it.
damages        The Monte Carlo components are used as the damages model unchanged.
"""
import copy
import json
import os

EVIDENCE = {"document": 0.9, "stated": 0.6, "inferred": 0.35}


def breach_from_bow_tie(results, rho=0.5):
    ev = [EVIDENCE.get(e, 0.35) for e in results.get("failed_evidence", [])]
    n = len(ev)
    if n == 0:
        return 0.05, "No required barrier failed in the bow tie; floor of 5%."
    mean = sum(ev) / n
    n_eff = n / (1 + rho * (n - 1))
    p = 1 - (1 - mean) ** n_eff
    return p, ("%d required barriers failed (mean evidence strength %.2f); with correlation %.2f they count as %.2f independent "
               "failures: 1 - (1 - %.2f)^%.2f = %.2f." % (n, mean, rho, n_eff, mean, n_eff, p))


def causation_from_markov(results, weight=1.0):
    if "attributable_fraction" not in results:
        raise ValueError("the Markov technique needs a harm_state and matrix_with_controls to supply causation")
    af = results["attributable_fraction"]
    how = ("P(%s) is %.0f%% as things went and %.0f%% with the controls working, so the failed controls account for "
           "(%.2f - %.2f) / %.2f = %.2f of the harm." % (results["harm_state"], 100 * results["p_harm"], 100 * results["p_harm_with_controls"],
                                                     results["p_harm"], results["p_harm_with_controls"], results["p_harm"], af))
    if weight != 1.0:
        how += " The modeled pathway covers %.0f%% of the claimed harm, so causation = %.2f x %.2f = %.2f." % (100 * weight, af, weight, af * weight)
    return af * weight, how


def load(frame, frame_dir):
    link = frame.get("event_horizon_link")
    if not link:
        return None
    path = link["results"]
    if not os.path.isabs(path):
        path = os.path.join(frame_dir, path)
    if not os.path.exists(path):
        print("warning: %s not found; run the Event Horizon report first. Using the frame's own inputs." % path)
        return None
    with open(path) as fh:
        return json.load(fh)


def apply(frame, eh):
    """Return (new_frame, provenance). provenance: list of dicts {key, count, old, new, how}."""
    link = frame.get("event_horizon_link") or {}
    if not eh or not link:
        return frame, []
    f = copy.deepcopy(frame)
    tech = eh["techniques"]
    lead_id = link.get("lead_count", f["counts"][0]["id"])
    lead = next(c for c in f["counts"] if c["id"] == lead_id)
    prov = []

    def get(name):
        t = link[name]["technique"]
        if t not in tech:
            raise KeyError("event_horizon_link.%s.technique %r not found in the Event Horizon results (have %s)" % (name, t, ", ".join(tech)))
        return tech[t]

    if "breach_proof" in link:
        t = get("breach_proof")
        p, how = breach_from_bow_tie(t["results"], link["breach_proof"].get("correlation", 0.5))
        prov.append({"key": "breach_proof", "count": lead_id, "old": lead["p"].get("breach_proof"), "new": p, "how": how,
                     "source": t["spec"].get("title", "bow tie")})
        lead["p"]["breach_proof"] = p
    if "causation" in link:
        t = get("causation")
        p, how = causation_from_markov(t["results"], link["causation"].get("weight", 1.0))
        prov.append({"key": "causation", "count": lead_id, "old": lead["p"].get("causation"), "new": p, "how": how,
                     "source": t["spec"].get("title", "Markov")})
        lead["p"]["causation"] = p
    if "damages" in link:
        t = get("damages")
        comps = t["spec"]["components"]
        f["damages_model"] = dict(f.get("damages_model", {}))
        f["damages_model"]["components"] = comps
        prov.append({"key": "damages", "count": None, "old": None, "new": t["results"]["p50"],
                     "how": "The Monte Carlo components (%s) are the damages model. Their median total is %s."
                            % (", ".join(c["name"] for c in comps), "${:,.0f}".format(t["results"]["p50"])),
                     "source": t["spec"].get("title", "Monte Carlo")})
    used = []
    for name in ("breach_proof", "causation", "damages"):
        if name in link and link[name]["technique"] not in used:
            used.append(link[name]["technique"])
    f["_event_horizon"] = {"meta": eh.get("meta", {}), "used": [dict(tech[k], id=k) for k in used]}
    f["_provenance"] = prov
    return f, prov
