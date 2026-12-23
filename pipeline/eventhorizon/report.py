"""Event Horizon report: frame -> computed techniques -> HTML (embedded images) + PDF + results JSON."""
import json
import os

from reportkit import kit
from reportkit.kit import E, inf, money, pct

from . import techniques as T

ICON = {"bow_tie": "&#127872;", "decision_tree": "&#127795;", "monte_carlo": "&#127922;", "markov": "&#128260;",
        "lopa": "&#129521;", "ishikawa": "&#128031;", "pareto": "&#128202;", "cba": "&#9878;", "cross_impact": "&#128256;",
        "game_theory": "&#9823;", "narrative": "&#129518;"}
STREET = "https://street.riskrunners.com/"
SOURCE_TAG = {"stated": "", "prior": ' <span class="draft">PRIOR</span>', "document": ' <span class="eh-tag">DOCUMENT</span>',
              "inferred": ' <span class="inferred">INFERRED</span>', "asserted-law": ' <span class="draft">ASSERTED LAW</span>'}


class _Safe(dict):
    def __missing__(self, k):
        return "{" + k + "}"


def _fmt_values(res):
    out = {}
    for k, v in res.items():
        if k.startswith("_"):
            continue
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out[k] = v
            out[k + "_money"] = money(v)
            out[k + "_pct"] = pct(v)
        elif isinstance(v, str):
            out[k] = v
    return out


def keynums(t, r):
    if t == "bow_tie":
        return [("Required barriers that failed", "%d of %d" % (r["required_failed"], r["required"])),
                ("Failed (required)", "; ".join(r["failed_labels"]) or "none")]
    if t == "decision_tree":
        return [(o["name"], "EV %s" % money(o["ev"])) for o in r["options"]] + [("Best on expected value", r["best"])]
    if t == "monte_carlo":
        rows = [("P10 / P50 / P90", "%s / %s / %s" % (money(r["p10"]), money(r["p50"]), money(r["p90"]))), ("Mean", money(r["mean"]))]
        rows += [("P(total ≥ %s)" % t_["label"], pct(t_["p_at_or_above"])) for t_ in r["thresholds"]]
        rows += [("Mean: " + k, money(v)) for k, v in r["components_mean"].items()]
        return rows
    if t == "markov":
        rows = [("Final-step share: " + k, pct(v)) for k, v in r["final"].items()]
        if "p_harm_with_controls" in r:
            rows += [("P(%s) as things went" % r["harm_state"], pct(r["p_harm"])),
                     ("P(%s) with controls working" % r["harm_state"], pct(r["p_harm_with_controls"])),
                     ("Share of harm the failed controls account for", pct(r["attributable_fraction"]))]
        return rows
    if t == "lopa":
        return [("Initiating frequency", "%.1e" % r["frequencies"][0]), ("Residual after all layers", "%.1e" % r["residual"]),
                ("Risk reduction factor", "%.0f×" % r["rrf"])] + ([("Meets target", "yes" if r["meets_target"] else "no")] if r["target"] else [])
    if t == "pareto":
        return [("Vital few", "; ".join(r["vital_few"])), ("Their share of the total", pct(r["vital_share"]))]
    if t == "cba":
        return [(o["name"], "NPV %s, benefit/cost %.2f" % (money(o["npv"]), o["bcr"])) for o in r["options"]] + [("Best on NPV", r["best"])]
    if t == "cross_impact":
        return [(e, "%s on its own → %s with cross impacts" % (pct(b), pct(a))) for e, b, a in zip(r["events"], r["base"], r["adjusted"])]
    if t == "game_theory":
        return [("Pure Nash equilibria", "; ".join(" / ".join(x) for x in r["nash"]) or "none (look for mixed strategies)")]
    if t == "ishikawa":
        return [("Categories / causes", "%d / %d" % (r["categories"], r["causes"]))]
    return []


def run(frame, out_dir, logo=None):
    img = os.path.join(out_dir, "images")
    os.makedirs(img, exist_ok=True)
    computed = []
    for k, spec in enumerate(frame["techniques"], 1):
        t = spec["type"]
        comp, draw, family, screenplay = T.TECHNIQUES[t]
        res = comp(spec)
        png = draw(spec, res, os.path.join(img, "eh_%02d_%s.png" % (k, t)))
        computed.append({"id": spec.get("id", "%s%d" % (t, k)), "type": t, "spec": spec, "results": res, "png": png,
                         "family": family, "screenplay": screenplay})
    return computed


def build(frame, computed, logo_path=None):
    m = frame["meta"]
    eh = frame["event_horizon"]
    h = []
    A = h.append
    A(kit.header("Event Horizon Report", m["title"], "SESSION: %s &nbsp;|&nbsp; REPORT: %s" % (E(m["session_date"]), E(m["report_date"])), logo_path))
    intake = frame.get("intake", {}).get("condition")
    A('<div class="precision-warning"><h3><span class="inferred">INFERRED</span> How to read this report</h3>'
      "<p>This report applies ISO 31010 risk techniques and Street-Fighting Mathematics to one decision point. Figures %s stated are used as given. "
      "Everything marked <span class=\"inferred\">INFERRED</span> is the analyst's estimate, made to structure the decision, not to predict it.%s "
      "This is a risk-analysis document, <strong>not legal, tax or financial advice</strong>.</p></div>"
      % (E(m.get("speaker", "the client")), (" Intake: <strong>%s</strong>." % E(intake)) if intake else ""))

    A("<h2>&#127919; The event horizon</h2>")
    A("<p><strong>Decision point:</strong> %s</p>" % E(eh["decision"]))
    if eh.get("core_tension"):
        A('<div class="box"><h4>The core tension</h4><p>%s</p></div>' % E(eh["core_tension"]))
    if eh.get("end_in_mind"):
        A("<blockquote>%s<cite>%s, on what should be true when this is over</cite></blockquote>" % (E(eh["end_in_mind"]), E(m.get("speaker", ""))))
    if frame.get("facts"):
        A("<table><tr><th style='width:40%'>Fact</th><th>Value</th></tr>")
        for f in frame["facts"]:
            A("<tr><td>%s</td><td>%s%s</td></tr>" % (E(f["label"]), E(str(f["value"])), SOURCE_TAG.get(f.get("source", "inferred"), "")))
        A("</table>")

    if frame.get("zen"):
        A("<h2>&#129728; 3zen assessment</h2>")
        if frame["zen"].get("question"):
            A("<p><strong>%s</strong></p>" % E(frame["zen"]["question"]))
        A(kit.zen(frame["zen"])[2])

    for k, c in enumerate(computed, 1):
        s, r, t = c["spec"], c["results"], c["type"]
        A('<h2 class="page-break">%s Analysis %d · %s</h2>' % (ICON.get(t, ""), k, E(T._title(s))))
        src = "%s%s" % (c["family"], (" · " + STREET + c["screenplay"]) if c["screenplay"] else "")
        A('<div class="technique-box"><h4>Why this lens</h4><div class="source">%s</div><p>%s</p></div>' % (E(src), E(s.get("why", ""))))
        if c["png"]:
            A(kit.chart(c["png"], T._title(s), s.get("caption", "")))
        rows = keynums(t, r)
        if rows:
            A("<table><tr><th style='width:46%'>Result</th><th>Value</th></tr>")
            for a, b in rows:
                A("<tr><td>%s</td><td>%s</td></tr>" % (E(a), E(b)))
            A("</table>")
        if s.get("table"):
            A("<table><tr>%s</tr>" % "".join("<th>%s</th>" % E(x) for x in s["table"][0]))
            for row in s["table"][1:]:
                A("<tr>%s</tr>" % "".join("<td>%s</td>" % E(str(x)) for x in row))
            A("</table>")
        if s.get("text"):
            for para in s["text"]:
                A("<p>%s</p>" % E(para))
        if s.get("finding"):
            A('<div class="box good"><h4>Key finding%s</h4><p>%s</p></div>' % (
                "" if s.get("stated") else ' <span class="inferred">INFERRED</span>', E(s["finding"].format_map(_Safe(_fmt_values(r))))))

    if frame.get("considered_not_used"):
        A("<h2>&#129517; Techniques considered but not used</h2><table><tr><th style='width:30%'>Technique</th><th>Why not here</th></tr>")
        for x in frame["considered_not_used"]:
            A("<tr><td>%s</td><td>%s</td></tr>" % (E(x["technique"]), E(x["why"])))
        A("</table>")
    if frame.get("not_captured"):
        A("<h2>&#10084; What the models do not capture</h2><ul>%s</ul>" % "".join("<li>%s</li>" % E(x) for x in frame["not_captured"]))
    if frame.get("references"):
        A("<h2>&#128203; %s</h2>" % E(frame.get("references_title", "References")))
        for ref in frame["references"]:
            A('<div class="technique-box"><h4>%s</h4><div class="source">%s</div><p>%s</p></div>' % (E(ref["title"]), E(ref.get("tag", "")), E(ref.get("detail", ""))))
    if frame.get("actions"):
        A("<h2>&#127916; Recommended actions</h2><table><tr><th style='width:6%'>#</th><th style='width:44%'>Action</th><th>Why</th></tr>")
        for i, a in enumerate(frame["actions"], 1):
            A("<tr><td>%d</td><td>%s</td><td>%s</td></tr>" % (i, E(a["action"]), E(a.get("why", ""))))
        A("</table>")
    if frame.get("open_questions"):
        A("<h3>Open questions</h3><ul>%s</ul>" % "".join("<li>%s</li>" % E(q) for q in frame["open_questions"]))
    if frame.get("next"):
        A('<div class="box"><h4>Next step</h4><p>%s</p></div>' % E(frame["next"]))
    A('<div class="disclaimer"><strong>Disclaimer.</strong> This report applies risk-analysis and estimation techniques to a decision. It is not legal, tax or financial advice, '
      "and it does not predict any outcome. Probabilities and dollar figures marked INFERRED are estimation scaffolding, not findings of fact.</div>")
    A(kit.footer(kit.prepared_by(m)))
    return kit.page("Event Horizon Report — %s" % m["client"], "".join(h))


def export(frame, computed, path):
    """event-horizon-results.json: what the arbitration bridge reads."""
    out = {"meta": frame["meta"], "techniques": {}}
    for c in computed:
        res = {k: v for k, v in c["results"].items() if not k.startswith("_")}
        out["techniques"][c["id"]] = {"type": c["type"], "results": res, "spec": c["spec"],
                                      "png": os.path.basename(c["png"]) if c["png"] else None}
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2, default=float)
    return path
