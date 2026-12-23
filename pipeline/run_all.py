#!/usr/bin/env python3
"""End to end: one case folder -> Event Horizon report, then Arbitration report informed by it.

A case folder holds one transcript and two frames written from it:
  event-horizon.json   risk factors, incident, barriers, damages (ISO 31010)
  case-frame.json      the dispute: counts, rules inputs, moves; its "event_horizon_link"
                       points at event-horizon-results.json

Usage:
  python3 pipeline/run_all.py --dir <case folder> [--logo <png>] [--no-pdf]

Either report can also be run on its own: run_event_horizon.py and run.py.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import run as run_arbitration  # noqa: E402
import run_event_horizon  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--eh", default="event-horizon.json")
    ap.add_argument("--case", default="case-frame.json")
    ap.add_argument("--logo")
    ap.add_argument("--runs", type=int, default=20000)
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args(argv)
    d = os.path.abspath(a.dir)
    common = (["--logo", a.logo] if a.logo else []) + (["--no-pdf"] if a.no_pdf else [])
    print("== Event Horizon")
    run_event_horizon.main(["--frame", os.path.join(d, a.eh)] + common)
    print("== Arbitration")
    run_arbitration.main(["--frame", os.path.join(d, a.case), "--runs", str(a.runs)] + common)


if __name__ == "__main__":
    main()
