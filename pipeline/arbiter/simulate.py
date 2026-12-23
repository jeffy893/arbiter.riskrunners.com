"""Stage P5: simulation.

- screen_counts: samples each count's typed unknowns, runs the FTCA rules
  (vectorized mirror of rules_ftca.screen), then the merits.
- damages: the component model (lost earning capacity, care, non-economic).
- run: one Monte Carlo of the whole case, including the "echo" effect of
  dismissed counts used as evidence, apportionment and the SF-95 cap.
- sensitivity: how the expected recovery moves with each typed unknown.
- lanchester: procedural attrition between an individual and an institution.

Every probability is a placeholder unless the case frame marks it stated.
"""
import numpy as np

from reportkit import dist

from .rules_ftca import INPUT_LABELS, INPUTS


def screen_vec(b):
    """Vectorized CountScreen. b maps each name in INPUTS to a boolean array."""
    cognizable = b["private_person_analog"] & b["presented_to_agency"]
    df = (b["conduct_involves_judgment"] & b["judgment_policy_grounded"]) & ~b["directive_prescribes_course"]
    it = b["arises_out_of_listed_tort"] & ~b["independent_duty"]
    survives = cognizable & ~df & ~it
    return {"cognizable": cognizable, "discretionary_bar": df, "intentional_tort_bar": it, "survives": survives}


def _sample_inputs(rng, p, n):
    out = {}
    for name in INPUTS:
        key = INPUT_LABELS[name][1]
        out[name] = rng.random(n) < float(p.get(key, 0.5))
    return out


def tri(rng, abc, n):
    a, b, c = abc
    return rng.triangular(a, b, c, n)


def damages(rng, dm, years, n):
    """Damages if liable. Either a list of named components (dist specs, as written by an Event Horizon
    Monte Carlo) or the built-in earnings + care + non-economic model."""
    if dm.get("components"):
        out = {c["name"]: dist.sample(c["dist"], rng, n) for c in dm["components"]}
        out["total"] = sum(out.values())
        return out
    monthly = np.clip(rng.normal(dm["monthly_income_mean"], dm["monthly_income_sd"], n), 600, 1600)
    part = rng.uniform(dm["participation_low"], dm["participation_high"], n)
    col = rng.uniform(dm["col_low"], dm["col_high"], n)
    care = tri(rng, dm["care_monthly_tri"], n)
    cg = rng.uniform(dm["care_growth_low"], dm["care_growth_high"], n)
    lost = np.zeros(n)
    care_total = np.zeros(n)
    for y in range(int(years)):
        lost += monthly * 12 * part * (1 + col) ** y
        care_total += care * 12 * (1 + cg) ** y
    non_econ = tri(rng, dm["non_economic_tri"], n)
    return {"lost_earnings": lost, "care": care_total, "non_economic": non_econ,
            "total": lost + care_total + non_econ}


def run(frame, n=20000, seed=None, override=None):
    """One Monte Carlo of the case. override = {(count_id, key): p} or {("fault", None): mean}."""
    override = override or {}
    rng = np.random.default_rng(frame["meta"].get("seed", 7) if seed is None else seed)
    counts = frame["counts"]
    lead = counts[0]
    echo = frame.get("echo", {"boost_per_admitted_count": 0.0, "cap": 1.0})
    res = {"counts": {}}

    # 1. screening, per count
    scr = {}
    for c in counts:
        p = dict(c["p"])
        for (cid, key), val in override.items():
            if cid == c["id"]:
                p[key] = val
        b = _sample_inputs(rng, p, n)
        s = screen_vec(b)
        fell = np.where(~b["presented_to_agency"], "exhaustion",
               np.where(~b["private_person_analog"], "no private-person analog",
               np.where(s["discretionary_bar"], "discretionary function",
               np.where(s["intentional_tort_bar"], "intentional tort", "survives"))))
        scr[c["id"]] = {"s": s, "p": p, "fell": fell}

    # 2. echo: dismissed later counts offered as evidence on the lead count
    admitted = np.zeros(n)
    for c in counts[1:]:
        if c.get("echo_of") != lead["id"]:
            continue
        dismissed = ~scr[c["id"]]["s"]["survives"]
        usable = rng.random(n) < float(scr[c["id"]]["p"].get("usable_as_evidence", 0.0))
        admitted += (dismissed & usable)
    boost = np.minimum(admitted * echo["boost_per_admitted_count"], 1.0)

    # 3. merits
    liable = {}
    for c in counts:
        p = scr[c["id"]]["p"]
        pb = np.full(n, float(p["breach_proof"]))
        if c["id"] == lead["id"]:
            pb = np.minimum(pb + boost, echo["cap"])
        breach = rng.random(n) < pb
        cause = rng.random(n) < float(p["causation"])
        liable[c["id"]] = scr[c["id"]]["s"]["survives"] & breach & cause
        fell = scr[c["id"]]["fell"]
        res["counts"][c["id"]] = {
            "name": c["name"],
            "p_survive": float(scr[c["id"]]["s"]["survives"].mean()),
            "p_liable": float(liable[c["id"]].mean()),
            "fell_on": {k: float((fell == k).mean()) for k in
                        ["survives", "exhaustion", "no private-person analog", "discretionary function", "intentional tort"]},
        }
    res["echo_mean_admitted"] = float(admitted.mean())
    res["echo_mean_boost"] = float(boost.mean())

    # 4. damages, apportionment, cap
    dm = frame["damages_model"]
    D = damages(rng, dm, frame["amounts"]["horizon_years"], n)
    a, b2 = dm["us_fault_share_beta"]
    fault = rng.beta(a, b2, n)
    if ("fault", None) in override:
        m = override[("fault", None)]
        k = a + b2
        fault = rng.beta(m * k, (1 - m) * k, n)
    minor = np.zeros(n)
    for c in counts[1:]:
        minor += liable[c["id"]] * tri(rng, dm["minor_count_award_tri"], n)
    comp = np.where(liable[lead["id"]], D["total"], 0.0) + minor
    share = np.where(liable[lead["id"]], fault, 1.0)
    apportioned = comp * share
    cap = float(frame["amounts"]["sum_certain_sf95"])
    award = np.minimum(apportioned, cap)
    res["p_any_recovery"] = float((award > 0).mean())
    res["p_lead_liable"] = float(liable[lead["id"]].mean())
    res["p_capped"] = float((apportioned > cap).mean())
    res["award"] = award
    res["damages_if_liable"] = D["total"]
    res["components_mean"] = {k: float(v.mean()) for k, v in D.items()}
    res["fault_mean"] = float(fault.mean())

    # 5. costs and settlement zone
    co = frame["costs"]
    cp = tri(rng, co["plaintiff_hours"], n) * co["plaintiff_hour_value"] + tri(rng, co["plaintiff_out_of_pocket"], n)
    cd = tri(rng, co["defense_hours"], n) * co["defense_hour_cost"]
    res["plaintiff_net"] = award - cp
    res["mean_award"] = float(award.mean())
    res["mean_cost_p"] = float(cp.mean())
    res["mean_cost_d"] = float(cd.mean())
    res["zone_low"] = float(award.mean() - cp.mean())
    res["zone_high"] = float(award.mean() + cd.mean())
    q = np.percentile(award, [5, 25, 50, 75, 95])
    res["award_q"] = dict(zip(["p5", "p25", "p50", "p75", "p95"], [float(x) for x in q]))
    pos = award[award > 0]
    res["award_if_any_q"] = dict(zip(["p10", "p50", "p90"], [float(x) for x in np.percentile(pos, [10, 50, 90])])) if len(pos) else {}
    dq = np.percentile(D["total"], [10, 50, 90])
    res["damages_q"] = dict(zip(["p10", "p50", "p90"], [float(x) for x in dq]))
    res["p_damages_ge_demand"] = float((D["total"] >= frame["amounts"]["demand"]).mean())
    return res


def sensitivity(frame, n=8000, delta=0.15):
    """Expected award when each lead-count unknown (and the fault share) moves by +/- delta.
    Same seed for every run, so differences come from the input, not the dice."""
    lead = frame["counts"][0]
    base = run(frame, n=n)["mean_award"]
    rows = []
    keys = [k for k in lead["p"] if k not in ("usable_as_evidence",)]
    for k in keys:
        p0 = float(lead["p"][k])
        lo = run(frame, n=n, override={(lead["id"], k): max(0.0, p0 - delta)})["mean_award"]
        hi = run(frame, n=n, override={(lead["id"], k): min(1.0, p0 + delta)})["mean_award"]
        rows.append({"key": k, "p": p0, "low": lo, "high": hi, "swing": abs(hi - lo)})
    a, b = frame["damages_model"]["us_fault_share_beta"]
    m = a / float(a + b)
    lo = run(frame, n=n, override={("fault", None): max(0.05, m - delta)})["mean_award"]
    hi = run(frame, n=n, override={("fault", None): min(0.95, m + delta)})["mean_award"]
    rows.append({"key": "us_fault_share", "p": m, "low": lo, "high": hi, "swing": abs(hi - lo)})
    rows.sort(key=lambda r: -r["swing"])
    return base, rows


def lanchester(att, grid=101):
    """Generalized Lanchester strength. Exponent n runs from 2 (square law, open field)
    to 1 (linear law, one-on-one bottleneck): n = 2 - bottleneck_share.
    A side's fighting strength is effectiveness * capacity ** n.
    Returns the strength ratio (plaintiff / defense) across bottleneck shares, and the
    effectiveness multiple the plaintiff needs to stand even."""
    P, D = float(att["plaintiff_capacity"]), float(att["defense_capacity"])
    a, b = float(att["plaintiff_effectiveness"]), float(att["defense_effectiveness"])
    s = np.linspace(0, 1, grid)
    nexp = 2 - s
    ratio = (a * P ** nexp) / (b * D ** nexp)
    needed = (b / 1.0) * (D / P) ** nexp
    s0 = float(att["bottleneck_share"])
    n0 = 2 - s0
    return {
        "s": s, "ratio": ratio, "needed": needed,
        "s0": s0, "ratio0": float((a * P ** n0) / (b * D ** n0)), "needed0": float(b * (D / P) ** n0),
        "square_needed": float(b * (D / P) ** 2), "linear_needed": float(b * (D / P)),
        "effectiveness": a, "capacity_ratio": D / P,
        "s_even": _solve_even(a, b, P, D),
    }


def _solve_even(a, b, P, D):
    """Bottleneck share at which strengths are equal, if one exists in [0, 1]."""
    # a P^n = b D^n  ->  n = ln(a/b) / ln(D/P)
    if D == P:
        return None
    n = np.log(a / b) / np.log(D / P)
    s = 2 - n
    return float(s) if 0 <= s <= 1 else None
