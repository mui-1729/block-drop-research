"""Board-search-free O(1) exact Sprague-Grundy (SG) evaluator for 3x3, 4x4, and 5x5 impartial boards.

Uses the verified pre-period and periodic cycles from results/impartial-square-sg-345.json
to evaluate SG(n x n, r) for arbitrary integer r >= 0 and arbitrary disjunctive sums via Nim-XOR.

Examples:
    python -B evaluation/impartial-square-sg.py --self-test
    python -B evaluation/impartial-square-sg.py 4 66 4 99
    python -B evaluation/impartial-square-sg.py 3 0 4 1000000000000000000 5 1000000000000000000
"""
import json
from pathlib import Path
import sys

DATA_PATH = Path(__file__).resolve().parent.parent / "results" / "impartial-square-sg-345.json"
_DATA = None


def _load():
    global _DATA
    if _DATA is None:
        _DATA = json.loads(DATA_PATH.read_text(encoding="utf-8"))["sizes"]
    return _DATA


def sg(size: int, r: int) -> int:
    """Return exact Sprague-Grundy value of the empty (size x size) impartial board at budget r >= 0."""
    if not isinstance(r, int) or r < 0:
        raise ValueError(f"Budget r must be a non-negative integer, got {r!r}")
    key = str(size)
    data = _load()
    if key not in data:
        raise ValueError(f"Unsupported square size {size!r}; supported sizes are 3, 4, 5")
    entry = data[key]
    start = entry["empty_start"]
    if r < start:
        return entry["preperiod"][r]
    period = entry["period"]
    return entry["cycle"][(r - start) % period]


def sum_sg(components):
    """Evaluate disjunctive sum of impartial (size, r) components.

    Returns (nim_value, outcome) where outcome is 'N' if nim_value > 0 else 'P'.
    """
    nim = 0
    for size, r in components:
        nim ^= sg(size, r)
    return nim, ("N" if nim > 0 else "P")


def self_test():
    # 3x3: constant 3 for all r >= 0
    for r in (0, 1, 2, 10, 10**18):
        assert sg(3, r) == 3

    # 4x4: boundary & period-doubling checks (period 66 starting at r=42; mismatch at r=41)
    assert [sg(4, r) for r in range(10)] == [2, 2, 3, 1, 2, 2, 0, 0, 0, 0]
    assert sg(4, 41) == 3 and sg(4, 41 + 66) == 2
    for r in range(42, 200):
        assert sg(4, r) == sg(4, r + 66)
    # Disjunctive-sum separation of mod-33 equivalence: 66 == 99 (mod 33) yet SG(4,66)=1 != 5=SG(4,99)
    assert sg(4, 66) == 1 and sg(4, 99) == 5
    assert sum_sg([(4, 66), (4, 99)]) == (4, "N")
    assert sum_sg([(4, 66), (4, 66 + 66)]) == (0, "P")
    assert sum_sg([(4, 10**18), (4, 10**18 + 66)]) == (0, "P")

    # 5x5: boundary & period-930 checks (starts at r=877; mismatch at r=876)
    assert [sg(5, r) for r in range(10)] == [2, 1, 3, 0, 1, 0, 0, 0, 0, 1]
    assert sg(5, 876) != sg(5, 876 + 930)
    for r in range(877, 1900):
        assert sg(5, r) == sg(5, r + 930)
    # Large arbitrary-precision integer check + mixed 3x3 + 4x4 + 5x5 sum
    big = 10**30
    assert sg(5, big) == sg(5, big + 930)
    v3, v4, v5 = sg(3, big), sg(4, big), sg(5, big)
    assert sum_sg([(3, big), (4, big), (5, big)]) == (v3 ^ v4 ^ v5, "N" if (v3 ^ v4 ^ v5) else "P")
    print("Self-test passed: all 3x3, 4x4, 5x5 exact SG and disjunctive-sum assertions verified.")


def main(argv):
    if len(argv) == 2 and argv[1] == "--self-test":
        self_test()
        return
    if len(argv) < 3 or (len(argv) - 1) % 2 != 0:
        print("Usage: python -B evaluation/impartial-square-sg.py <size1> <r1> [<size2> <r2> ...]")
        print("       python -B evaluation/impartial-square-sg.py --self-test")
        sys.exit(1)
    comps = []
    for i in range(1, len(argv), 2):
        comps.append((int(argv[i]), int(argv[i + 1])))
    vals = [sg(n, r) for n, r in comps]
    nim, outcome = sum_sg(comps)
    parts = " + ".join(f"{n}x{n}(r={r})[*{v}]" for (n, r), v in zip(comps, vals))
    print(f"{parts} = *{nim} ({outcome})")


if __name__ == "__main__":
    main(sys.argv)
