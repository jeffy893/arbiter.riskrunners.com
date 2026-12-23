"""Default logic: the general-case-with-exceptions structure that Catala encodes.

A rule applies when its condition holds. A rule wins when it applies and no
other applicable rule overrides it. Two winners with no priority between them
is a conflict, which a rule base must not contain.

This module is the executable Python mirror of the Catala sources in
pipeline/catala/. Keep the two in step.
"""


class Rule(object):
    def __init__(self, rid, text, when, value, overrides=(), cite=""):
        self.id = rid
        self.text = text
        self.when = when
        self.value = value
        self.overrides = tuple(overrides)
        self.cite = cite


class Conflict(Exception):
    pass


def _closure(rules):
    """Overrides are transitive, as in Catala's exception tree: an exception to an
    exception also beats the base case."""
    direct = {r.id: set(r.overrides) for r in rules}
    out = {}
    for rid in direct:
        seen, stack = set(), list(direct[rid])
        while stack:
            x = stack.pop()
            if x not in seen:
                seen.add(x)
                stack.extend(direct.get(x, ()))
        out[rid] = seen
    return out


def resolve(rules, ctx):
    """Return (value, winning_rule_id, trace). trace lists (id, status) per rule."""
    beats = _closure(rules)
    applicable = [r for r in rules if r.when(ctx)]
    ids = set(r.id for r in applicable)
    live = [r for r in applicable
            if not any(o is not r and r.id in beats[o.id] for o in applicable)]
    trace = []
    for r in rules:
        if r in live:
            trace.append((r.id, "wins"))
        elif r.id in ids:
            trace.append((r.id, "overridden"))
        else:
            trace.append((r.id, "does not apply"))
    if not live:
        return None, None, trace
    if len(live) > 1:
        raise Conflict("Rules %s all apply with no priority between them"
                       % ", ".join(r.id for r in live))
    return live[0].value(ctx), live[0].id, trace
