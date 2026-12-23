"""ISO 31010 and Street-Fighting Mathematics techniques.

Every technique has the same shape:
    compute(spec) -> results (plain numbers, JSON-safe)
    draw(spec, results, path) -> path to a PNG
`spec` is one entry of the frame's "techniques" list. The analyst writes the spec
from the transcript; the code does the arithmetic and the chart.
"""
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon  # noqa: E402

from reportkit import dist  # noqa: E402
from reportkit.kit import AMBER, BLUE, CREAM, EARTH, GOLD, GREEN, GREY, INK, RED, SAND, money  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#cfc6bb",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": CREAM, "axes.facecolor": CREAM, "savefig.facecolor": CREAM})

W = lambda s, n: "\n".join(textwrap.wrap(str(s), n))  # noqa: E731
EVIDENCE = {"document": 0.9, "stated": 0.6, "inferred": 0.35}


def _save(fig, path):
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def _title(spec):
    return spec.get("title") or spec["type"].replace("_", " ").title()


# ---------------------------------------------------------------- bow tie
def bow_tie_compute(s):
    def stats(items):
        req = [b for b in items if b.get("required")]
        failed = [b for b in req if b.get("status") == "failed"]
        return {"n": len(items), "required": len(req), "required_failed": len(failed),
                "failed": [b["label"] for b in failed],
                "evidence": [b.get("evidence", "inferred") for b in failed]}
    pre, rea = stats(s.get("preventive", [])), stats(s.get("reactive", []))
    return {"preventive": pre, "reactive": rea,
            "required_failed": pre["required_failed"] + rea["required_failed"],
            "required": pre["required"] + rea["required"],
            "failed_labels": pre["failed"] + rea["failed"],
            "failed_evidence": pre["evidence"] + rea["evidence"]}


def bow_tie_draw(s, r, path):
    th, pre, rea, co = s.get("threats", []), s.get("preventive", []), s.get("reactive", []), s.get("consequences", [])
    rows = max(len(th), len(pre), len(rea), len(co), 3)
    H = rows * 9 + 18
    fig, ax = plt.subplots(figsize=(15, 0.62 * rows + 3.2))
    ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, H)
    ax.text(50, H - 2, _title(s), ha="center", fontsize=12, fontweight="bold", color=INK)
    ys = lambda k, n: [H - 12 - (i + 0.5) * (H - 22) / n for i in range(n)]  # noqa: E731
    mid = (H - 12 + 10) / 2

    def box(x, y, w, h, txt, fc, ec=INK, tc="white", lw=0.8):
        ax.add_patch(FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0.25,rounding_size=0.8", fc=fc, ec=ec, lw=lw))
        ax.text(x + w / 2, y, txt, ha="center", va="center", fontsize=7, color=tc, linespacing=1.2)

    for x, t in [(10, "THREATS"), (33, "PREVENTIVE BARRIERS"), (78, "REACTIVE BARRIERS"), (94, "CONSEQUENCES")]:
        ax.text(x, H - 8, t, ha="center", fontsize=8.5, fontweight="bold", color=GOLD)
    bh = min(7.0, (H - 22) / rows * 0.8)
    for t, y in zip(th, ys(0, len(th))):
        lab = t["label"] + ("  (~%d%%)" % round(100 * t["p"]) if "p" in t else "")
        box(2, y, 16, bh, W(lab, 24), "#8a6d08")
        ax.plot([18.3, 24.4], [y, y], color=INK, lw=0.7)

    def barrier(b, x, y):
        st = b.get("status", "unknown")
        fc = {"failed": RED, "held": GREEN}.get(st, GREY)
        mark = {"failed": "  ✗", "held": "  ✓"}.get(st, "  ?")
        req = "" if not b.get("required") else " [required]"
        box(x, y, 17, bh, W(b["label"] + req, 26) + mark, fc)

    for b, y in zip(pre, ys(0, len(pre))):
        barrier(b, 24.5, y)
        ax.plot([41.8, 46.5], [y, mid], color=INK, lw=0.7)
    ax.add_patch(Polygon([[46, mid], [51, mid + 9], [62, mid + 9], [67, mid], [62, mid - 9], [51, mid - 9]], closed=True, fc=INK, ec=INK))
    ax.text(56.5, mid + 4.2, "TOP EVENT", ha="center", fontsize=8, fontweight="bold", color="white")
    ax.text(56.5, mid - 1.2, W(s.get("top_event", ""), 22), ha="center", va="center", fontsize=7.2, color="white")
    for b, y in zip(rea, ys(0, len(rea))):
        barrier(b, 70, y)
        ax.plot([67, 69.9], [mid, y], color=INK, lw=0.7)
        ax.plot([87.2, 88.6], [y, y], color=INK, lw=0.6)
    for c, y in zip(co, ys(0, len(co))):
        box(88.6, y, 11.2, bh, W(c["label"], 16), AMBER)
    foot = s.get("escalation_factors")
    if foot:
        box(2, 5, 96, 7, W("ESCALATION FACTORS: " + foot, 170), SAND, ec=GOLD, tc=INK)
    ax.text(98, H - 2, "✓ held   ✗ failed   ? unknown", ha="right", fontsize=7.5, color=EARTH)
    return _save(fig, path)


# ---------------------------------------------------------------- decision tree
def decision_tree_compute(s):
    out = {"options": [], "best": None}
    for o in s["options"]:
        tot_p = sum(b["p"] for b in o["outcomes"])
        if abs(tot_p - 1) > 1e-6:
            raise ValueError("decision tree option %r: outcome probabilities sum to %.3f, not 1" % (o["name"], tot_p))
        ev = sum(b["p"] * b["value"] for b in o["outcomes"])
        out["options"].append({"name": o["name"], "ev": ev})
    best = max(out["options"], key=lambda x: x["ev"])
    out["best"] = best["name"]
    out["gap"] = best["ev"] - sorted(x["ev"] for x in out["options"])[-2] if len(out["options"]) > 1 else 0.0
    return out


def decision_tree_draw(s, r, path):
    unit = s.get("unit", "$")
    fmt = (lambda v: money(v)) if unit == "$" else (lambda v: "%+.1f %s" % (v, unit))
    opts = s["options"]
    spans = [max(len(o["outcomes"]), 2) for o in opts]
    nleaf = sum(spans)
    fig, ax = plt.subplots(figsize=(12, 0.5 * nleaf + 1.8))
    ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, nleaf + 1)
    ax.text(5, nleaf + 0.7, _title(s), ha="center", fontsize=11, fontweight="bold", color=INK)
    ax.add_patch(FancyBboxPatch((0.1, nleaf / 2 - 0.35), 1.2, 0.7, boxstyle="round,pad=0.05", fc=GOLD, ec=INK))
    ax.text(0.7, nleaf / 2, W(s.get("decision", "DECIDE"), 14), ha="center", va="center", fontsize=7.5, color="white", fontweight="bold")
    y0 = nleaf
    for o, ro, span in zip(opts, r["options"], spans):
        n = len(o["outcomes"])
        yc = y0 - span / 2
        best = ro["name"] == r["best"]
        col = GREEN if best else BLUE
        ax.plot([1.3, 2.4], [nleaf / 2, yc], color=INK, lw=1.1)
        ax.add_patch(FancyBboxPatch((2.4, yc - 0.3), 2.0, 0.6, boxstyle="round,pad=0.05", fc=col, ec=INK))
        ax.text(3.4, yc, W(o["name"], 22), ha="center", va="center", fontsize=7.6, color="white", fontweight="bold")
        ax.text(3.4, yc + 0.48, "EV " + fmt(ro["ev"]), ha="center", fontsize=9, fontweight="bold", color=col)
        for k, b in enumerate(o["outcomes"]):
            ly = yc + (n - 1) / 2 - k
            ax.plot([4.4, 5.1], [yc, ly], color=GREY, lw=0.9)
            ax.text(5.2, ly, W(b["label"], 46), va="center", fontsize=7.2, color=INK)
            ax.text(8.25, ly, "p = %.2f" % b["p"], va="center", fontsize=7.2, color=EARTH)
            ax.text(9.5, ly, fmt(b["value"]), va="center", ha="right", fontsize=8, fontweight="bold",
                    color=GREEN if b["value"] >= ro["ev"] else RED)
        y0 -= span
    return _save(fig, path)


# ---------------------------------------------------------------- monte carlo
def monte_carlo_compute(s):
    rng = np.random.default_rng(s.get("seed", 7))
    n = int(s.get("runs", 20000))
    comps = {c["name"]: dist.sample(c["dist"], rng, n) for c in s["components"]}
    total = sum(comps.values())
    q = np.percentile(total, [10, 50, 90])
    r = {"runs": n, "p10": float(q[0]), "p50": float(q[1]), "p90": float(q[2]), "mean": float(total.mean()),
         "components_mean": {k: float(v.mean()) for k, v in comps.items()}, "thresholds": []}
    for t in s.get("thresholds", []):
        r["thresholds"].append({"label": t["label"], "value": t["value"], "p_at_or_above": float((total >= t["value"]).mean()),
                                "percentile": float((total < t["value"]).mean())})
    r["_samples"] = total
    return r


def monte_carlo_draw(s, r, path):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4), gridspec_kw={"width_ratios": [1.5, 1]})
    a1.hist(r["_samples"], bins=60, color=BLUE, alpha=0.85, edgecolor=CREAM)
    for key, col, ls in (("p10", EARTH, ":"), ("p50", GREEN, "--"), ("p90", EARTH, ":")):
        a1.axvline(r[key], color=col, ls=ls, lw=1.5, label="%s %s" % (key.upper(), money(r[key])))
    for t in r["thresholds"]:
        a1.axvline(t["value"], color=RED, lw=2, label="%s %s" % (t["label"], money(t["value"])))
    a1.set_yticks([]); a1.legend(frameon=False, fontsize=7.5)
    a1.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: "$%.0fk" % (x / 1000)))
    a1.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
    a1.set_title("%s (%s runs)" % (_title(s), "{:,}".format(r["runs"])), fontsize=10, loc="left")
    cm = r["components_mean"]
    names = list(cm)
    a2.barh(range(len(names))[::-1], [cm[k] for k in names], color=GOLD)
    a2.set_yticks(range(len(names))[::-1]); a2.set_yticklabels([W(k, 22) for k in names], fontsize=8)
    a2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: "$%.0fk" % (x / 1000)))
    a2.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4))
    a2.set_title("Mean by component", fontsize=10, loc="left")
    fig.tight_layout()
    return _save(fig, path)


# ---------------------------------------------------------------- markov
def _markov_run(P, v0, steps):
    P = np.array(P, float); v = np.array(v0, float)
    if not np.allclose(P.sum(axis=1), 1):
        raise ValueError("markov: every row of the transition matrix must sum to 1")
    out = [v]
    for _ in range(steps):
        v = v @ P
        out.append(v)
    return np.array(out)


def markov_compute(s):
    st = s["states"]
    steps = int(s.get("steps", 12))
    v0 = s.get("initial") or [1.0 if i == st.index(s.get("start", st[0])) else 0.0 for i in range(len(st))]
    T = _markov_run(s["matrix"], v0, steps)
    r = {"steps": steps, "final": dict(zip(st, [float(x) for x in T[-1]])), "_T": T}
    h = s.get("harm_state")
    if h:
        hi = st.index(h)
        r["harm_state"] = h
        r["p_harm"] = float(T[-1, hi])
        if s.get("matrix_with_controls"):
            T2 = _markov_run(s["matrix_with_controls"], v0, steps)
            r["_T2"] = T2
            r["p_harm_with_controls"] = float(T2[-1, hi])
            # share of the harm the failed controls account for (probability of causation)
            r["attributable_fraction"] = float(max(0.0, (r["p_harm"] - r["p_harm_with_controls"]) / r["p_harm"])) if r["p_harm"] > 0 else 0.0
    return r


def markov_draw(s, r, path):
    st = s["states"]
    cols = [GREEN, EARTH, GOLD, AMBER, RED, INK, BLUE, GREY][:len(st)]
    has2 = "_T2" in r
    fig, axs = plt.subplots(1, 2 if has2 else 1, figsize=(12 if has2 else 8, 4))
    axs = np.atleast_1d(axs)
    x = np.arange(r["steps"] + 1)
    axs[0].stackplot(x, r["_T"].T, labels=st, colors=cols, alpha=0.88)
    axs[0].set_ylim(0, 1); axs[0].set_xlim(0, r["steps"]); axs[0].set_xlabel(s.get("step_label", "Step"))
    axs[0].set_title(s.get("title_without", "As things went"), fontsize=10, loc="left")
    axs[0].legend(fontsize=7, loc="upper left", frameon=False)
    if has2:
        axs[1].stackplot(x, r["_T2"].T, labels=st, colors=cols, alpha=0.88)
        axs[1].set_ylim(0, 1); axs[1].set_xlim(0, r["steps"]); axs[1].set_xlabel(s.get("step_label", "Step"))
        axs[1].set_title(s.get("title_with", "With the controls working"), fontsize=10, loc="left")
    fig.suptitle(_title(s), fontsize=11, fontweight="bold", color=INK, y=1.02)
    fig.tight_layout()
    return _save(fig, path)


# ---------------------------------------------------------------- LOPA
def lopa_compute(s):
    f = [float(s["initiating_frequency"])]
    for L in s["layers"]:
        f.append(f[-1] * float(L["pfd"]))
    tgt = s.get("target")
    return {"frequencies": f, "residual": f[-1], "rrf": f[0] / f[-1] if f[-1] else float("inf"),
            "meets_target": (f[-1] <= tgt * (1 + 1e-9)) if tgt else None, "target": tgt}


def lopa_draw(s, r, path):
    fig, ax = plt.subplots(figsize=(10, 4))
    labs = ["Initiating"] + [W(L["label"], 14) for L in s["layers"]]
    ax.bar(range(len(r["frequencies"])), r["frequencies"], color=[RED] + [BLUE] * len(s["layers"]), width=0.6)
    ax.set_yscale("log")
    if r["target"]:
        ax.axhline(r["target"], color=GREEN, ls="--", lw=2)
        ax.text(len(labs) - 0.5, r["target"] * 1.3, "target %.0e" % r["target"], ha="right", fontsize=8, color=GREEN)
    for i, f in enumerate(r["frequencies"]):
        ax.text(i, f * 1.25, "%.1e" % f, ha="center", fontsize=8)
    ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs, fontsize=7.5)
    ax.set_ylabel(s.get("unit", "events per year") + " (log)")
    ax.set_title(_title(s), fontsize=11, loc="left")
    return _save(fig, path)


# ---------------------------------------------------------------- ishikawa
def ishikawa_compute(s):
    return {"categories": len(s["categories"]), "causes": sum(len(c["causes"]) for c in s["categories"])}


def ishikawa_draw(s, r, path):
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.text(50, 97, _title(s), ha="center", va="top", fontsize=13, fontweight="bold", color=INK)
    ax.annotate("", xy=(83, 50), xytext=(6, 50), arrowprops=dict(arrowstyle="-|>", color="#5d4037", lw=3))
    ax.text(91, 50, W(s["effect"], 14), ha="center", va="center", fontsize=8.5, fontweight="bold", color="white",
            bbox=dict(boxstyle="round,pad=0.5", facecolor=BLUE, edgecolor="#1a6080"))
    cats = s["categories"][:6]
    xs = [22, 44, 66]
    for k, c in enumerate(cats):
        x = xs[k % 3]
        d = 1 if k < 3 else -1
        ye = 50 + d * 34
        ax.plot([x, x - 12], [50, ye], color="#5d4037", lw=1.8)
        ax.text(x - 12, ye + d * 1.5, c["name"].upper(), ha="center", va="bottom" if d > 0 else "top", fontsize=9, fontweight="bold",
                color=BLUE, bbox=dict(boxstyle="round,pad=0.3", facecolor=SAND, edgecolor=BLUE))
        for i, cause in enumerate(c["causes"][:4]):
            fr = 0.25 + i * 0.2
            bx, by = x - 12 * fr, 50 + d * 34 * fr
            ax.plot([bx, bx + 4], [by, by - d * 2.5], color="#999", lw=1)
            ax.text(bx + 5, by - d * 2.5, W(cause, 30), ha="left", va="center", fontsize=6.8, color="#444")
    return _save(fig, path)


# ---------------------------------------------------------------- pareto
def pareto_compute(s):
    items = sorted(s["items"], key=lambda x: -x["value"])
    tot = sum(i["value"] for i in items)
    cum, run, vital = [], 0.0, []
    cut = s.get("cutoff", 0.8)
    for i in items:
        if run / tot < cut:
            vital.append(i["label"])
        run += i["value"]
        cum.append(run / tot)
    return {"order": [i["label"] for i in items], "values": [i["value"] for i in items], "cumulative": cum,
            "vital_few": vital, "vital_share": cum[len(vital) - 1] if vital else 0.0, "total": tot}


def pareto_draw(s, r, path):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    n = len(r["order"])
    ax.bar(range(n), r["values"], color=[RED if l in r["vital_few"] else BLUE for l in r["order"]])
    ax.set_xticks(range(n)); ax.set_xticklabels([W(l, 12) for l in r["order"]], fontsize=7.2)
    ax2 = ax.twinx()
    ax2.plot(range(n), [c * 100 for c in r["cumulative"]], color=GOLD, marker="o", lw=2)
    ax2.axhline(100 * s.get("cutoff", 0.8), color=GREY, ls="--")
    ax2.set_ylim(0, 105); ax2.set_ylabel("cumulative %")
    ax.set_ylabel(s.get("unit", "impact"))
    ax.set_title(_title(s), fontsize=11, loc="left")
    return _save(fig, path)


# ---------------------------------------------------------------- cost / benefit
def cba_compute(s):
    rate = float(s.get("discount_rate", 0.0))
    out = []
    for o in s["options"]:
        pv = lambda items: sum(i["amount"] / (1 + rate) ** i.get("year", 0) for i in items)  # noqa: E731
        c, b = pv(o.get("costs", [])), pv(o.get("benefits", []))
        out.append({"name": o["name"], "pv_costs": c, "pv_benefits": b, "npv": b - c, "bcr": (b / c) if c else float("inf")})
    best = max(out, key=lambda x: x["npv"])
    return {"options": out, "best": best["name"], "discount_rate": rate}


def cba_draw(s, r, path):
    fig, ax = plt.subplots(figsize=(10, 0.7 * len(r["options"]) + 1.8))
    names = [o["name"] for o in r["options"]][::-1]
    opts = r["options"][::-1]
    y = np.arange(len(names))
    ax.barh(y + 0.18, [o["pv_benefits"] for o in opts], height=0.34, color=GREEN, label="Benefits (PV)")
    ax.barh(y - 0.18, [o["pv_costs"] for o in opts], height=0.34, color=RED, label="Costs (PV)")
    for k, o in enumerate(opts):
        ax.text(max(o["pv_benefits"], o["pv_costs"]) * 1.02, k, "NPV %s" % money(o["npv"]), va="center", fontsize=8.5, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels([W(n, 24) for n in names], fontsize=8.5)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: "$%.0fk" % (x / 1000)))
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title(_title(s), fontsize=11, loc="left")
    return _save(fig, path)


# ---------------------------------------------------------------- cross impact
def cross_impact_compute(s):
    names = [e["name"] for e in s["events"]]
    p0 = np.array([e["p"] for e in s["events"]], float)
    M = np.array(s["impacts"], float)  # M[i][j]: change in P(j) if i occurs
    rng = np.random.default_rng(s.get("seed", 7))
    runs = int(s.get("runs", 20000))
    hits = np.zeros(len(names))
    for _ in range(runs):
        p = p0.copy()
        occurred = np.zeros(len(names), bool)
        for j in rng.permutation(len(names)):
            if rng.random() < np.clip(p[j], 0, 1):
                occurred[j] = True
                p = p + M[j]
        hits += occurred
    adj = hits / runs
    return {"events": names, "base": [float(x) for x in p0], "adjusted": [float(x) for x in adj],
            "most_amplified": names[int(np.argmax(adj - p0))]}


def cross_impact_draw(s, r, path):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1, 1.1]})
    M = np.array(s["impacts"], float)
    n = len(r["events"])
    im = a1.imshow(M, cmap="RdYlGn_r", vmin=-0.5, vmax=0.5)
    a1.set_xticks(range(n)); a1.set_yticks(range(n))
    short = [W(e, 12) for e in r["events"]]
    a1.set_xticklabels(short, fontsize=7); a1.set_yticklabels(short, fontsize=7)
    for i in range(n):
        for j in range(n):
            if M[i, j]:
                a1.text(j, i, "%+.2f" % M[i, j], ha="center", va="center", fontsize=7)
    a1.set_title("If row occurs, change in P(column)", fontsize=9.5, loc="left")
    y = np.arange(n)
    a2.barh(y + 0.18, r["base"], height=0.34, color=GREY, label="On its own")
    a2.barh(y - 0.18, r["adjusted"], height=0.34, color=RED, label="With cross impacts")
    a2.set_yticks(y); a2.set_yticklabels(short, fontsize=7.5); a2.invert_yaxis(); a2.set_xlim(0, 1)
    a2.legend(frameon=False, fontsize=8)
    a2.set_title(_title(s), fontsize=10, loc="left")
    fig.tight_layout()
    return _save(fig, path)


# ---------------------------------------------------------------- game theory
def game_theory_compute(s):
    A, B = np.array(s["row_payoffs"], float), np.array(s["col_payoffs"], float)
    eq = []
    for i in range(A.shape[0]):
        for j in range(A.shape[1]):
            if A[i, j] >= A[:, j].max() and B[i, j] >= B[i, :].max():
                eq.append([s["row_strategies"][i], s["col_strategies"][j]])
    return {"nash": eq, "row_player": s["row_player"], "col_player": s["col_player"]}


def game_theory_draw(s, r, path):
    A, B = np.array(s["row_payoffs"], float), np.array(s["col_payoffs"], float)
    m, n = A.shape
    fig, ax = plt.subplots(figsize=(2.6 * n + 3, 1.3 * m + 1.6))
    ax.axis("off"); ax.set_xlim(-1.6, n); ax.set_ylim(-0.2, m + 0.9)
    nash = {(a, b) for a, b in map(tuple, r["nash"])}
    for i in range(m):
        for j in range(n):
            isn = (s["row_strategies"][i], s["col_strategies"][j]) in nash
            ax.add_patch(plt.Rectangle((j, m - 1 - i), 1, 1, fc="#e8f3e8" if isn else SAND, ec=INK, lw=2 if isn else 0.8))
            ax.text(j + 0.5, m - 0.5 - i, "(%g, %g)" % (A[i, j], B[i, j]), ha="center", va="center", fontsize=13, fontweight="bold",
                    color=GREEN if isn else INK)
            if isn:
                ax.text(j + 0.5, m - 0.88 - i, "NASH", ha="center", fontsize=7, color=GREEN, fontweight="bold")
    for j, c in enumerate(s["col_strategies"]):
        ax.text(j + 0.5, m + 0.12, W(c, 18), ha="center", va="bottom", fontsize=8, fontweight="bold")
    for i, rw in enumerate(s["row_strategies"]):
        ax.text(-0.08, m - 0.5 - i, W(rw, 18), ha="right", va="center", fontsize=8, fontweight="bold")
    ax.text(n / 2, m + 0.7, "%s (rows) vs %s (columns): payoffs (row, column)" % (s["row_player"], s["col_player"]),
            ha="center", fontsize=9.5, color=EARTH)
    return _save(fig, path)


# ---------------------------------------------------------------- narrative (Street-Fighting Mathematics, special topics)
def narrative_compute(s):
    return {}


def narrative_draw(s, r, path):
    return None


TECHNIQUES = {
    "bow_tie": (bow_tie_compute, bow_tie_draw, "ISO 31010", "screenplay_bow_tie_analysis.html"),
    "decision_tree": (decision_tree_compute, decision_tree_draw, "ISO 31010", "screenplay_decision_tree_analysis.html"),
    "monte_carlo": (monte_carlo_compute, monte_carlo_draw, "ISO 31010", "screenplay_monte_carlo_simulation.html"),
    "markov": (markov_compute, markov_draw, "ISO 31010", "screenplay_markov_analysis.html"),
    "lopa": (lopa_compute, lopa_draw, "ISO 31010", "screenplay_layers_of_protection_analysis_lopa.html"),
    "ishikawa": (ishikawa_compute, ishikawa_draw, "ISO 31010", "screenplay_ishikawa_fishbone_analysis.html"),
    "pareto": (pareto_compute, pareto_draw, "ISO 31010", "screenplay_pareto_charts.html"),
    "cba": (cba_compute, cba_draw, "ISO 31010", "screenplay_cost_benefit_analysis_cba.html"),
    "cross_impact": (cross_impact_compute, cross_impact_draw, "ISO 31010", "screenplay_cross_impact_analysis.html"),
    "game_theory": (game_theory_compute, game_theory_draw, "ISO 31010", "screenplay_game_theory.html"),
    "narrative": (narrative_compute, narrative_draw, "Street-Fighting Mathematics", None),
}
