#!/usr/bin/env python3
"""Grand Arbiter pipeline: case frame + transcript -> arbitration report family.

Usage (from anywhere):
  python3 pipeline/run.py --frame <case-frame.json> [--out <dir>] [--logo <png>] [--no-pdf]

The transcript path inside the frame is resolved relative to the frame. Outputs go to
--out (default: the frame's own folder), so private sessions never enter this repo.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from arbiter import bridge, charts, meaning, report, simulate  # noqa: E402
from reportkit import kit  # noqa: E402




def thread_reading(m, end_angle, speaker, end_vec):
    sh = m["share"]
    lead = max(sh, key=sh.get)
    parts = []
    parts.append("%s's account leads with %s (%d%% of the signal)." % (speaker, lead, round(100 * sh[lead])))
    if m["tortuosity"] < 1.3:
        parts.append("Tortuosity of %.2f means it stays close to its own summary." % m["tortuosity"])
    elif m["tortuosity"] < 1.8:
        parts.append("Tortuosity of %.2f means it wanders and returns, as live conversation does." % m["tortuosity"])
    else:
        parts.append("Tortuosity of %.2f means it takes a long route to its point." % m["tortuosity"])
    parts.append("No sentence runs against the direction of the whole." if m["counts"]["reverse"] == 0 else
                 "%d sentences run against the direction of the whole: those are the step backs." % m["counts"]["reverse"])
    if end_angle == end_angle:  # not NaN
        if end_angle > 45:
            parts.append("The account and the stated end in mind point %d degrees apart. The end in mind is mostly %s, "
                         "the account mostly %s. In front of a judge, keep the %s, and close every argument on the end in mind." % (
                             round(end_angle), " and ".join(a for a, _ in sorted(zip(meaning.AXES, end_vec), key=lambda t: -t[1]) if _ > 0)[:40], lead, lead))
        else:
            parts.append("The account points close to the stated end in mind (%d degrees)." % round(end_angle))
    parts.append("This lexicon is a transparent first pass. The planned extractor is LinguaLint's semantic primes.")
    return " ".join(parts)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frame", required=True)
    ap.add_argument("--out")
    ap.add_argument("--logo")
    ap.add_argument("--runs", type=int, default=20000)
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args(argv)

    frame_path = os.path.abspath(a.frame)
    base = os.path.dirname(frame_path)
    out = os.path.abspath(a.out or base)
    img_dir = os.path.join(out, "images")
    os.makedirs(img_dir, exist_ok=True)
    with open(frame_path) as fh:
        frame = json.load(fh)
    eh = bridge.load(frame, base)
    frame, provenance = bridge.apply(frame, eh)
    for p in provenance:
        print("from Event Horizon: %s -> %s" % (p["key"], p["how"]))
    PREPARED_BY = kit.prepared_by(frame["meta"])

    # P3 meaning space
    tr = frame["transcript"]
    with open(os.path.join(base, tr["path"]), encoding="utf-8") as fh:
        text = fh.read()
    turns = meaning.parse_turns(text, tr["speakers"])
    sents = meaning.sentences(meaning.speaker_text(turns, tr["client_speaker"]))
    lex = meaning.lexicon(frame.get("lexicon_extra"))
    kept, V = meaning.thread(sents, lex)
    tm = meaning.metrics(V)
    if tm is None:
        sys.exit("no scored sentences for speaker %r" % tr["client_speaker"])
    end_angle = meaning.angle_between(meaning.vector(frame["end_in_mind"]["statement"], lex), tm["summary"])
    info = {"n_sentences": len(sents), "n_kept": len(kept), "end_angle": end_angle,
            "reading": thread_reading(tm, end_angle, frame["meta"]["speaker"], meaning.vector(frame["end_in_mind"]["statement"], lex))}

    # P5 simulation
    res = simulate.run(frame, n=a.runs)
    sbase, srows = simulate.sensitivity(frame)
    lanch = simulate.lanchester(frame["attrition"])

    # charts
    labels = {v[1]: v[0] for v in report.INPUT_LABELS.values()}
    labels.update({"breach_proof": "Breach proven on the record", "causation": "Causation proven", "us_fault_share": "Defendant's share of fault"})
    images = {
        "screen": charts.count_screen(res, frame["counts"], os.path.join(img_dir, "count_screen.png")),
        "thread": charts.thread(tm, meaning.clusters(V), os.path.join(img_dir, "thread_of_intent.png")),
        "lanchester": charts.lanchester(lanch, os.path.join(img_dir, "lanchester.png")),
        "awards": charts.awards(res, frame["amounts"]["demand"], frame["amounts"]["sum_certain_sf95"], os.path.join(img_dir, "damages_settlement.png")),
        "tornado": charts.tornado(sbase, srows, labels, os.path.join(img_dir, "sensitivity.png")),
    }

    # P6/P7 report family. Embed a small copy of the logo, not the original.
    logo = None
    if a.logo and os.path.exists(a.logo):
        from PIL import Image
        im = Image.open(a.logo)
        im.thumbnail((420, 420))
        logo = os.path.join(img_dir, "logo.png")
        im.save(logo, optimize=True)
    html_main = report.build(frame, res, sbase, srows, lanch, tm, info, images, out, logo, PREPARED_BY)
    made = report.write(out, "arbitration-report", html_main, pdf=not a.no_pdf)
    made += report.write(out, "rebuttal-cards", report.build_cards(frame, logo, PREPARED_BY), pdf=not a.no_pdf)
    made.append(report.results_json(res, sbase, srows, lanch, tm, info, os.path.join(out, "results.json")))
    for p in made + list(images.values()):
        print(os.path.relpath(p, out))
    print("expected recovery %s, zone %s to %s, lead count liable %d%%" % (
        report.money(res["mean_award"]), report.money(res["zone_low"]), report.money(res["zone_high"]), round(100 * res["p_lead_liable"])))


if __name__ == "__main__":
    main()
