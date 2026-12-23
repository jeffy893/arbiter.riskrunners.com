"""Charts for the arbitration report. Light, warm palette (Integral Mass report style)."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

BG = "#fdfcfb"
INK = "#2d2d2d"
EARTH = "#8a7968"
BLUE = "#2E86AB"
GREEN = "#2e7d32"
RED = "#c62828"
GOLD = "#c9a227"
ORANGE = "#f57f17"
GREY = "#b9b1a8"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#cfc6bb",
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
})


def money(x):
    return ("-$" if x < 0 else "$") + "{:,.0f}".format(abs(x))


def kfmt(x, _=None):
    return ("-" if x < 0 else "") + "$" + ("{:,.0f}k".format(abs(x) / 1000))


def _save(fig, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path


def count_screen(res, counts, path):
    reasons = [("survives", GREEN, "Survives the screening rules"),
               ("exhaustion", GREY, "Falls: not presented in the SF-95"),
               ("no private-person analog", EARTH, "Falls: no private-person analog under state law"),
               ("discretionary function", ORANGE, "Falls: discretionary function"),
               ("intentional tort", RED, "Falls: intentional-tort exception")]
    ids = [c["id"] for c in counts][::-1]
    labels = ["%s  %s" % (c["id"], c["name"]) for c in counts][::-1]
    fig, ax = plt.subplots(figsize=(8.2, 0.75 * len(ids) + 1.6))
    left = np.zeros(len(ids))
    for key, col, lab in reasons:
        vals = np.array([res["counts"][i]["fell_on"][key] for i in ids])
        ax.barh(range(len(ids)), vals, left=left, color=col, edgecolor=BG, height=0.6, label=lab)
        for k, v in enumerate(vals):
            if v >= 0.08:
                ax.text(left[k] + v / 2, k, "%d%%" % round(v * 100), ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        left += vals
    for k, i in enumerate(ids):
        pl = res["counts"][i]["p_liable"]
        ax.plot([pl], [k + 0.42], marker="v", color=INK, markersize=8)
        ax.text(pl, k + 0.42, "  liable %d%%" % round(pl * 100), va="center", fontsize=8.5, color=INK)
    ax.set_yticks(range(len(ids)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlim(0, 1)
    ax.set_xticks([0, .25, .5, .75, 1])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Share of simulated cases")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, frameon=False, fontsize=8.5)
    ax.set_title("Where each count survives or falls under the FTCA rules", fontsize=11, color=INK, loc="left")
    return _save(fig, path)


def thread(m, shares, path):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 3.6), gridspec_kw={"width_ratios": [1.35, 1]})
    x = np.concatenate([[0], m["progress"]])
    y = np.concatenate([[0], m["deviation"]])
    a1.plot([0, 1], [0, 0], color=GREEN, ls="--", lw=1.6, label="Straight shot")
    a1.plot(x, y, color=RED, lw=1.4, label="Listener's path")
    a1.scatter(x[1:], y[1:], s=8, color=RED)
    a1.set_xlabel("Progress toward the end point")
    a1.set_ylabel("Sideways deviation")
    a1.set_xticks([0, .25, .5, .75, 1])
    a1.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    a1.legend(frameon=False, fontsize=8.5, loc="upper right")
    a1.set_title("Thread of intent", fontsize=11, loc="left")
    cols = [BLUE, RED, GOLD]
    bottom = np.zeros(len(shares))
    for k, (name, col) in enumerate(zip(["Logos", "Pathos", "Ethos"], cols)):
        a2.bar(range(1, len(shares) + 1), shares[:, k], bottom=bottom, color=col, label=name, edgecolor=BG)
        bottom += shares[:, k]
    a2.set_ylim(0, 1)
    a2.set_yticks([0, .5, 1])
    a2.set_yticklabels(["0%", "50%", "100%"])
    a2.set_xlabel("Seven-sentence block")
    a2.set_title("Appeal mix over the session", fontsize=11, loc="left")
    a2.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    fig.tight_layout()
    return _save(fig, path)


def lanchester(L, path):
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    ax.plot(L["s"], L["needed"], color=RED, lw=2, label="Effectiveness needed to stand even")
    ax.axhline(L["effectiveness"], color=GREEN, lw=2, ls="--", label="Plaintiff effectiveness (placeholder)")
    ax.axvline(L["s0"], color=EARTH, lw=1, ls=":")
    ax.scatter([L["s0"]], [L["needed0"]], color=RED, zorder=3)
    ax.annotate("this case: %.1fx needed" % L["needed0"], (L["s0"], L["needed0"]), xytext=(8, 8),
                textcoords="offset points", fontsize=9)
    ax.fill_between(L["s"], L["needed"], L["effectiveness"], where=L["needed"] > L["effectiveness"], color=RED, alpha=0.08)
    ax.set_xlabel("Bottleneck share (0 = open field, square law; 1 = one issue at a time, linear law)")
    ax.set_ylabel("Effectiveness multiple")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, max(L["needed"].max(), L["effectiveness"]) * 1.12)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax.set_title("Lanchester: an individual against an institution", fontsize=11, loc="left")
    return _save(fig, path)


def awards(res, demand, cap, path):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.4, 3.6))
    d = res["damages_if_liable"]
    a1.hist(d, bins=60, color=BLUE, alpha=0.8, edgecolor=BG)
    a1.axvline(demand, color=RED, lw=2, label="Demand %s" % money(demand))
    a1.axvline(np.median(d), color=GREEN, lw=1.6, ls="--", label="Median %s" % money(np.median(d)))
    a1.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(kfmt))
    a1.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
    a1.set_yticks([])
    a1.set_xlabel("Total damages if liable, before apportionment")
    a1.legend(frameon=False, fontsize=8.5)
    a1.set_title("Damages model", fontsize=11, loc="left")
    w = res["award"]
    pos = w[w > 0]
    a2.hist(pos, bins=50, color=GOLD, alpha=0.9, edgecolor=BG)
    a2.axvline(cap, color=RED, lw=1.5, ls=":", label="SF-95 cap %s" % money(cap))
    a2.axvspan(max(0, res["zone_low"]), res["zone_high"], color=GREEN, alpha=0.12, label="Settlement zone")
    a2.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(kfmt))
    a2.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
    a2.set_yticks([])
    a2.set_xlabel("Award when there is one (%d%% of runs)" % round(res["p_any_recovery"] * 100))
    a2.legend(frameon=False, fontsize=8.5, loc="upper right")
    a2.set_title("Recovery after rules, fault and cap", fontsize=11, loc="left")
    fig.tight_layout()
    return _save(fig, path)


def tornado(base, rows, labels, path):
    rows = rows[:8][::-1]
    fig, ax = plt.subplots(figsize=(8.2, 0.48 * len(rows) + 1.3))
    for k, r in enumerate(rows):
        lo, hi = r["low"] - base, r["high"] - base
        ax.barh(k, lo, color=RED, height=0.55)
        ax.barh(k, hi, color=GREEN, height=0.55)
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([labels.get(r["key"], r["key"]) for r in rows], fontsize=9)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(kfmt))
    ax.set_xlabel("Change in expected recovery (base %s). Red: input 15 points lower. Green: 15 points higher." % money(base), fontsize=9)
    ax.set_title("What moves the answer most", fontsize=11, loc="left")
    return _save(fig, path)
