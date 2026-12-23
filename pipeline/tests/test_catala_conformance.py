"""Check that the Python mirror (arbiter/rules_ftca.py) agrees with the Catala source
(catala/ftca.catala_en) on every combination of the seven CountScreen inputs, and on
a grid of Recovery inputs.

Needs Catala (opam install catala; see pipeline/README.md). Skips if clerk is absent.
Run: python3 -m unittest tests.test_catala_conformance   (from pipeline/)
"""
import itertools
import os
import re
import shutil
import subprocess
import tempfile
import unittest

from arbiter import rules_ftca

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "catala", "ftca.catala_en")
COMBOS = list(itertools.product([False, True], repeat=len(rules_ftca.INPUTS)))
REC = [(d, f, c, n) for d in (100000, 900000, 1500000) for f in ("0.5", "0.9") for c in (750000,) for n in (False, True)]


def _b(x):
    return "true" if x else "false"


def _money(x):
    return "${:,}".format(x)


def build_source():
    with open(SRC) as fh:
        src = fh.read()
    items = []
    for combo in COMBOS:
        fields = "\n".join("        -- %s: %s" % (k, _b(v)) for k, v in zip(rules_ftca.INPUTS, combo))
        items.append("      output of CountScreen with {\n%s\n      }" % fields)
    recs = []
    for d, f, c, n in REC:
        recs.append("      output of Recovery with {\n        -- compensatory_damages: %s\n        -- government_fault_share: %s\n"
                    "        -- sum_certain: %s\n        -- newly_discovered_evidence: %s\n      }" % (_money(d), f, _money(c), _b(n)))
    extra = """
# Conformance (generated)

```catala
declaration scope Conformance:
  output screens content list of CountScreen
  output recoveries content list of Recovery

scope Conformance:
  definition screens equals [
%s
  ]
  definition recoveries equals [
%s
  ]
```
""" % (";\n".join(items), ";\n".join(recs))
    return src + extra


def find_clerk():
    c = shutil.which("clerk")
    if c:
        return c
    home = os.path.expanduser("~/.opam/catala/bin/clerk")
    return home if os.path.exists(home) else None


class CatalaConformance(unittest.TestCase):
    def test_python_mirror_matches_catala(self):
        clerk = find_clerk()
        if not clerk:
            self.skipTest("clerk (Catala) not installed")
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "conformance.catala_en")
        with open(path, "w") as fh:
            fh.write(build_source())
        env = dict(os.environ)
        env["PATH"] = os.path.dirname(clerk) + os.pathsep + env.get("PATH", "")
        out = subprocess.run([clerk, "run", "conformance.catala_en", "-s", "Conformance"], cwd=tmp, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertEqual(out.returncode, 0, out.stdout[-3000:])
        text = out.stdout
        surv = re.findall(r"survives:\s*(true|false)", text)
        dfb = re.findall(r"discretionary_bar:\s*(true|false)", text)
        itb = re.findall(r"intentional_tort_bar:\s*(true|false)", text)
        self.assertEqual(len(surv), len(COMBOS))
        for k, combo in enumerate(COMBOS):
            py = rules_ftca.screen(dict(zip(rules_ftca.INPUTS, combo)))
            self.assertEqual(py["survives"], surv[k] == "true", "survives, combo %r" % (combo,))
            self.assertEqual(py["discretionary_bar"], dfb[k] == "true", "discretionary_bar, combo %r" % (combo,))
            self.assertEqual(py["intentional_tort_bar"], itb[k] == "true", "intentional_tort_bar, combo %r" % (combo,))
        rec = re.findall(r"recoverable:\s*\$([\d,]+\.\d+)", text)
        cap = re.findall(r"capped:\s*(true|false)", text)
        self.assertEqual(len(rec), len(REC))
        for k, (d, f, c, n) in enumerate(REC):
            py = rules_ftca.recovery(d, float(f), c, n)
            self.assertAlmostEqual(py["recoverable"], float(rec[k].replace(",", "")), places=2)
            self.assertEqual(py["capped"], cap[k] == "true")
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
