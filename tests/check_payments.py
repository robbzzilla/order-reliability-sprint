"""Compare the reviewer with independent direct enumeration. Python 3.10+, no dependencies."""
from collections import defaultdict
from itertools import combinations, permutations, product
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

SCRIPT = Path(__file__).resolve().parent.parent / "skills/review-split-payments/scripts/review.py"
api = runpy.run_path(str(SCRIPT))
review, demo = api["review"], api["DEMO"]
header, *rows = demo.strip().splitlines()


def csv(*lines):
    return ("\n".join((header, *lines)) + "\n").encode()


def batch(due, paid):
    return csv(*(f"P,USD,invoice,I{i},{v}" for i, v in enumerate(due)),
               *(f"P,USD,receipt,R{i},{v}" for i, v in enumerate(paid)))


def outcomes(receipts, n):
    # Each receipt independently picks an invoice. Group placements by resulting balances.
    valid = defaultdict(set)
    for selection in product(range(n), repeat=len(receipts)):
        totals, picked = [0] * n, [[] for _ in range(n)]
        for j, k in enumerate(selection):
            totals[k] += receipts[j]
            picked[k].append(f"R{j}")
        if min(totals) > 0:
            valid[tuple(totals)].add(tuple(map(tuple, picked)))
    return valid


def exhaustive():
    checked, multiple = 0, 0
    for m in range(1, 6):
        for paid in product((1, 2, 3), repeat=m):
            total = sum(paid)
            for n in range(1, 5 if m <= 4 else 4):
                valid = outcomes(paid, n)
                for splits in combinations(range(1, total), n - 1):
                    due = tuple(b - a for a, b in zip((0, *splits), (*splits, total)))
                    expected = valid.get(due, set())
                    group, = review(batch(due, paid))["groups"]
                    assert group["allocation_count"] == len(expected), (due, paid)
                    witnesses = {tuple(tuple(v[f"I{j}"]) for j in range(n)) for v in group["examples"]}
                    assert witnesses <= expected and len(witnesses) == min(2, len(expected))
                    assert len(group["examples"]) == len(witnesses)
                    status = ["NO_ALLOCATION", "ONE_CANDIDATE", "AMBIGUOUS"][min(len(expected), 2)]
                    assert group["status"] == status
                    assert len(group["invoice_choices"]) == (n if expected else 0)
                    for j, inv in enumerate(group["invoice_choices"]):
                        possible = {item[j] for item in expected}
                        assert inv["invoice"] == f"I{j}" and inv["distinct_sets"] == len(possible)
                        sample = set(map(tuple, inv["examples"]))
                        assert sample <= possible and len(sample) == min(2, len(possible))
                    checked += 1
                    multiple += len(expected) > 1
    return checked, multiple


def controls():
    east, north, west = review(demo.encode())["groups"]
    assert [(g["allocation_count"], g["due_minor"], g["received_minor"])
            for g in (east, north, west)] == [(0, 20000, 20000), (2, 20000, 20000), (1, 20000, 20000)]
    assert west["examples"] == [{"I5": ["R7", "R8"], "I6": ["R10"], "I7": ["R9"]}]
    for order in permutations(rows[:5]):
        sample, = review(csv(*order))["groups"]
        for key in ("invoice_choices", "examples", "allocation_count", "status"):
            assert sample[key] == north[key]
        for item in sample["invoices"] + sample["receipts"]:
            assert order[item["line"] - 2].split(",")[3] == item["id"]
    equal, = review(batch([1] * 10, [1] * 10))["groups"]
    assert equal["allocation_count"] == 3628800
    assert all(item["distinct_sets"] == 10 for item in equal["invoice_choices"])
    assert equal["examples"][0]["I0"] == equal["examples"][1]["I0"]
    mixed, = review(batch([1, 2, 2], [1, 2, 2]))["groups"]
    assert [i["distinct_sets"] for i in mixed["invoice_choices"]] == [1, 2, 2]
    for amounts, amounts2, reason in [
        ([1], [2], "TOTALS_DIFFER"), ([1] * 11, [11], "OUTSIDE_LIMIT"),
        ([11], [1] * 11, "OUTSIDE_LIMIT"), ([], [6], "MISSING_SIDE"), ([1], [], "MISSING_SIDE")
    ]:
        record, = review(batch(amounts, amounts2))["groups"]
        assert record["status"] == reason and record["allocation_count"] is None
        assert record["difference_minor"] == sum(amounts2) - sum(amounts)
        assert not record["examples"] and not record["invoice_choices"]
    assert review(batch([999999999999], [999999999999]))["groups"][0]["allocation_count"] == 1
    groups = review(csv("A,USD,invoice,X,8", "B,USD,receipt,Y,8", "A,CAD,receipt,X,8"))["groups"]
    assert [g["status"] for g in groups] == ["MISSING_SIDE"] * 3
    assert review(b"\xef\xbb\xbf" + csv(*rows).replace(b"\n", b"\r\n")) == review(demo.encode())
    assert review(demo.strip().encode()) == review(demo.encode())
    bad = [b"", b"\xff", b"X\n" + csv(*rows), b"A" * 131073, csv(*rows, ""),
           csv(rows[0], rows[0]), csv(*rows, "X,EUR,receipt,R10,5"),
           csv(rows[0].upper()), csv(rows[0].lower()), csv(rows[2] + ","),
           csv('A,EUR,receipt,"R1",1'), csv("A,US,receipt,R1,5"),
           csv("=SUM,USD,invoice,X,1"), csv("A,USD,invoice,+A,1"),
           csv("X" * 33 + ",USD,invoice,X,4"), csv("A,USD,receipt,ID\x00,3"),
           csv(*(f"P,USD,invoice,I{i},1" for i in range(1001)))]
    bad.extend(csv("A,USD,receipt,R1," + v) for v in
               ["", "0", "+1", "-1", "3.5", "10 ", "003", "6e3", "２", "1234567890123", "01/04", "=1"])
    for raw in bad:
        try:
            review(raw)
        except ValueError:
            continue
        raise AssertionError("Expected rejection")
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "fictional.csv"
        for raw, rc in [(demo.encode(), 0), (b"private_field", 2)]:
            path.write_bytes(raw)
            p = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--file", str(path)],
                               capture_output=True, cwd=tmp)
            assert p.returncode == rc and path.read_bytes() == raw and list(Path(tmp).iterdir()) == [path]
            if rc:
                assert p.stdout == b"" and raw not in p.stderr
            else:
                assert json.loads(p.stdout) == review(raw)
    return len(bad)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    rejected = controls()
    checked, ambiguous = exhaustive()
    print(f"{checked} balanced cases, {ambiguous} ambiguous, 120 orders, {rejected} invalid inputs. OK.")
