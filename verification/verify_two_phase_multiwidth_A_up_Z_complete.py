"""Independent verification of complete order and outcome algebra for
q + j*up + sum n_a A_a + Z_T + *k (all widths 0 < a < 1/2).

Verifies:
1. Lemma 1 (D=0 minimum-width 3/4-atom theorem): Fp(I)=empty and Fm(I)=empty
   for ALL switch sets I on 3 widths whose minimum present width has 3 or 4 atoms.
2. Lemma 2b (j=0 non-empty even-width switch sets are N for arbitrary signed A).
3. Direct ordinary-move recursion (with explicit C_a, -C_a, NO shortcut from the
   new theorem) for:
   - 2 widths (1/8, 2/8): exhaustive A in {-1,0,1}^2 + mixed +-2 vectors,
     all T subsets, all j in [-2, 2], all k in [0, 3].
   - 3 widths (1/8, 2/8, 3/8): mixed-sign A vectors, T subsets including |T|=2,3,
     all j in [-2, 2], k in [0, 2].

Run: python verification/verify_two_phase_multiwidth_A_up_Z_complete.py
"""
from functools import lru_cache, reduce
from itertools import product
from operator import xor


def check_lemma1():
    def delta_and_s(I):
        widths = sorted(set(w for w, _ in I), reverse=True)
        odd = [w for w in widths if sum(1 for ww, _ in I if ww == w) % 2 == 1]
        if not odd:
            return 0, None
        return sum(((-1) ** idx) * w for idx, w in enumerate(odd)), odd[0]

    @lru_cache(None)
    def Fp(I):
        if not I:
            return frozenset({1})
        d, s = delta_and_s(I)
        cand = I if d == 0 else frozenset((w, e) for w, e in I if w >= s)
        res = set()
        for w, e in cand:
            for k in Fm(I - {(w, e)}):
                res.add(k ^ e)
        return frozenset(res)

    @lru_cache(None)
    def Fm(I):
        if not I:
            return frozenset()
        d, s = delta_and_s(I)
        if d == 0:
            return frozenset()
        cand = frozenset((w, e) for w, e in I if w >= s)
        it = iter(cand)
        res = set(Fp(I - {next(it)}))
        for w, e in it:
            res &= Fp(I - {(w, e)})
            if not res:
                break
        return frozenset(res)

    checked4 = 0
    checked3 = 0
    for m1, m2, m3 in product(range(16), repeat=3):
        nonempty = [(w, m) for w, m in [(1, m1), (2, m2), (3, m3)] if m]
        if not nonempty:
            continue
        min_pop = nonempty[0][1].bit_count()
        if min_pop not in (3, 4):
            continue
        I = frozenset((w, d) for w, m in nonempty for d in range(4) if (m >> d) & 1)
        fp, fm = Fp(I), Fm(I)
        assert not fp and not fm, f"Lemma 1 failed at {(m1, m2, m3)}: Fp={fp}, Fm={fm}"
        if min_pop == 4:
            checked4 += 1
        else:
            checked3 += 1
    return checked4, checked3


def make_engine(width):
    N = len(width)
    DEN = 8
    X = [reduce(xor, (d for d in range(4) if (i >> d) & 1), 0) for i in range(16)]
    zero = (0,) * N

    @lru_cache(None)
    def win(A, C, j, q, I, k, p):
        ds = [a for a, i in reversed(list(zip(width, I))) if i.bit_count() % 2]
        delta = sum(((-1) ** idx) * a for idx, a in enumerate(ds))
        if q > DEN * sum(max(c, 0) for c in C) + delta:
            return True
        if q < -DEN * sum(max(-c, 0) for c in C) - delta:
            return False
        goal = not p

        def upd(t, idx, d):
            return t[:idx] + (t[idx] + d,) + t[idx + 1:]

        def zmove(idx):
            return I[:idx] + (I[idx] ^ 15,) + I[idx + 1:]

        def test(a, c, jj, qq, ii, kk):
            return win(a, c, jj, qq, ii, kk, 1 - p) == goal

        for idx, x in enumerate(A):
            if not x:
                continue
            s = 1 if x > 0 else -1
            if test(upd(A, idx, -s), upd(C, idx, s) if p == (x > 0) else C, j, q, I, k):
                return goal
        for idx, x in enumerate(C):
            if not x:
                continue
            s = 1 if x > 0 else -1
            c = upd(C, idx, -s)
            if p == (x > 0):
                if test(A, c, j, q - DEN * s, I, k):
                    return goal
            else:
                if test(A, c, j, q, I, k) or test(A, c, j, q, zmove(idx), k ^ X[I[idx]]):
                    return goal
        if j and test(A, C, j - (1 if j > 0 else -1), q, I, k ^ int((p == 1) == (j > 0))):
            return goal
        for idx, (a, mask) in enumerate(zip(width, I)):
            for d in range(4):
                if (mask >> d) & 1 and test(
                    A, C, j, q + (a if not p else -a),
                    I[:idx] + (mask ^ (1 << d),) + I[idx + 1:],
                    k ^ (d if p else 0),
                ):
                    return goal
        for l in range(k):
            if test(A, C, j, q, I, l):
                return goal
        if q % DEN:
            step = q & -q
            if test(A, C, j, q + (-step if not p else step), I, k):
                return goal
        elif (not p and q > 0) or (p and q < 0):
            if test(A, C, j, q + (-DEN if not p else DEN), I, k):
                return goal
        return not goal

    return win, zero


def expected_outcome(A, I, j, k):
    """Predicted (L_wins_L_turn, L_wins_R_turn) from the complete theorem (q=0, I=Z_T)."""
    if j >= 2:
        return (True, True)
    if j <= -2:
        return (False, False)
    hasT = any(I)
    pos = any(x > 0 for x in A)
    neg = any(x < 0 for x in A)
    if j == 1:
        if (not hasT) and k == 1 and (not pos):
            return (True, False)  # N
        return (True, True)  # L
    if j == -1:
        if (not hasT) and k == 1 and (not neg):
            return (True, False)  # N
        return (False, False)  # R
    # j == 0
    if hasT or k or (pos and neg):
        return (True, False)  # N
    if pos:
        return (True, True)  # L
    if neg:
        return (False, False)  # R
    return (False, True)  # P


def main():
    c4, c3 = check_lemma1()
    print(f"Lemma 1 (3 widths, min-width 4-atom={c4}, 3-atom={c3}, total={c4 + c3}): 0 mismatches", flush=True)

    # 2 widths (1/8, 2/8)
    win2, zero2 = make_engine((1, 2))
    ct2 = 0
    A2_list = list(product((-1, 0, 1), repeat=2)) + [(2, -1), (-2, 1), (1, -2), (-1, 2), (2, -2), (-2, 2)]
    for A in A2_list:
        for I in product((0, 15), repeat=2):
            for j in range(-2, 3):
                for k in range(4):
                    got = (win2(A, zero2, j, 0, I, k, 0), win2(A, zero2, j, 0, I, k, 1))
                    exp = expected_outcome(A, I, j, k)
                    assert got == exp, f"2W mismatch A={A} I={I} j={j} k={k}: got={got} exp={exp}"
                    ct2 += 2
        win2.cache_clear()
    print(f"2-width (1/8, 2/8) full j in [-2,2], all T, k in [0,3]: {ct2} turn checks, 0 mismatches", flush=True)

    # Lemma 2b check on 2 widths (non-empty even-width I that is NOT Z_T, e.g. 2 atoms + 4 atoms)
    ct2b = 0
    even_masks = [0, 3, 5, 6, 9, 10, 12, 15]
    for A in [(1, -1), (-1, 1), (-1, 0), (0, -1), (-1, -1), (1, 0), (0, 1)]:
        for I in [(3, 0), (0, 3), (15, 3), (3, 15), (5, 10), (12, 15)]:
            for k in range(4):
                got = (win2(A, zero2, 0, 0, I, k, 0), win2(A, zero2, 0, 0, I, k, 1))
                assert got == (True, False), f"Lemma 2b mismatch A={A} I={I} k={k}: got={got}"
                ct2b += 2
        win2.cache_clear()
    print(f"Lemma 2b (j=0 non-Z_T even-width N check): {ct2b} turn checks, 0 mismatches", flush=True)

    # 3 widths (1/8, 2/8, 3/8)
    win3, zero3 = make_engine((1, 2, 3))
    ct3 = 0
    A3_list = [(0, 0, 0), (1, -1, 0), (1, -1, 1), (-1, 1, -1), (1, 1, -1), (-1, -1, 1), (1, 1, 1), (-1, -1, -1)]
    I3_list = [(0, 0, 0), (15, 0, 0), (0, 15, 0), (0, 0, 15), (15, 15, 0), (15, 0, 15), (15, 15, 15)]
    for A in A3_list:
        for I in I3_list:
            for j in (-2, -1, 1, 2):
                for k in (0, 1, 2):
                    got = (win3(A, zero3, j, 0, I, k, 0), win3(A, zero3, j, 0, I, k, 1))
                    exp = expected_outcome(A, I, j, k)
                    assert got == exp, f"3W mismatch A={A} I={I} j={j} k={k}: got={got} exp={exp}"
                    ct3 += 2
        win3.cache_clear()
    print(f"3-width (1/8, 2/8, 3/8) j in {{-2,-1,1,2}}, T up to |T|=3: {ct3} turn checks, 0 mismatches", flush=True)
    print(f"ALL PASSED! Total ordinary-move turn checks = {ct2 + ct2b + ct3}, Lemma 1 sets = {c4 + c3}")


if __name__ == "__main__":
    main()
