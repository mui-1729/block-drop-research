"""Verify the finite strategy certificate for F_L(7**7) >= 2.

Only the 103 explicitly listed certificate states are inspected. The checker
does not enumerate or solve the full 8**7 state space.
"""

from pathlib import Path
import re

WIDTH = 7
MOVE_RE = re.compile(r"([VS])(\d+)→([SH])(\d+)→(Q\d{3})")


def canonical(x):
    x = tuple(x)
    return min(x, tuple(reversed(x)))


def apply_move(x, name):
    kind = name[0]
    start = int(name[1:]) - 1
    width = {"V": 1, "S": 2, "H": 3}[kind]
    value = min(x[start:start + width]) - (4 - width)
    assert value >= 0, (x, name)
    y = list(x)
    for i in range(start, start + width):
        y[i] = value
    return tuple(y)


def legal_moves(x, player):
    specs = (("V", 1, 3), ("S", 2, 2)) if player == "L" else (("S", 2, 2), ("H", 3, 1))
    out = {}
    for kind, width, threshold in specs:
        for start in range(WIDTH - width + 1):
            if min(x[start:start + width]) >= threshold:
                name = f"{kind}{start + 1}"
                out[name] = apply_move(x, name)
    return out


def parse_initial_table(document):
    start = document.index("## 1. 初手13通りへの右の応手")
    end = document.index("## 2. 左右反転と残りS予算", start)
    rows = {}
    for line in document[start:end].splitlines():
        if not line.startswith("| V") and not line.startswith("| S"):
            continue
        p = [v.strip() for v in line.strip().strip("|").split("|")]
        left, right = p[0], p[1]
        m = re.fullmatch(r"\((\d+(?:,\d+){6})\)", p[2])
        assert m, (left, p[2])
        target = tuple(map(int, m.group(1).split(",")))
        budget = int(p[3])
        destination = p[4]
        assert left not in rows
        rows[left] = (right, target, budget, destination)
    return rows


def parse_graph(document):
    start = document.index("## 3. 有限応手証明書")
    end = document.index("## 4. 有限帰納法", start)
    states = {}
    for line in document[start:end].splitlines():
        if not line.startswith("| Q"):
            continue
        p = [v.strip() for v in line.strip().strip("|").split("|")]
        ident, budget = p[0], int(p[1])
        m = re.fullmatch(r"\((\d+(?:,\d+){6})\)", p[2])
        assert m, (ident, p[2])
        state = tuple(map(int, m.group(1).split(",")))
        assert canonical(state) == state
        key = (state, budget)
        assert key not in states
        reply = p[3]
        if reply.startswith("終端："):
            terminal, moves = reply, []
        else:
            terminal, moves = None, []
            for token in reply.split(";"):
                m2 = MOVE_RE.fullmatch(token.strip())
                assert m2, (ident, token)
                lt, lp, rt, rp, target = m2.groups()
                moves.append((lt + lp, rt + rp, target))
        states[key] = {"id": ident, "terminal": terminal, "moves": moves}
    return states


def verify(document):
    initial = parse_initial_table(document)
    graph = parse_graph(document)
    by_id = {entry["id"]: key for key, entry in graph.items()}
    assert len(initial) == 13
    assert len(graph) == len(by_id) == 103

    empty = (7,) * 7
    all_initial = legal_moves(empty, "L")
    assert set(initial) == set(all_initial)

    graph_roots = set()
    for left_name, (right_name, stated_target, stated_budget, destination) in initial.items():
        after_left = all_initial[left_name]
        assert right_name in legal_moves(after_left, "R")
        actual = canonical(legal_moves(after_left, "R")[right_name])
        budget = 1 - int(left_name.startswith("S"))
        assert stated_budget == budget
        assert actual == stated_target
        if destination == "seven-v2-lower-bound.md":
            assert budget == 1
            assert actual == canonical((2, 2, 7, 7, 7, 7, 7))
        else:
            assert destination in by_id
            assert by_id[destination] == (actual, budget)
            graph_roots.add((actual, budget))

    assert len(graph_roots) == 4
    edge_count = 0
    no_legal = 0
    only_s = 0
    budget_states = {0: 0, 1: 0}
    budget_edges = {0: 0, 1: 0}
    budget_terminals = {0: 0, 1: 0}
    for (state, budget), entry in graph.items():
        budget_states[budget] += 1
        all_left = legal_moves(state, "L")
        allowed = {n: v for n, v in all_left.items() if not (n.startswith("S") and budget == 0)}
        if entry["terminal"] is not None:
            assert not allowed
            budget_terminals[budget] += 1
            if not all_left:
                no_legal += 1
                assert entry["terminal"] == "終端：左に合法手なし"
            else:
                only_s += 1
                assert budget == 0 and all(n.startswith("S") for n in all_left)
                assert entry["terminal"] == "終端：合法手はSのみ（残予算0）"
            continue

        listed = [left for left, _, _ in entry["moves"]]
        assert len(listed) == len(set(listed))
        assert set(listed) == set(allowed), ("left move coverage", entry["id"])
        for left, right, target_id in entry["moves"]:
            after_left = allowed[left]
            right_options = legal_moves(after_left, "R")
            assert right in right_options, ("illegal right response", entry["id"], left, right)
            target = canonical(right_options[right])
            next_budget = budget - int(left.startswith("S"))
            assert target_id in by_id
            assert by_id[target_id] == (target, next_budget), ("wrong target", entry["id"], target_id)
            assert sum(target) < sum(state)
            edge_count += 1
            budget_edges[budget] += 1

    visited = set()
    stack = list(graph_roots)
    while stack:
        key = stack.pop()
        if key in visited:
            continue
        visited.add(key)
        for _, _, target_id in graph[key]["moves"]:
            stack.append(by_id[target_id])
    assert visited == set(graph)

    assert edge_count == 205
    assert no_legal == 12 and only_s == 18
    assert budget_states == {0: 94, 1: 9}
    assert budget_edges == {0: 168, 1: 37}
    assert budget_terminals == {0: 28, 1: 2}
    return {
        "initial_moves": len(initial),
        "certificate_states": len(graph),
        "responses": edge_count,
        "terminal_no_legal": no_legal,
        "terminal_only_S_over_budget": only_s,
        "budget_states": budget_states,
        "budget_responses": budget_edges,
    }


if __name__ == "__main__":
    proof = Path(__file__).resolve().parents[1] / "proofs" / "empty-board-left-first-lower-bound-2.md"
    result = verify(proof.read_text(encoding="utf-8"))
    print("all 13 Left opening moves and Right replies verified")
    print("certificate states:", result["certificate_states"])
    print("verified Left-move / Right-response pairs:", result["responses"])
    print("terminal: no Left legal move =", result["terminal_no_legal"])
    print("terminal: only S available but budget 0 =", result["terminal_only_S_over_budget"])
    print("budget distribution:", result["budget_states"])
    print("PASS: finite certificate verified; no 8**7 enumeration")
