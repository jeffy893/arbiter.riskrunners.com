"""Stage P2: FTCA screening rules. Python mirror of pipeline/catala/ftca.catala_en.

Each scope is a set of default-logic rules (see logic.py). `screen()` returns
the outputs and the trace of which rule decided each output, so reports can
show why a count survives or falls.

The conformance test (tests/test_catala_conformance.py) runs the Catala
interpreter on every combination of inputs and checks this file agrees.
"""
from .logic import Rule, resolve

INPUTS = (
    "private_person_analog",
    "presented_to_agency",
    "conduct_involves_judgment",
    "directive_prescribes_course",
    "judgment_policy_grounded",
    "arises_out_of_listed_tort",
    "independent_duty",
)

# Plain-language label for each input, and the key used in a case frame's "p" block.
INPUT_LABELS = {
    "private_person_analog": ("State law would hold a private person liable", "state_tort_analog"),
    "presented_to_agency": ("Presented in the SF-95 claim", "exhausted"),
    "conduct_involves_judgment": ("The conduct involved judgment or choice", "conduct_involves_judgment"),
    "directive_prescribes_course": ("A directive prescribed the course of action", "mandatory_directive"),
    "judgment_policy_grounded": ("That judgment was grounded in policy", "policy_grounded"),
    "arises_out_of_listed_tort": ("The claim arises out of a 2680(h) tort", "arises_out_of_listed_tort"),
    "independent_duty": ("The agency owed an independent duty (Sheridan)", "independent_duty"),
}

DISCRETIONARY = [
    Rule("DF0", "Base: no discretionary-function bar.",
         lambda c: True, lambda c: False, cite="28 U.S.C. 2680(a)"),
    Rule("DF1", "Exception: the conduct involved policy-grounded judgment, so the bar applies.",
         lambda c: c["conduct_involves_judgment"] and c["judgment_policy_grounded"],
         lambda c: True, overrides=["DF0"], cite="Berkovitz (1988); Gaubert (1991)"),
    Rule("DF2", "Exception to DF1: a directive prescribed the course of action, so there was no judgment to protect.",
         lambda c: c["directive_prescribes_course"],
         lambda c: False, overrides=["DF1"], cite="Berkovitz prong 1"),
]

INTENTIONAL = [
    Rule("IT0", "Base: no intentional-tort bar.",
         lambda c: True, lambda c: False, cite="28 U.S.C. 2680(h)"),
    Rule("IT1", "Exception: the claim arises out of a listed intentional tort, so the bar applies.",
         lambda c: c["arises_out_of_listed_tort"],
         lambda c: True, overrides=["IT0"], cite="28 U.S.C. 2680(h)"),
    Rule("IT2", "Exception to IT1: the government breached an independent duty, so the claim proceeds.",
         lambda c: c["independent_duty"],
         lambda c: False, overrides=["IT1"], cite="Sheridan v. United States (1988)"),
]

ALL_RULES = DISCRETIONARY + INTENTIONAL


def screen(ctx):
    """Run CountScreen. ctx maps every name in INPUTS to a bool."""
    missing = [k for k in INPUTS if k not in ctx]
    if missing:
        raise KeyError("missing inputs: %s" % ", ".join(missing))
    cognizable = bool(ctx["private_person_analog"] and ctx["presented_to_agency"])
    df, df_by, df_trace = resolve(DISCRETIONARY, ctx)
    it, it_by, it_trace = resolve(INTENTIONAL, ctx)
    survives = cognizable and not df and not it
    if not ctx["presented_to_agency"]:
        fell = "exhaustion"
    elif not ctx["private_person_analog"]:
        fell = "no private-person analog"
    elif df:
        fell = "discretionary function"
    elif it:
        fell = "intentional tort"
    else:
        fell = None
    return {
        "cognizable": cognizable,
        "discretionary_bar": df,
        "intentional_tort_bar": it,
        "survives": survives,
        "decided_by": {"discretionary_bar": df_by, "intentional_tort_bar": it_by},
        "trace": df_trace + it_trace,
        "fell_on": fell,
    }


def recovery(compensatory, fault_share, sum_certain, newly_discovered=False):
    """Run Recovery: apportion by fault where state law makes liability several, cap at the SF-95 sum (2675(b))."""
    apportioned = compensatory * fault_share
    capped = apportioned > sum_certain and not newly_discovered
    return {"apportioned": apportioned, "recoverable": sum_certain if capped else apportioned, "capped": capped}


# Federal rules the report lists alongside the encoded ones. Not executable here.
# State-law and case-specific rules go in the case frame ("state_rules").
REFERENCE_RULES = [
    ("28 U.S.C. 2679(a), (d)", "The United States is the only proper defendant; employees are witnesses, not defendants on these counts."),
    ("28 U.S.C. 2402", "FTCA actions against the United States are tried by the court without a jury. The tribunal to persuade is the judge."),
    ("28 U.S.C. 2674", "No punitive damages and no prejudgment interest."),
    ("28 U.S.C. 2675(b)", "The amount sued for cannot exceed the SF-95 sum certain without newly discovered evidence."),
    ("28 U.S.C. 2401(b)", "Claim presented within two years of accrual; suit filed within six months of the final denial."),
    ("28 U.S.C. 2677", "The Attorney General or a designee may settle a claim after suit is filed."),
    ("31 U.S.C. 1304", "Judgments and DOJ settlements are generally paid from the Judgment Fund, not the agency budget."),
]
