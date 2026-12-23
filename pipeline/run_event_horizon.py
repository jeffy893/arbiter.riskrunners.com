#!/usr/bin/env python3
"""Event Horizon pipeline: event-horizon.json -> Event Horizon report.

Usage:
  python3 pipeline/run_event_horizon.py --frame <event-horizon.json> [--out <dir>] [--logo <png>] [--no-pdf]

Outputs (next to the frame unless --out is given):
  event-horizon-report.html / .pdf     the report, images embedded
  event-horizon-results.json           the numbers, read by the arbitration bridge
  images/eh_*.png                      charts
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from eventhorizon import report  # noqa: E402
from reportkit import kit  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frame", required=True)
    ap.add_argument("--out")
    ap.add_argument("--logo")
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args(argv)
    path = os.path.abspath(a.frame)
    out = os.path.abspath(a.out or os.path.dirname(path))
    os.makedirs(out, exist_ok=True)
    with open(path) as fh:
        frame = json.load(fh)
    logo = kit.small_logo(a.logo, out)
    computed = report.run(frame, out)
    made = kit.write(out, "event-horizon-report", report.build(frame, computed, logo), pdf=not a.no_pdf)
    made.append(report.export(frame, computed, os.path.join(out, "event-horizon-results.json")))
    for p in made + [c["png"] for c in computed if c["png"]]:
        print(os.path.relpath(p, out))
    return out


if __name__ == "__main__":
    main()
