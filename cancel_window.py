"""Offline cancellation exercise. Run with Python 3.10+ and no dependencies.

This checks one fictional, fully observed interval. It never connects to an
account, sends an order, or decides whether an order should be placed.
Prepared with OpenAI Codex.
"""

from dataclasses import dataclass, replace


# The test harness isolates one run, paper account and instrument, starting flat.
# Numbers are local observation steps, not timestamps from different machines.
# A reviewer has already mapped the two deliveries of b2 to one execution.
# Each tuple is (step, order, execution, positive units for this fill).
RECEIPTS = ((1, "B", "b1", 3), (4, "B", "b2", 2), (6, "B", "b2", 2),
            (11, "S", "s1", 1))
# (order, cancel requested at, terminal cancellation seen at, cumulative fills)
CANCELS = (("B", 3, 7, 5), ("S", 8, 13, 1))
# All individual application position changes, including reversals.
CHANGES = ((2, "b1", 3), (5, "b2", 2), (12, "s1", -1))
ORDERS = {"B": (10, 1), "S": (3, -1)}  # original size, direction


@dataclass(frozen=True)
class Case:
    receipts: tuple = RECEIPTS
    cancels: tuple = CANCELS
    changes: tuple = CHANGES
    complete: bool = True  # reviewer verified scope, order, coverage and linkage
    requested: int = 14   # start of the position read
    received: int = 15
    position: int | None = 4
    available: int | None = 4


def review(case):
    """Test agreement with this specific fixture at the end of the interval."""
    if not case.complete:
        return "unverified", "scope, identity or coverage gap"

    for rows in (case.receipts, case.changes):
        steps = [row[0] for row in rows]
        if steps != sorted(set(steps)):
            return "unverified", "missing observation order"

    seen = {}
    totals = dict.fromkeys(ORDERS, 0)
    for step, order, key, units in case.receipts:
        if order not in ORDERS or not key or type(units) is not int or units <= 0:
            return "unverified", "unmapped or invalid fill"
        if key in seen:
            if seen[key][1:] != (order, units):
                return "unverified", "conflicting execution identity"
            continue
        seen[key] = (step, order, units)
        totals[order] += units

    if sorted(row[0] for row in case.cancels) != sorted(ORDERS):
        return "unverified", "need one terminal record per order"
    for order, request, terminal, filled in case.cancels:
        if request is None or terminal is None or request >= terminal:
            return "unverified", "no confirmed cancellation after request"
        if not any(request < step < terminal and source == order
                   for step, source, _ in seen.values()):
            return "unverified", "race not observed on both orders"
        if type(filled) is not int or filled != totals[order] or filled >= ORDERS[order][0]:
            return "unverified", "terminal and unique fill evidence disagree"

    # This fixture requires booking each fill once in first-observed order.
    expected = [(key, units * ORDERS[order][1])
                for key, (_, order, units) in seen.items()]
    if any(key not in seen for _, key, _ in case.changes):
        return "unverified", "unlinked change"
    if any(step <= seen[key][0] or type(delta) is not int
           for step, key, delta in case.changes):
        return "unverified", "change timing or units outside fixture"
    actual = [(key, delta) for _, key, delta in case.changes]
    if actual != expected:
        return "failed", "individual position changes differ"

    last = max([row[2] for row in case.cancels]
               + [row[0] for row in case.receipts + case.changes])
    if type(case.requested) is not int or type(case.received) is not int:
        return "unverified", "incomplete read timing"
    if not last < case.requested < case.received:
        return "unverified", "read did not start after the evidence settled"
    net = sum(delta for _, delta in expected)
    if type(case.position) is not int:
        return "unverified", "no integer position"
    if case.position != net:
        return "failed", "position differs from the complete fixture"
    if type(case.available) is not int or case.available != net:
        return "unverified", "availability missing or different"
    return "passed", f"fills, journal and read agree on {net} units at this checkpoint"


def examples():
    base = Case()
    yield "linked replay", base, "passed"
    yield "request only", replace(base, cancels=CANCELS[:1]), "unverified"
    yield "pending", replace(base, cancels=CANCELS[:1] + (("S", 8, None, 1),)), "unverified"
    yield "stale read", replace(base, requested=7), "unverified"
    yield "reports two free", replace(base, available=2), "unverified"
    yield "no availability", replace(base, available=None), "unverified"
    yield "missing source", replace(base, receipts=RECEIPTS[:1] + RECEIPTS[3:]), "unverified"
    yield "identity clash", replace(base, receipts=RECEIPTS + ((14, "B", "b2", 3),)), "unverified"
    yield "net only", replace(base, complete=False), "unverified"
    yield "late fill omitted", replace(base, changes=CHANGES[:-1]), "failed"
    spike = CHANGES[:2] + ((9, "b2", 2), (10, "b2", -2)) + CHANGES[2:]
    yield "hidden reversal", replace(base, changes=spike), "failed"
    yield "different balance", replace(base, position=5), "failed"


if __name__ == "__main__":
    for name, case, target in examples():
        result, why = review(case)
        print(f"{name:20} {result:10} {why}")
        if result != target:
            raise SystemExit(f"{name} expected {target}")
