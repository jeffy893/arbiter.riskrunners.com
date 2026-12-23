"""Stage P4: the bounded move set. IDEA/GDELT codes and Goldstein scores as coded
in state.riskrunners.com/js/moves.js, with a first legal analogue for each.
The legal analogues are a hypothesis to calibrate, not a finding."""

MOVES = [
    ("Yield", "01", 5.0, "Concede a point, stipulate, withdraw a claim"),
    ("Consult", "03", 4.0, "Meet and confer, pre-suit discussion"),
    ("Endorse", "04", 3.5, "Adopt the other side's framing on a point"),
    ("Promise", "05", 4.5, "Undertaking or assurance of future conduct"),
    ("Grant", "06", 6.0, "Waive a defense, grant an extension, give access"),
    ("Reward", "07", 7.0, "Cooperation credit, settlement discount"),
    ("Agree", "08", 6.5, "Stipulation, settlement agreement"),
    ("Cooperate", "30", 7.5, "Joint motion, shared discovery"),
    ("Propose", "10", 2.5, "Settlement offer, proposed order"),
    ("Negotiate", "54", 4.0, "Mediation, settlement talks"),
    ("Reject", "11", -4.0, "Reject an offer, oppose a motion"),
    ("Accuse", "12", -5.0, "Allege breach, fraud or negligence"),
    ("Demand", "15", -6.0, "Demand letter, damages demand"),
    ("Warn", "16", -4.0, "Preservation notice, cease-and-desist"),
    ("Threaten", "17", -7.0, "Threat to sue or to seek sanctions"),
    ("Demonstrate", "18", -3.0, "Signal strength: volume of filings, early motions"),
    ("Investigate", "33", -2.0, "Discovery, subpoena, records request"),
    ("Sanction", "19", -6.5, "Motion for sanctions, fee shifting"),
    ("Expel", "20", -7.0, "Motion to dismiss or strike, exclude evidence"),
    ("Seize", "21", -9.0, "Attachment, garnishment, lien"),
    ("Force", "22", -10.0, "Enforce a judgment, contempt"),
]

BY_NAME = {m[0]: {"name": m[0], "code": m[1], "goldstein": m[2], "legal": m[3]} for m in MOVES}


def lookup(name):
    if name not in BY_NAME:
        raise KeyError("unknown statecraft move %r; use one of %s" % (name, ", ".join(BY_NAME)))
    return BY_NAME[name]
