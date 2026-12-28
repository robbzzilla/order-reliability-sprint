"""Exact whole-receipt allocation check for small, pre-grouped, redacted batches."""
import argparse
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re
import sys

HEADER = "pool,currency,kind,id,amount_minor"
DEMO = """pool,currency,kind,id,amount_minor
NORTH,USD,invoice,I1,12000
NORTH,USD,invoice,I2,8000
NORTH,USD,receipt,R1,4000
NORTH,USD,receipt,R2,8000
NORTH,USD,receipt,R3,8000
EAST,USD,invoice,I3,12000
EAST,USD,invoice,I4,8000
EAST,USD,receipt,R4,5000
EAST,USD,receipt,R5,5000
EAST,USD,receipt,R6,10000
WEST,USD,invoice,I5,6000
WEST,USD,invoice,I6,9000
WEST,USD,invoice,I7,5000
WEST,USD,receipt,R7,2000
WEST,USD,receipt,R8,4000
WEST,USD,receipt,R9,5000
WEST,USD,receipt,R10,9000
"""
ALIAS = re.compile("[A-Z][A-Z0-9_-]{0,31}")
MAX_BYTES = 131072
MAX_SIDE = 10


def parse(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Use at most 128 KiB per run.")
    try:
        text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    except UnicodeError:
        raise ValueError("Use UTF-8.") from None
    lines = text.removesuffix("\n").split("\n")
    if lines[0] != HEADER or not 2 <= len(lines) <= 1001:
        raise ValueError("Expected " + HEADER + " and 1 to 1000 data rows.")
    pools = defaultdict(lambda: ([], []))
    seen = {}
    for line, row in enumerate(lines[1:], 2):
        values = row.split(",")
        if len(values) != 5:
            raise ValueError(f"Line {line} needs five plain comma-separated values.")
        group, currency, kind, uid, amount = values
        if not (ALIAS.fullmatch(group) and ALIAS.fullmatch(uid)):
            raise ValueError(f"Line {line} has an invalid pool or ID alias.")
        if not re.fullmatch("[A-Z]{3}", currency):
            raise ValueError(f"Line {line} needs a three-letter currency code.")
        if kind not in ("invoice", "receipt"):
            raise ValueError(f"Line {line} needs kind invoice or receipt.")
        if not re.fullmatch("[1-9][0-9]{0,11}", amount):
            raise ValueError(f"Line {line} needs a positive integer of up to 12 digits.")
        key = (kind, uid)
        if key in seen:
            raise ValueError(f"Repeated {kind} ID on lines {seen[key]} and {line}.")
        seen[key] = line
        pools[group, currency][kind == "receipt"].append(
            {"id": uid, "line": line, "minor": int(amount)})
    return pools


def assignments(invoices, receipts):
    """Count exact allocations. For each invoice, count sets that can extend to a full solution."""
    names = [r["id"] for r in receipts]
    targets = [r["minor"] for r in invoices]
    full = (1 << len(names)) - 1

    def labels(mask):
        return [name for j, name in enumerate(names) if mask & (1 << j)]

    by_amount = defaultdict(list)
    for mask in range(1, full + 1):
        subtotal = sum(r["minor"] for j, r in enumerate(receipts) if mask & (1 << j))
        by_amount[subtotal].append(mask)

    def options(index, free):
        return (m for m in by_amount[targets[index]] if m & free == m)

    @lru_cache(maxsize=None)
    def count(index, free):
        if index == len(targets):
            return int(free == 0)
        return sum(count(index + 1, free ^ m) for m in options(index, free))

    ways = count(0, full)
    if not ways:
        return 0, [], []
    # Every state here has both a valid history and at least one complete continuation.
    free_sets = {full}
    choices = []
    for index, bill in enumerate(invoices):
        next_sets, feasible = set(), set()
        for free in free_sets:
            for mask in options(index, free):
                if count(index + 1, free ^ mask):
                    next_sets.add(free ^ mask)
                    feasible.add(mask)
        choices.append({"invoice": bill["id"], "distinct_sets": len(feasible),
                        "examples": [labels(m) for m in sorted(feasible)[:2]]})
        free_sets = next_sets

    def witness(rank):
        remaining = full
        pairs = {}
        for i, bill in enumerate(invoices):
            for mask in options(i, remaining):
                completions = count(i + 1, remaining ^ mask)
                if rank < completions:
                    pairs[bill["id"]] = labels(mask)
                    remaining ^= mask
                    break
                rank -= completions
        return pairs

    return ways, choices, [witness(rank) for rank in range(min(2, ways))]


def review(data):
    reports = []
    for (pool, currency), (bills, receipts) in sorted(parse(data).items()):
        for side in (bills, receipts):
            side.sort(key=lambda row: row["id"])
        due = sum(row["minor"] for row in bills)
        paid = sum(row["minor"] for row in receipts)
        row = {"pool": pool, "currency": currency, "invoices": bills, "receipts": receipts,
               "due_minor": due, "received_minor": paid, "difference_minor": paid - due,
               "allocation_count": None, "invoice_choices": [], "examples": []}
        if not bills or not receipts:
            status = "MISSING_SIDE"
        elif due != paid:
            status = "TOTALS_DIFFER"
        elif max(len(bills), len(receipts)) > MAX_SIDE:
            status = "OUTSIDE_LIMIT"
        else:
            ways, choices, examples = assignments(bills, receipts)
            row.update(allocation_count=ways, invoice_choices=choices, examples=examples)
            status = ("NO_ALLOCATION" if ways == 0 else
                      "ONE_CANDIDATE" if ways == 1 else "AMBIGUOUS")
        row["status"] = status
        reports.append(row)
    return {"rule": "Use each whole receipt once in its pool and currency. Human review required.",
            "groups": reports}


def readable(result):
    yield result["rule"]
    yield "All amounts in minor units. @ marks the physical CSV line."
    for group in result["groups"]:
        ways = group["allocation_count"]
        label = "search skipped" if ways is None else f"{ways} complete allocation" + ("" if ways == 1 else "s")
        yield ""
        yield f"{group['pool']}  {group['currency']}  {group['status']}  |  {label}"
        yield (f"  Due {group['due_minor']}  Received {group['received_minor']}  "
               f"Difference {group['difference_minor']:+d}")
        for key in ("invoices", "receipts"):
            refs = [f"{r['id']}@{r['line']}={r['minor']}" for r in group[key]]
            yield "  " + key.capitalize() + "  " + (", ".join(refs) if refs else "missing")
        for n, example in enumerate(group["examples"], 1):
            items = (bill + " <- " + " + ".join(paid) for bill, paid in example.items())
            yield f"  Example {n}  " + "  |  ".join(items)
        uncertain = [c["invoice"] for c in group["invoice_choices"] if c["distinct_sets"] > 1]
        if uncertain:
            yield "  Multiple options across all allocations  " + ", ".join(uncertain)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--demo", action="store_true", help="Use only fictional rows.")
    src.add_argument("--file", type=Path, help="Read an authorized local plain CSV.")
    parser.add_argument("--text", action="store_true", help="Print a short report instead of JSON.")
    args = parser.parse_args()
    try:
        if args.demo:
            raw = DEMO.encode("ascii")
        else:
            if not args.file.is_file():
                raise OSError()
            with args.file.open("rb") as stream:
                raw = stream.read(MAX_BYTES + 1)
        result = review(raw)
    except (OSError, ValueError) as exc:
        print("Use a readable local file." if isinstance(exc, OSError) else str(exc), file=sys.stderr)
        return 2
    print("\n".join(readable(result)) if args.text else json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
