"""Verify the explicit finite strategy certificate for F_R(7^7) >= 3.

The checker reads only the 224 states listed in the proof Markdown. It does
not enumerate the full 8**7 height-vector state space or solve the game by DP.
"""

from pathlib import Path
import re

WIDTH = 7
MOVE_RE = re.compile(r"([VS])(\d+)→([SH])(\d+)→(Q\d{3})")


def canonical(x):
    x = tuple(x)
    xr = tuple(reversed(x))
    return min(x, xr)


def apply_move(x, name):
    kind = name[0]
    start = int(name[1:]) - 1
    width = {"V": 1, "S": 2, "H": 3}[kind]
    minimum = min(x[start:start + width])
    value = minimum - (4 - width)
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


def parse_certificate(document):
    start = document.index("## 3. 有限応手証明書")
    end = document.index("## 4. 有限帰納法", start)
    states = {}
    for line in document[start:end].splitlines():
        if not line.startswith("| Q"):
            continue
        parts = [part.strip() for part in line.strip().strip("|").split("|")]
        ident, budget = parts[0], int(parts[1])
        state_match = re.fullmatch(r"\((\d+(?:,\d+){6})\)", parts[2])
        assert state_match, (ident, parts[2])
        state = tuple(map(int, state_match.group(1).split(",")))
        assert all(0 <= h <= 7 for h in state)
        assert canonical(state) == state, ("not canonical", ident, state)
        key = (state, budget)
        assert key not in states, ("duplicate state/budget", ident)
        reply = parts[3]
        if reply.startswith("終端："):
            terminal = reply
            moves = []
        else:
            terminal = None
            moves = []
            tokens = [token.strip() for token in reply.split(";")]
            for token in tokens:
                match = MOVE_RE.fullmatch(token)
                assert match, (ident, token)
                left_type, left_pos, right_type, right_pos, target = match.groups()
                moves.append((left_type + left_pos, right_type + right_pos, target))
        states[key] = {"id": ident, "terminal": terminal, "moves": moves}
    return states


def verify(document):
    states = parse_certificate(document)
    by_id = {entry["id"]: key for key, entry in states.items()}
    assert len(by_id) == len(states) == 224

    empty = (7,) * 7
    root_after = apply_move(empty, "H3")
    assert root_after == (7, 7, 6, 6, 6, 7, 7)
    root = (canonical(root_after), 2)
    assert by_id["Q001"] == root

    edge_count = 0
    terminal_no_legal = 0
    terminal_only_s = 0
    budget_states = {0: 0, 1: 0, 2: 0}
    budget_edges = {0: 0, 1: 0, 2: 0}
    budget_terminals = {0: 0, 1: 0, 2: 0}

    for (state, budget), entry in states.items():
        budget_states[budget] += 1
        all_left = legal_moves(state, "L")
        allowed_left = {
            name: result for name, result in all_left.items()
            if not (name.startswith("S") and budget == 0)
        }

        if entry["terminal"] is not None:
            assert not allowed_left, ("false terminal", entry["id"], allowed_left)
            budget_terminals[budget] += 1
            if not all_left:
                terminal_no_legal += 1
                assert entry["terminal"] == "終端：左に合法手なし"
            else:
                terminal_only_s += 1
                assert budget == 0
                assert all(name.startswith("S") for name in all_left)
                assert entry["terminal"] == "終端：合法手はすべてS（残予算0）"
            continue

        listed_left = [left for left, _, _ in entry["moves"]]
        assert len(listed_left) == len(set(listed_left)), ("duplicate left move", entry["id"])
        assert set(listed_left) == set(allowed_left), (
            "left move coverage", entry["id"], set(allowed_left), set(listed_left)
        )

        for left_name, right_name, target_id in entry["moves"]:
            after_left = allowed_left[left_name]
            right_options = legal_moves(after_left, "R")
            assert right_name in right_options, (
                "illegal right response", entry["id"], left_name, right_name, after_left
            )
            after_right = right_options[right_name]
            next_budget = budget - int(left_name.startswith("S"))
            target = canonical(after_right)
            assert target_id in by_id, ("missing target id", entry["id"], target_id)
            assert by_id[target_id] == (target, next_budget), (
                "wrong target", entry["id"], left_name, right_name, target_id,
                target, next_budget, by_id[target_id]
            )
            assert sum(target) < sum(state), ("height sum did not decrease", entry["id"], target_id)
            edge_count += 1
            budget_edges[budget] += 1

    visited = set()
    stack = [root]
    while stack:
        key = stack.pop()
        if key in visited:
            continue
        visited.add(key)
        entry = states[key]
        for _, _, target_id in entry["moves"]:
            stack.append(by_id[target_id])
    assert visited == set(states), ("unreachable rows", len(set(states) - visited))

    assert edge_count == 505
    assert terminal_no_legal == 47
    assert terminal_only_s == 19
    assert budget_states == {0: 103, 1: 91, 2: 30}
    assert budget_edges == {0: 115, 1: 280, 2: 110}
    assert budget_terminals == {0: 41, 1: 20, 2: 5}
    return {
        "states": len(states),
        "responses": edge_count,
        "terminal_no_legal": terminal_no_legal,
        "terminal_only_S_over_budget": terminal_only_s,
        "budget_states": budget_states,
        "budget_responses": budget_edges,
    }


if __name__ == "__main__":
    proof = Path(__file__).resolve().parents[1] / "proofs" / "empty-board-right-first-lower-bound-3.md"
    result = verify(proof.read_text(encoding="utf-8"))
    print("opening: Right H(3,4,5) -> (7,7,6,6,6,7,7)")
    print("certificate states:", result["states"])
    print("verified Left-move / Right-response pairs:", result["responses"])
    print("terminal: no Left legal move =", result["terminal_no_legal"])
    print("terminal: only S available but budget 0 =", result["terminal_only_S_over_budget"])
    print("budget distribution:", result["budget_states"])
    print("PASS: explicit finite certificate verified; no 8**7 enumeration")
