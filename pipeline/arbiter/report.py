"""Stage P7: the arbitration report family (HTML with embedded images, PDF via weasyprint).

Outputs, written to the case's own (private) folder:
  arbitration-report.html / .pdf   the full report
  rebuttal-cards.html / .pdf       one card per anticipated defense move, for preparation
  images/*.png                     charts (also embedded in the HTML as base64)
  results.json                     the numbers behind the report
"""
import base64
import html
import json
import os
import shutil
import subprocess

from . import moves as mv
from .rules_ftca import ALL_RULES, INPUT_LABELS, REFERENCE_RULES

E = html.escape

PREP = {
    "causation": "Tie each harm to the agency's inaction with dates: report, no action, escalation, report, no action.",
    "us_fault_share": "Show what the defendant controlled and could have changed, to raise its share of fault against any nonparty.",
    "breach_proof": "Line up the case-note entries that show the agency knew, with dates and authors.",
    "state_tort_analog": "Name the state-law duty a private person in the same position would owe.",
    "independent_duty": "Show the duty came from the defendant's own rules, not from anyone's employment.",
    "mandatory_directive": "Find the governing rule by number and quote its mandatory language.",
    "exhausted": "Confirm what the SF-95 described, and how its facts match each count.",
    "policy_grounded": "Show the required step was not a budget or policy choice.",
    "conduct_involves_judgment": "Show the response was prescribed, not left to judgment.",
    "arises_out_of_listed_tort": "Frame the lead count as the agency's negligence, not as a claim for assault or false imprisonment.",
}

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Inter',Helvetica,Arial,sans-serif;background:#fdfcfb;color:#2d2d2d;line-height:1.6;overflow-x:hidden}
.container{max-width:820px;margin:0 auto;padding:40px 32px;overflow:hidden;word-wrap:break-word;overflow-wrap:break-word}
@page{size:Letter;margin:16mm 14mm}
@media print{body{background:#fff}.container{padding:0;max-width:100%}.page-break{page-break-before:always}}
.logo{width:140px;margin-bottom:8px}
.report-header{text-align:center;padding-bottom:26px;border-bottom:2px solid #e8e4e0;margin-bottom:30px}
.report-header h1{font-size:2em;font-weight:800;color:#1a1a1a;letter-spacing:-.5px;margin-bottom:4px}
.subtitle{font-size:1.05em;color:#8a7968;font-weight:300}
.date{font-size:.82em;color:#999;margin-top:8px;letter-spacing:1px}
.private-tag{display:inline-block;background:#c62828;color:#fff;font-size:.7em;font-weight:700;padding:3px 10px;border-radius:3px;letter-spacing:2px;margin-top:10px}
h2{font-size:1.35em;font-weight:700;color:#1a1a1a;margin:34px 0 14px;padding-bottom:8px;border-bottom:1px solid #e8e4e0}
h3{font-size:1.05em;font-weight:600;color:#2E86AB;margin:22px 0 8px}
p{margin-bottom:11px;font-size:.94em}
ul,ol{margin:0 0 12px 22px;font-size:.93em}li{margin:3px 0}
table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-size:.84em;table-layout:fixed;word-wrap:break-word;overflow-wrap:break-word}
th{background:#f4f1ed;color:#5d4037;font-weight:600;text-align:left;padding:8px 10px;border-bottom:2px solid #d4c5b0}
td{padding:8px 10px;border-bottom:1px solid #e8e4e0;vertical-align:top}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.box{background:#f9f7f4;border:1px solid #e8e4e0;border-left:4px solid #2E86AB;border-radius:0 8px 8px 0;padding:14px 18px;margin:14px 0;overflow:hidden;word-wrap:break-word;overflow-wrap:break-word}
.box.warn{border-left-color:#f57f17}.box.good{border-left-color:#2e7d32}.box.bad{border-left-color:#c62828}
.box h4{font-size:.78em;letter-spacing:1.5px;text-transform:uppercase;color:#8a7968;margin-bottom:6px}
.box p{margin:0 0 6px;font-size:.9em}
.precision-warning{background:#fff3e0;border:2px solid #ff9800;border-radius:8px;padding:16px 20px;margin-bottom:26px;overflow:hidden}
.precision-warning h3{color:#e65100;font-size:.88em;letter-spacing:1px;text-transform:uppercase;margin:0 0 8px}
.precision-warning p{font-size:.88em;color:#5d4037}
.inferred{display:inline-block;background:#ff9800;color:#fff;font-size:.66em;font-weight:700;padding:1px 6px;border-radius:3px;letter-spacing:.5px;vertical-align:middle}
.draft{display:inline-block;background:#8a7968;color:#fff;font-size:.66em;font-weight:700;padding:1px 6px;border-radius:3px;vertical-align:middle}
.zen-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:14px 0 18px}
.zen-card{background:#f9f7f4;border:1px solid #e8e4e0;border-radius:8px;padding:14px;text-align:center;overflow:hidden}
.zen-label{font-size:.72em;letter-spacing:1px;text-transform:uppercase;color:#8a7968;margin-bottom:4px}
.zen-score{font-size:1.9em;font-weight:800}
.zen-desc{font-size:.76em;color:#666;margin-top:4px}
.verdict{text-align:center;margin:6px 0 20px}.verdict .big{font-size:1.5em;font-weight:800}
.score-pursue{color:#2e7d32}.score-pray{color:#f57f17}.score-pass{color:#c62828}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:14px 0 20px}
.card{background:#f9f7f4;border:1px solid #e8e4e0;border-radius:8px;padding:12px 14px;word-wrap:break-word;overflow-wrap:break-word}
.card span{display:block;line-height:1.35}
.card b{display:block;font-size:1.3em;font-weight:800;font-variant-numeric:tabular-nums}
.card span{font-size:.74em;color:#777}
.chart-container{text-align:center;margin:16px 0 22px}
.chart-container img{max-width:100%;height:auto;border:1px solid #e8e4e0;border-radius:6px}
.chart-caption{font-size:.76em;color:#888;margin-top:6px;font-style:italic}
blockquote{margin:12px 0;padding:10px 16px;border-left:4px solid #c9a227;background:#f9f7f4;font-style:italic}
blockquote cite{display:block;font-style:normal;font-size:.8em;color:#888;margin-top:4px}
.g-pos{color:#2e7d32;font-weight:700}.g-neg{color:#c62828;font-weight:700}
.report-footer{margin-top:40px;padding-top:20px;border-top:2px solid #e8e4e0;text-align:center;font-size:.85em;color:#666}
.report-footer .name{font-weight:700;color:#1a1a1a;font-size:1.05em}
.report-footer a{color:#2E86AB;text-decoration:none}
.disclaimer{font-size:.78em;color:#888;background:#f9f7f4;border-radius:6px;padding:12px 16px;margin-top:26px}
.rcard{border:1px solid #d4c5b0;border-radius:8px;padding:14px 18px;margin:0 0 16px;page-break-inside:avoid;background:#fff}
.rcard .mv{font-size:.72em;letter-spacing:1.5px;text-transform:uppercase;color:#8a7968}
.rcard h3{margin:2px 0 8px;color:#1a1a1a}
.rcard .lbl{font-size:.72em;font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#2E86AB;margin-top:8px}
.rcard p,.rcard li{font-size:.88em}
.zen-grid,.cards,.box,.chart-container,blockquote,.verdict,tr{page-break-inside:avoid}
@media(max-width:640px){.container{padding:22px 16px}.zen-grid,.cards{grid-template-columns:1fr 1fr}.report-header h1{font-size:1.5em}}
"""


def money(x):
    return ("-$" if x < 0 else "$") + "{:,.0f}".format(abs(x))


def pct(x):
    return "%d%%" % round(100 * x)


def inf(stated):
    return "" if stated else ' <span class="inferred">INFERRED</span>'


def img(path, alt):
    with open(path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("ascii")
    return '<img src="data:image/png;base64,%s" alt="%s">' % (b64, E(alt))


def chart(path, alt, caption):
    return '<div class="chart-container">%s<div class="chart-caption">%s</div></div>' % (img(path, alt), E(caption))


def links(text):
    return text


def zen_block(z):
    total = z["sense"] + z["cents"] + z["scents"]
    action = "Pass" if total < 22 else ("Pray" if total <= 26 else "Pursue")
    cls = {"Pass": "score-pass", "Pray": "score-pray", "Pursue": "score-pursue"}[action]
    cards = ""
    for key, lab in (("sense", "S-E-N-S-E · Logical"), ("cents", "C-E-N-T-S · Financial"), ("scents", "S-C-E-N-T-S · Gut")):
        v = z[key]
        c = "score-pursue" if v >= 8 else ("score-pray" if v >= 6 else "score-pass")
        cards += '<div class="zen-card"><div class="zen-label">%s</div><div class="zen-score %s">%d</div><div class="zen-desc">%s</div></div>' % (
            lab, c, v, E(z.get("why", {}).get(key, "")))
    return total, action, cls, '<div class="zen-grid">%s</div>' % cards


def friend_sentence(res, action):
    p = res["p_lead_liable"]
    s = res["counts"]
    lead = list(s.values())[0]
    if action == "Pass":
        tone = "The numbers do not clear the bar yet. That says nothing about whether you were wronged."
    elif action == "Pray":
        tone = "You have a valid case. It is worth pursuing with eyes open, and a few facts will decide how strong it is."
    else:
        tone = "You have a valid case, and the three tests agree."
    return ("%s Your lead count clears the FTCA screening rules in %s of simulated cases and ends in a finding of liability in %s. "
            "That is the honest size of it before the facts still to be gathered." % (tone, pct(lead["p_survive"]), pct(p)))


def build(frame, res, sens_base, sens_rows, lanch, thread_m, thread_info, images, out_dir, logo_path, prepared_by):
    m = frame["meta"]
    amt = frame["amounts"]
    counts = frame["counts"]
    lead = counts[0]
    z = frame["zen"]
    total, action, zcls, zhtml = zen_block(z)
    h = []
    A = h.append
    A('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">')
    A("<title>Arbitration Report — %s | Integral Mass</title><style>%s</style></head><body><div class=\"container\">" % (E(m["client"]), CSS))
    logo = img(logo_path, "Integral Mass").replace("<img ", '<img class="logo" ') if logo_path and os.path.exists(logo_path) else ""
    A('<div class="report-header">%s<h1>Arbitration Report</h1><div class="subtitle">%s</div>'
      '<div class="date">SESSION: %s &nbsp;|&nbsp; REPORT: %s &nbsp;|&nbsp; GRAND ARBITER METHOD</div><div class="private-tag">PRIVATE &amp; CONFIDENTIAL</div></div>'
      % (logo, E(m["title"]), E(m["session_date"]), E(m["report_date"])))

    A('<div class="precision-warning"><h3><span class="inferred">INFERRED</span> How to read this report</h3>'
      "<p>This report applies the Grand Arbiter method (arbiter.riskrunners.com) to the case. %sFigures %s stated in the session are used as given. "
      "Every probability is estimation scaffolding marked <span class=\"inferred\">INFERRED</span>: it structures preparation and does not predict a ruling. "
      "The rules in section 3 are encoded in the Catala language and checked by machine, but they have not been reviewed by an attorney "
      "(status <span class=\"draft\">DRAFT</span>). This is a risk-analysis document, <strong>not legal advice</strong>.</p></div>"
      % (("It extends the Event Horizon report of %s, which mapped the risk factors; this one simulates the case itself. " % E(m["prior_report_date"]))
         if m.get("prior_report_date") not in (None, "", "none") else "", E(m["speaker"])))

    # 1. valid case
    A('<h2>1 · Is it a valid case?</h2>')
    A("<blockquote>Isn't it nice when your friend says you have a valid case, no matter how petty it is?<cite>The guiding question of every arbitration report</cite></blockquote>")
    A('<div class="box good"><h4>The friend\'s answer</h4><p>%s</p></div>' % E(friend_sentence(res, action)))
    A(zhtml)
    A('<div class="verdict"><span class="big %s">%d / 30 · %s</span>%s</div>' % (zcls, total, action.upper(), inf(z.get("stated", False))))

    # 2. event horizon
    A('<h2>2 · The event horizon now</h2>')
    eim = frame["end_in_mind"]
    A('<blockquote>%s<cite>%s, stating what should be true when this is over</cite></blockquote>' % (E(eim["statement"]), E(m["speaker"])))
    if eim.get("secondary"):
        A("<p><strong>Second aim:</strong> %s</p>" % E(eim["secondary"]))
    A("<p><strong>Forum:</strong> %s. <strong>Law:</strong> %s, with %s tort law supplying duty and damages. "
      "<strong>Demand:</strong> %s%s.</p>" % (E(frame["jurisdiction"]["forum"]), E(frame["jurisdiction"]["statute"]),
                                             E(frame["jurisdiction"]["law_of_the_place"]), money(amt["demand"]), inf(amt.get("demand_stated"))))
    A('<div class="box warn"><h4>The tribunal is a judge</h4><p>FTCA cases are tried by the court without a jury (28 U.S.C. 2402). '
      "Every argument in this report is aimed at one federal judge: someone who reads the record, applies the rules, and protects the court's own process. "
      "That favors documents over drama.</p></div>")
    A("<h3>Parties</h3><table><tr><th style='width:26%'>Party</th><th style='width:30%'>Role</th><th>Note</th></tr>")
    for p in frame["parties"]:
        A("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (E(p["name"]), E(p["role"]), E(p.get("note", ""))))
    A("</table><h3>Timeline</h3><table><tr><th style='width:24%'>When</th><th>What</th></tr>")
    for t in frame["timeline"]:
        A("<tr><td>%s</td><td>%s%s</td></tr>" % (E(t["when"]), E(t["what"]), " <span class='inferred'>CONFIRM</span>" if t.get("open") else ""))
    A("</table>")

    # 3. law to code
    A('<h2 class="page-break">3 · Law to code: which counts survive the rules</h2>')
    A("<p>The FTCA screening questions are written as Catala rules: a general case, exceptions, and exceptions to the exceptions. "
      "The open questions (is the directive mandatory? is there a private-person analog?) are left as typed unknowns with a probability each. "
      "The simulation samples them and runs the rules many times over. A count that passed the court's initial screening can still be "
      "challenged on these grounds, for example in a motion to dismiss for lack of jurisdiction.</p>")
    A("<table><tr><th style='width:9%'>Rule</th><th>What it says</th><th style='width:26%'>Source</th></tr>")
    for r in ALL_RULES:
        A("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (E(r.id), E(r.text), E(r.cite)))
    A("</table>")
    A(chart(images["screen"], "Count screening", "Bars: what happens at screening. Marker (▼): how often the count ends in liability. Both read off the same 0 to 100% axis."))
    lr = res["counts"][lead["id"]]
    A('<div class="box"><h4>Reading this chart</h4>'
      "<p><strong>The colored bar is screening only.</strong> Green is the share of simulated cases where the count gets past the FTCA rules. "
      "The other colors show the first rule that stops it: not presented in the SF-95, no private-person analog under state law, the discretionary function exception, "
      "or the intentional-tort exception.</p>"
      "<p><strong>The marker (▼) is the whole path.</strong> A count is liable only if it survives screening, <em>and</em> breach is proven, <em>and</em> causation is proven. "
      "So the marker always sits inside the green, and the gap between the marker and the end of the green is the cases lost on the merits after surviving the rules.</p>"
      "<p><strong>Example, %s:</strong> %s survive screening, %s end in liability, so in the %d points between them the count survives but breach or causation is not proven. "
      "%s's liability figure also includes the echo: facts from dismissed later counts admitted as evidence, which raise the chance of proving breach.</p>"
      "<p>The marker is not a boundary between colored segments. It is a separate measure drawn over the bar.</p></div>"
      % (E(lead["id"]), pct(lr["p_survive"]), pct(lr["p_liable"]), round(100 * (lr["p_survive"] - lr["p_liable"])), E(lead["id"])))
    A("<table><tr><th style='width:30%'>Count</th><th class='n'>Survives rules</th><th class='n'>Liable</th><th>Main risk</th></tr>")
    for c in counts:
        rc = res["counts"][c["id"]]
        risks = sorted([(v, k) for k, v in rc["fell_on"].items() if k != "survives"], reverse=True)
        A("<tr><td>%s %s</td><td class='n'>%s</td><td class='n'>%s</td><td>%s (%s)</td></tr>" % (
            E(c["id"]), E(c["name"]), pct(rc["p_survive"]), pct(rc["p_liable"]), E(risks[0][1]), pct(risks[0][0])))
    A("</table>")
    A("<h3>The typed unknowns for %s</h3><table><tr><th>Question</th><th class='n' style='width:16%%'>Probability</th></tr>" % E(lead["id"]))
    for name, (lab, key) in INPUT_LABELS.items():
        if key in lead["p"]:
            A("<tr><td>%s</td><td class='n'>%s <span class='inferred'>INFERRED</span></td></tr>" % (E(lab), pct(lead["p"][key])))
    A("<tr><td>Breach proven on the record</td><td class='n'>%s <span class='inferred'>INFERRED</span></td></tr>" % pct(lead["p"]["breach_proof"]))
    A("<tr><td>Causation proven</td><td class='n'>%s <span class='inferred'>INFERRED</span></td></tr></table>" % pct(lead["p"]["causation"]))
    ec = frame.get("echo", {})
    A('<div class="box good"><h4>The echo: dismissed counts still testify</h4><p>%s</p></div>' % E(
        "Counts that rest on acts after the SF-95 are likely to fall on exhaustion (%s of runs for each). "
        "The same acts can still be offered as evidence on %s: they show notice, pattern and that the conduct continued. "
        "In the simulation an average of %.1f dismissed counts are admitted this way, each adding %d points to the chance of proving breach on %s. "
        "Losing those counts costs little if their facts stay in the record." % (
            pct(res["counts"][counts[1]["id"]]["fell_on"]["exhaustion"]) if len(counts) > 1 else "most",
            lead["id"], res["echo_mean_admitted"], round(100 * ec.get("boost_per_admitted_count", 0)), lead["id"])))
    A("<h3>Rules that frame the whole case</h3><table><tr><th style='width:28%'>Source</th><th>Rule</th></tr>")
    for cite, text in list(REFERENCE_RULES) + [tuple(x) for x in frame.get("state_rules", [])]:
        A("<tr><td>%s</td><td>%s</td></tr>" % (E(cite), E(text)))
    A("</table>")

    # 4. meaning space
    A('<h2 class="page-break">4 · Meaning space: the thread of intent</h2>')
    tm = thread_m
    A("<p>Each of %s's sentences is scored on three axes, logos (rules, facts, numbers), pathos (fear, harm, safety) and ethos (duty, character, care), "
      "with a small keyword lexicon. Of %d sentences, %d carried a signal. The straight shot is their sum, the summary of where the account is going. "
      "The listener's path is what the judge hears, in order.</p>" % (E(m["speaker"]), thread_info["n_sentences"], thread_info["n_kept"]))
    A(chart(images["thread"], "Thread of intent", "Left: how far the account wanders from its own summary as it goes. Right: the mix of appeals in each seven-sentence block."))
    sh = tm["share"]
    A('<div class="cards"><div class="card"><b>%.2f</b><span>tortuosity (1.00 is a straight shot)</span></div>'
      '<div class="card"><b>%s / %s / %s</b><span>logos / pathos / ethos</span></div>'
      '<div class="card"><b>%d°</b><span>angle between the account and the stated end in mind</span></div></div>' % (
          tm["tortuosity"], pct(sh["logos"]), pct(sh["pathos"]), pct(sh["ethos"]), round(thread_info["end_angle"])))
    A('<div class="box"><h4>Reading this</h4><p>%s</p></div>' % E(thread_info["reading"]))

    # 5. moves
    A('<h2 class="page-break">5 · Moves: what the defense will do, and the answer</h2>')
    A("<p>The defense's options are bounded to statecraft moves (IDEA/GDELT codes, scored from -10 hostile to +10 cooperative on the Goldstein scale). "
      "Each anticipated move is paired with a rebuttal, the evidence it needs, and what can be conceded with a reason. "
      "The same content is printed as cards in <em>rebuttal-cards.pdf</em>.</p>")
    A("<table><tr><th style='width:22%'>Defense move</th><th style='width:13%' class='n'>Score</th><th>Answer</th><th style='width:24%'>Concede, with a reason</th></tr>")
    for d in frame["anticipated_defense"]:
        g = mv.lookup(d["move"])["goldstein"]
        A("<tr><td><strong>%s</strong><br><span style='color:#888;font-size:.9em'>%s (%s)</span></td><td class='n %s'>%+.1f</td><td>%s</td><td>%s</td></tr>" % (
            E(d["label"]), E(d["move"]), E(mv.lookup(d["move"])["code"]), "g-pos" if g > 0 else "g-neg", g, E(d["rebuttal"]), E(d["concede"])))
    A("</table>")
    A("<h3>Procedural attrition: Lanchester</h3>")
    A(chart(images["lanchester"], "Lanchester", "How much more effective each plaintiff hour must be to stand even, by how narrowly the court channels the fight."))
    att = frame["attrition"]
    A('<div class="box warn"><h4>Reading this</h4><p>%s</p></div>' % E(
        "Assume the institution can put about %.0f times as many hours into the case as the individual%s. In an open field, where many motions and discovery fights run at once, "
        "Lanchester's square law applies and the individual needs %.1f times the effectiveness per hour to stand even. In a bottleneck, where the court takes one issue at a time, "
        "the linear law applies and the need drops to %.1f times. At this case's assumed bottleneck share (%.0f%%) the need is %.1f times, against an assumed %.1f. "
        "The gap is the reason to keep every exchange narrow: one motion, one issue, one exhibit set, deadlines from a scheduling order. The court's own rules are the bottleneck."
        % (lanch["capacity_ratio"], " (a placeholder)", lanch["square_needed"], lanch["linear_needed"], 100 * lanch["s0"], lanch["needed0"], lanch["effectiveness"])))

    # 6. damages and settlement
    A('<h2 class="page-break">6 · Damages and the settlement zone</h2>')
    cm = res["components_mean"]
    A(chart(images["awards"], "Damages and recovery", "Left: the damages model if liability is found. Right: what is recovered after the rules, the fault split and the SF-95 cap."))
    A('<div class="cards"><div class="card"><b>%s</b><span>chance of any recovery</span></div>'
      '<div class="card"><b>%s</b><span>expected recovery</span></div>'
      '<div class="card"><b>%s to %s</b><span>settlement zone</span></div>'
      '<div class="card"><b>%s</b><span>median damages if liable</span></div>'
      '<div class="card"><b>%s</b><span>defendant&#39;s share of fault, average</span></div>'
      '<div class="card"><b>%s</b><span>chance damages reach the demand</span></div></div>' % (
          pct(res["p_any_recovery"]), money(res["mean_award"]), money(res["zone_low"]), money(res["zone_high"]),
          money(res["damages_q"]["p50"]), pct(res["fault_mean"]), pct(res["p_damages_ge_demand"])))
    A("<h3>Each component, and the reason to hold or give ground</h3>")
    A("<p>Give nothing up without a reason. These are the reasons, component by component.</p>")
    A("<table><tr><th style='width:26%'>Component</th><th class='n' style='width:16%'>Mean if liable</th><th>Holds up because</th><th>Gives ground if</th></tr>")
    dr = frame.get("damage_reasons", {})
    rows = [("lost_earnings", "Lost earning capacity", money(cm["lost_earnings"])),
            ("care", "Future care", money(cm["care"])),
            ("non_economic", "Non-economic harm", money(cm["non_economic"])),
            ("fault", "Fault split with any nonparty", pct(res["fault_mean"]) + " to the defendant")]
    for key, lab, val in rows:
        r = dr.get(key, {})
        A("<tr><td>%s</td><td class='n'>%s</td><td>%s</td><td>%s</td></tr>" % (E(lab), val, E(r.get("holds", "")), E(r.get("gives", ""))))
    A("</table>")
    A('<div class="box"><h4>Reading the zone</h4><p>%s</p></div>' % E(
        "The zone runs from the expected recovery net of the plaintiff's own costs (%s) to the expected recovery plus the government's cost of defending (%s). "
        "Any figure inside it is better for both sides than trial on these assumptions. The top of the zone is soft: DOJ attorneys are salaried, so the government's cost "
        "of fighting presses less on its decision than a private defendant's would. An offer below %s gives up expected value; ask how it was built, and answer with this table. "
        "The demand of %s sits above the zone because it assumes full liability and no fault split. The cap at the SF-95 sum %s."
        % (money(res["zone_low"]), money(res["zone_high"]), money(res["zone_low"]), money(amt["demand"]),
           "almost never binds once fault is split" if res["p_capped"] < 0.01 else "binds in %s of runs" % pct(res["p_capped"]))))

    # 7. sensitivity and prep
    A('<h2 class="page-break">7 · What would change the answer</h2>')
    labels = {k: v[0] for v in INPUT_LABELS.values() for k in [v[1]]}
    labels.update({"breach_proof": "Breach proven on the record", "causation": "Causation proven", "us_fault_share": "Defendant's share of fault"})
    A(chart(images["tornado"], "Sensitivity", "Each bar moves one input by 15 points and keeps the rest fixed."))
    A("<h3>Preparation focus, in order of how much it moves the expected recovery</h3><ol>")
    for r in sens_rows[:5]:
        prep = dict(PREP, **frame.get("prep", {}))
        A("<li><strong>%s</strong> (swing %s). %s</li>" % (E(labels.get(r["key"], r["key"])), money(r["swing"]), E(prep.get(r["key"], ""))))
    A("</ol>")
    A("<h3>Open questions to close before the next filing</h3><ul>")
    for q in frame["open_questions"]:
        A("<li>%s</li>" % E(q))
    A("</ul>")

    # 8. insurance
    ins = frame.get("insurance")
    if ins:
        A("<h2>8 · The defendant's coverage: are the exclusions reasonable?</h2>")
        A("<p>%s %s</p>" % (E(ins.get("intro", "")), E(ins.get("payer", ""))))
        A("<table><tr><th style='width:34%'>Exclusion</th><th>Reasonable when</th></tr>")
        for x in ins["exclusions"]:
            A("<tr><td>%s</td><td>%s</td></tr>" % (E(x["clause"]), E(x["reasonable_if"])))
        A("</table><div class=\"box\"><h4>The behavior test</h4><p>%s</p></div>" % E(ins["behavior_test"]))

    A('<div class="disclaimer"><strong>Disclaimer.</strong> This report applies risk-analysis and simulation techniques to a dispute. It is not legal, tax or financial advice, '
      "it does not predict any ruling, and its rule encoding has not been reviewed by an attorney. Probabilities and dollar figures marked INFERRED are estimation scaffolding, "
      "not findings of fact. Confirm procedure with the %s and consult a licensed attorney before acting.</div>" % E(frame["jurisdiction"]["forum"]))
    A(footer(prepared_by))
    A("</div></body></html>")
    return "".join(h)


def footer(p):
    return ('<div class="report-footer"><div class="name">%s</div><div>%s</div><div><a href="mailto:%s" target="_blank" rel="noopener noreferrer">%s</a></div>'
            '<div><a href="https://integralmass.com" target="_blank" rel="noopener noreferrer">integralmass.com</a> | '
            '<a href="https://riskrunners.com" target="_blank" rel="noopener noreferrer">riskrunners.com</a> | '
            '<a href="https://jeffersonrichards.com" target="_blank" rel="noopener noreferrer">jeffersonrichards.com</a></div>'
            '<div style="margin-top:6px;font-size:.85em;color:#999">Method: <a href="https://arbiter.riskrunners.com" target="_blank" rel="noopener noreferrer">arbiter.riskrunners.com</a></div></div>'
            % (E(p["name"]), E(p["org"]), E(p["email"]), E(p["email"])))


def build_cards(frame, logo_path, prepared_by):
    m = frame["meta"]
    h = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
         "<title>Rebuttal Cards — %s</title><style>%s</style></head><body><div class=\"container\">" % (E(m["client"]), CSS)]
    logo = img(logo_path, "Integral Mass").replace("<img ", '<img class="logo" ') if logo_path and os.path.exists(logo_path) else ""
    h.append('<div class="report-header">%s<h1>Rebuttal Cards</h1><div class="subtitle">%s</div><div class="date">PREPARATION SET · %s</div><div class="private-tag">PRIVATE &amp; CONFIDENTIAL</div></div>'
             % (logo, E(m["title"]), E(m["report_date"])))
    h.append("<p>One card per move the defense is expected to make. Read the move, say the answer, bring the evidence. Concede only with the reason on the card. "
             "Companion to the Arbitration Report. Not legal advice.</p>")
    for d in frame["anticipated_defense"]:
        mvd = mv.lookup(d["move"])
        h.append('<div class="rcard"><div class="mv">Statecraft move: %s (IDEA %s, Goldstein %+.1f)</div><h3>%s</h3>'
                 '<div class="lbl">They say</div><p>%s</p><div class="lbl">You answer</div><p>%s</p>'
                 '<div class="lbl">Bring</div><ul>%s</ul><div class="lbl">Concede, with a reason</div><p>%s</p></div>' % (
                     E(mvd["name"]), E(mvd["code"]), mvd["goldstein"], E(d["label"]), E(d["they_say"]), E(d["rebuttal"]),
                     "".join("<li>%s</li>" % E(x) for x in d.get("evidence", [])), E(d["concede"])))
    h.append(footer(prepared_by))
    h.append("</div></body></html>")
    return "".join(h)


def write(out_dir, name, html_text, pdf=True):
    path = os.path.join(out_dir, name + ".html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html_text)
    made = [path]
    if pdf:
        wp = shutil.which("weasyprint")
        if wp:
            subprocess.run([wp, path, os.path.join(out_dir, name + ".pdf")], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            made.append(os.path.join(out_dir, name + ".pdf"))
    return made


def results_json(res, sens_base, sens_rows, lanch, thread_m, thread_info, path):
    keep = {k: v for k, v in res.items() if k not in ("award", "damages_if_liable", "plaintiff_net")}
    out = {"simulation": keep, "sensitivity": {"base": sens_base, "rows": sens_rows},
           "lanchester": {k: v for k, v in lanch.items() if k not in ("s", "ratio", "needed")},
           "thread": {"tortuosity": thread_m["tortuosity"], "share": thread_m["share"], "counts": thread_m["counts"],
                      "n_sentences": thread_info["n_sentences"], "n_kept": thread_info["n_kept"], "end_angle": thread_info["end_angle"]}}
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2, default=float)
    return path
