#!/usr/bin/env python3
"""Rebuild the README example images from the FICTIONAL sample case.

  python3 pipeline/tools/make_readme_images.py

Writes docs/images/:
  bow-tie-example.png                the Event Horizon bow tie chart
  event-horizon-report-example.png   first pages of the Event Horizon report
  arbitration-report-example.png     key pages of the arbitration report
Needs weasyprint and pdftoppm (poppler) on the PATH.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.dirname(HERE)
ROOT = os.path.dirname(PIPE)
sys.path.insert(0, PIPE)

from PIL import Image  # noqa: E402

import run_all  # noqa: E402


def pages(pdf, numbers, out, width=1800):
    tmp = tempfile.mkdtemp()
    subprocess.run(["pdftoppm", "-r", "80", "-png", pdf, os.path.join(tmp, "p")], check=True)
    files = sorted(f for f in os.listdir(tmp) if f.endswith(".png"))
    ims = [Image.open(os.path.join(tmp, files[n - 1])).convert("RGB") for n in numbers]
    w, h = ims[0].size
    gap = 24
    M = Image.new("RGB", (len(ims) * w + (len(ims) + 1) * gap, h + 2 * gap), "#e9e4dc")
    for i, im in enumerate(ims):
        M.paste(im, (gap + i * (w + gap), gap))
    M.thumbnail((width, width))
    M.save(out, optimize=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return out


def find_page(pdf, text):
    out = subprocess.run(["pdftotext", "-layout", pdf, "-"], stdout=subprocess.PIPE, universal_newlines=True, check=True).stdout
    for k, pg in enumerate(out.split("\f"), 1):
        if text in pg:
            return k
    return 1


def main():
    work = tempfile.mkdtemp()
    case = os.path.join(work, "sample-case")
    shutil.copytree(os.path.join(PIPE, "examples", "sample-case"), case)
    run_all.main(["--dir", case, "--runs", "20000"])
    dst = os.path.join(ROOT, "docs", "images")
    os.makedirs(dst, exist_ok=True)
    bt = [f for f in os.listdir(os.path.join(case, "images")) if f.endswith("_bow_tie.png")][0]
    shutil.copy(os.path.join(case, "images", bt), os.path.join(dst, "bow-tie-example.png"))
    eh = os.path.join(case, "event-horizon-report.pdf")
    pages(eh, [1, find_page(eh, "Analysis 1")], os.path.join(dst, "event-horizon-report-example.png"))
    ar = os.path.join(case, "arbitration-report.pdf")
    pages(ar, [1, find_page(ar, "What the Event Horizon report contributed"), find_page(ar, "survives screening"), find_page(ar, "Damages and the settlement zone")],
          os.path.join(dst, "arbitration-report-example.png"), width=2400)
    shutil.rmtree(work, ignore_errors=True)
    for f in sorted(os.listdir(dst)):
        print(os.path.join("docs", "images", f))


if __name__ == "__main__":
    main()
