/**
 * Complete exact period-6 canonical recursion & birthday certificate for ALL 231 reachable 4x4 board species.
 *
 * Run: node verification/verify_four_all_boards_canonical.js
 *
 * Outputs:
 *   results/four-all-boards-canonical.txt
 *   results/four-all-boards-canonical-template.json
 */
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

function main() {
  const n = 4;
  const top = x => (x ? 32 - Math.clz32(x) : 0);
  const low = h => (1 << h) - 1;
  const pc = x => {
    let p = 0;
    while (x) {
      p++;
      x &= x - 1;
    }
    return p;
  };

  function clear(b) {
    const d = b.map(x => {
      const y = x & (x >> 1) & (x >> 2) & (x >> 3);
      return y | (y << 1) | (y << 2) | (y << 3);
    });
    for (let i = 0; i + 3 < n; i++) {
      const y = b[i] & b[i + 1] & b[i + 2] & b[i + 3];
      for (let j = i; j < i + 4; j++) d[j] |= y;
    }
    return d.some(Boolean) ? b.map((x, i) => low(pc(x & ~d[i]))) : null;
  }

  const canonB = b => (b.join() <= b.slice().reverse().join() ? b : b.slice().reverse());
  const movesMem = new Map();
  function moves(b) {
    const k = b.join();
    if (movesMem.has(k)) return movesMem.get(k);
    const out = [[], []];
    for (const [t, w, d] of [[0, 1, 3], [1, 3, 1], [2, 2, 2]]) {
      for (let i = 0; i + w <= n; i++) {
        const y = Math.max(...b.slice(i, i + w).map(top));
        if (y + d > n) continue;
        const c = b.slice();
        for (let j = i; j < i + w; j++) c[j] |= low(d) << y;
        const seq = [c];
        let cur = c, p;
        while ((p = clear(cur))) seq.push((cur = p));
        if (t !== 1) out[0].push(seq);
        if (t !== 0) out[1].push(seq);
      }
    }
    movesMem.set(k, out);
    return out;
  }

  // Build all 231 mirror-canonical reachable stable 4x4 board species D
  const C = [];
  for (let j = 0; j < 256; j++) {
    const b = Array.from({ length: 4 }, (_, i) => low((j >> (2 * i)) & 3));
    if (!clear(b) && b.join() === canonB(b).join()) C.push(b);
  }
  const D = new Map();
  function visit(b) {
    b = canonB(b);
    const k = b.join();
    if (D.has(k)) return;
    D.set(k, b);
    for (const seq of moves(b).flat()) if (seq.length === 1) visit(seq[0]);
  }
  C.forEach(visit);
  const boards = [...D.values()];
  const N = boards.length;
  if (N !== 231) throw Error(`Expected 231 species, got ${N}`);
  const idxMap = new Map(boards.map((b, i) => [b.join(), i]));
  const idOf = b => idxMap.get(canonB(b).join());
  const mass = b => b.reduce((s, x) => s + pc(x), 0);

  // =========================================================================
  // PART 1: Independent 231-species 2-layer period-6 comparison certificate
  // =========================================================================
  const inc = a => (a === -1 ? -1 : a + 1);
  function solve4(A0, A1, B0, B1) {
    const X =
      A0 === -1 || B1 === -1
        ? A0
        : B0 === -1
        ? Math.max(A0, Math.min(B1 + 1, A1 + 2))
        : Math.max(A0, Math.min(B1 + 1, Math.max(A1 + 2, B0 + 3)));
    const Z0 = Math.min(B0, X + 1);
    const Y = Math.max(A1, inc(Z0));
    const W = Math.min(B1, X, Y + 1);
    return [X, Y, Z0, W];
  }
  const profMem = new Map();
  function profile(b, r, rev = 1) {
    if (!r) b = b.map(x => low(top(x)));
    b = canonB(b);
    const k = b.join() + ":" + r + ":" + rev;
    if (profMem.has(k)) return profMem.get(k);
    const opts = moves(b);
    const L = opts[rev].map(seq => {
      const d = Math.min(r, seq.length - 1);
      return profile(seq[d], r - d, rev);
    });
    const R = opts[1 - rev].map(seq => {
      const d = Math.min(r, seq.length - 1);
      return profile(seq[d], r - d, rev);
    });
    let a = -1, c = Infinity;
    const ans = [];
    for (let j = 0; j < 3; j++) {
      let A0 = a, A1 = a, B0 = c, B1 = c;
      for (const t of L) {
        A0 = Math.max(A0, t[4 * j + 2]);
        A1 = Math.max(A1, t[4 * j + 3]);
      }
      for (const t of R) {
        B0 = Math.min(B0, t[4 * j]);
        B1 = Math.min(B1, t[4 * j + 1]);
      }
      const q = solve4(A0, A1, B0, B1);
      ans.push(...q);
      a = Math.max(a, q[2], q[3]);
      c = Math.min(c, q[0], q[1]);
    }
    profMem.set(k, ans);
    return ans;
  }

  const eq2 = (a, b) => a[0] === b[0] && a[1] === b[1];
  const constant2 = x => [x, 0];
  const add2 = (x, c) => [x[0] + c, x[1]];
  const same2 = (x, a) => eq2(x, constant2(a));
  function extremum(a, b, sgn) {
    if (eq2(a, b)) return a;
    if (a[0] === Infinity) return sgn === 1 ? a : b;
    if (b[0] === Infinity) return sgn === 1 ? b : a;
    const aa = sgn * (a[0] - b[0]), ss = sgn * (a[1] - b[1]);
    if (aa >= 0 && ss >= 0) return a;
    if (aa <= 0 && ss <= 0) return b;
    throw Error("crossing " + [a, b]);
  }
  const mx = (...v) => v.reduce((a, b) => extremum(a, b, 1));
  const mn = (...v) => v.reduce((a, b) => extremum(a, b, -1));
  function solA(A0, A1, B0, B1) {
    const X =
      same2(A0, -1) || same2(B1, -1)
        ? A0
        : same2(B0, -1)
        ? mx(A0, mn(add2(B1, 1), add2(A1, 2)))
        : mx(A0, mn(add2(B1, 1), mx(add2(A1, 2), add2(B0, 3))));
    const Z0 = mn(B0, add2(X, 1));
    const Y = mx(A1, same2(Z0, -1) ? Z0 : add2(Z0, 1));
    const W = mn(B1, X, add2(Y, 1));
    return [X, Y, Z0, W];
  }
  const tNeg = (b, r) => profile(b, r, 1).slice(0, 4);
  const tPos = (b, r) => profile(b, r, 0).slice(0, 4);
  const afNeg = (b, r) =>
    tNeg(b, r).map((x, i) => {
      const y = tNeg(b, r + 2)[i];
      if ((x === Infinity) !== (y === Infinity)) throw Error("infinity change");
      return x === Infinity ? [Infinity, 0] : [x, y - x];
    });
  const afPos = (b, r) =>
    tPos(b, r).map((v, i) => {
      if (v !== tPos(b, r + 2)[i]) throw Error("positive slope");
      return [v, 0];
    });

  let negAffineChecks = 0, posAffineChecks = 0;
  for (const b of boards) {
    for (const r of [21, 22, 23, 24]) {
      const a = afNeg(b, r);
      for (let i = 0; i < 4; i++) {
        if (![0, 2].includes(a[i][1]) || (a[i][0] === -1 && a[i][1] !== 0)) throw Error("slope");
      }
      if (r < 23) {
        const q = afNeg(b, r + 2);
        if (!a.every((x, i) => eq2(add2(x, x[1]), q[i]))) throw Error("neg wrap");
      } else {
        const opts = moves(b);
        const L = opts[1].map(seq => afNeg(seq.at(-1), r - seq.length + 1));
        const R = opts[0].map(seq => afNeg(seq.at(-1), r - seq.length + 1));
        const out = solA(
          mx(constant2(-1), ...L.map(x => x[2])),
          mx(constant2(-1), ...L.map(x => x[3])),
          mn(constant2(Infinity), ...R.map(x => x[0])),
          mn(constant2(Infinity), ...R.map(x => x[1]))
        );
        if (!a.every((x, i) => eq2(x, out[i]))) throw Error("neg affine " + b + ":" + r);
        negAffineChecks += 4;
      }

      const ap = afPos(b, r);
      if (r < 23) {
        if (!ap.every((v, i) => eq2(v, afPos(b, r + 2)[i]))) throw Error("pos base");
      } else {
        const opts = moves(b);
        const L = opts[0].map(seq => afPos(seq.at(-1), r - seq.length + 1));
        const R = opts[1].map(seq => afPos(seq.at(-1), r - seq.length + 1));
        const out = solA(
          mx(constant2(-1), ...L.map(x => x[2])),
          mx(constant2(-1), ...L.map(x => x[3])),
          mn(constant2(Infinity), ...R.map(x => x[0])),
          mn(constant2(Infinity), ...R.map(x => x[1]))
        );
        if (!ap.every((x, i) => eq2(x, out[i]))) throw Error("pos affine " + b + ":" + r);
        posAffineChecks += 4;
      }
    }
  }

  // Raw move edges on the 231 species
  const es = boards.map(b =>
    moves(b).map(side => side.map(seq => [idOf(seq.at(-1)), seq.length - 1]))
  );
  const pairs = [];
  for (let a = 0; a < N; a++) for (let b = 0; b < N; b++) pairs.push(a * N + b);
  pairs.sort((x, y) => mass(boards[Math.floor(y / N)]) + mass(boards[y % N]) - mass(boards[Math.floor(x / N)]) - mass(boards[x % N]));
  for (let i = 0; i < N; i++) {
    for (const [j, d] of es[i].flat()) {
      if (d === 0 && mass(boards[j]) <= mass(boards[i])) throw Error("mass order");
    }
  }

  const K = 10, B = 25, n2 = N * N;
  function sigBoard(i, r) {
    const p = tPos(boards[i], r), q = tNeg(boards[i], r);
    return p.map((v, j) => (v >= 0 ? -v : q[(j + 2) % 4] + 1));
  }
  function afsBoard(i, r) {
    const p = afPos(boards[i], r), q = afNeg(boards[i], r);
    const v = p.map((x, j) => {
      if (x[0] === -1) {
        if (x[1]) throw Error("cross -1");
        return add2(q[(j + 2) % 4], 1);
      }
      if (x[0] < 0 || x[1] < 0) throw Error("negative threshold");
      return [-x[0], -x[1]];
    });
    if (v.some((x, j) => x[0] !== sigBoard(i, r)[j] || x[0] + x[1] !== sigBoard(i, r + 2)[j])) {
      throw Error("symbolic board cut");
    }
    return v;
  }
  const Pcut = Array.from({ length: 2 }, (_, p) =>
    Array.from({ length: K + 3 }, (_, k) => Array.from({ length: N }, (_, i) => afsBoard(i, B + p + k)))
  );
  function strictCut(x, y) {
    if (x[0] === y[0] && !Number.isFinite(x[0])) return false;
    if (x[0] === Infinity || y[0] === -Infinity) return true;
    if (y[0] === Infinity || x[0] === -Infinity) return false;
    return x[0] > y[0] && x[1] >= y[1];
  }
  function baseCmp(a, b, delta, p) {
    const A = Pcut[p][Math.max(0, delta)][a];
    const Bb = Pcut[p][Math.max(0, -delta)][b];
    if (delta === 0 && a === b) return 1;
    if (Bb.some((x, i) => strictCut(x, A[i]))) return 2;
    if ([0, 1].some(i => strictCut(A[i], Bb[i + 2]))) return 1;
    return 0;
  }
  const seeds = Array.from({ length: 2 }, (_, p) =>
    Array.from({ length: 2 * K + 1 }, (_, d) => {
      const ar = new Uint8Array(n2);
      for (const x of pairs) ar[x] = baseCmp(Math.floor(x / N), x % N, d - K, p);
      return ar;
    })
  );

  // Raw game form engine for boundary layers r < B
  const F = [], fIds = new Map(), fm = new Map(), cuts = [];
  function form(L, R) {
    L = [...new Set(L)].sort((a, b) => a - b);
    R = [...new Set(R)].sort((a, b) => a - b);
    const k = L + "|" + R;
    if (!fIds.has(k)) {
      fIds.set(k, F.length);
      F.push([L, R]);
    }
    return fIds.get(k);
  }
  function rawGame(b, r) {
    if (!r) b = b.map(x => low(top(x)));
    b = canonB(b);
    const k = b.join() + ":" + r;
    if (fm.has(k)) return fm.get(k);
    const [L, R] = moves(b).map(side =>
      side.map(seq => {
        const d = Math.min(r, seq.length - 1);
        return rawGame(seq[d], r - d);
      })
    );
    const a = form(L, R);
    fm.set(k, a);
    const p = tPos(b, r), q = tNeg(b, r);
    const c = p.map((v, i) => (v >= 0 ? -v : q[(i + 2) % 4] + 1));
    if (!cuts[a]) cuts[a] = c;
    else if (cuts[a].some((v, i) => v !== c[i])) throw Error("form profile");
    return a;
  }
  const gr = Array.from({ length: B + K + 3 }, (_, r) => boards.map(b => rawGame(b, r)));
  const FN = F.length, cm = new Uint8Array(FN * FN);
  let boundaryCalls = 0;
  function rawLe(a, b) {
    if (a === b) return 1;
    const A = cuts[a], Bb = cuts[b];
    if (A.some((x, i) => x < Bb[i])) return 2;
    if ([0, 1].some(i => Bb[i + 2] < A[i])) return 1;
    const k = a * FN + b;
    if (cm[k]) return cm[k];
    return (cm[k] = F[a][0].some(x => rawLe(b, x) === 1) || F[b][1].some(x => rawLe(x, a) === 1) ? 2 : 1);
  }

  // Run 2-layer 3-valued comparison induction on the 231 species
  const layers = [];
  let repeat = null;
  for (let r = B; r < B + 35; r++) {
    const p = (r - B) % 2;
    const L = seeds[p].map(x => x.slice());
    layers.push(L);
    function lookup(a, ra, b, rb) {
      const m = Math.min(ra, rb), d = ra - rb;
      if (m < B) {
        boundaryCalls++;
        return rawLe(gr[ra][a], gr[rb][b]);
      }
      if (Math.abs(d) > K) return baseCmp(a, b, d, (m - B) % 2);
      return layers[m - B][d + K][a * N + b];
    }
    for (let k = 0; k <= K; k++) {
      for (const x of pairs) {
        for (const d of k === 0 ? [0] : [k, -k]) {
          const arr = L[d + K];
          if (arr[x]) continue;
          const a = Math.floor(x / N), b = x % N;
          const ra = r + Math.max(0, d), rb = r + Math.max(0, -d);
          let all = true, fail = false;
          for (const [c, cost] of es[a][0]) {
            const v = lookup(b, rb, c, ra - cost);
            if (v === 1) { fail = true; break; }
            if (v !== 2) all = false;
          }
          if (!fail) {
            for (const [c, cost] of es[b][1]) {
              const v = lookup(c, rb - cost, a, ra);
              if (v === 1) { fail = true; break; }
              if (v !== 2) all = false;
            }
          }
          arr[x] = fail ? 2 : all ? 1 : 0;
        }
      }
    }
    for (let per = 2; per <= 12; per += 2) {
      if (
        layers.length >= per + 4 &&
        [0, 1].every(j =>
          layers.at(-1 - j).every((a, i) => a.every((v, k) => v === layers.at(-1 - j - per)[i][k]))
        )
      ) {
        repeat = {
          closureEndR: r,
          period: per,
          startR: r - 1 - per,
          repeatR: r - 1,
          coordinates: 2 * (2 * K + 1) * n2,
        };
        break;
      }
    }
    if (repeat) break;
  }
  if (!repeat || repeat.period !== 6) throw Error("Expected period-6 closure, got " + JSON.stringify(repeat));
  const R_cmp = repeat.startR; // All layers r >= R_cmp repeat with exact period 6!

  // Proved period-6 comparison oracle for all r >= R_cmp + maxLag:
  // Given phase p = r % 6, compare species (u at r - du) <= (v at r - dv)
  // Note: once isConst is certified for all r >= R_cmp, any constant species has identical value at all lags >= 0,
  // so its lag can be normalized to 0!
  let maxLagUsed = 0;
  let provedLeCalls = 0;
  const isConst = new Array(N).fill(false);
  function provedLe(u, du, v, dv, p) {
    if (isConst[u]) du = 0;
    if (isConst[v]) dv = 0;
    const d = dv - du; // (r - du) - (r - dv)
    const lag = Math.max(du, dv);
    if (lag > maxLagUsed) maxLagUsed = lag;
    if (Math.abs(d) > K) throw Error(`Lag diff ${d} exceeds K=${K} (u=${u}, du=${du}, v=${v}, dv=${dv}, p=${p})`);
    const mPhase = ((p - lag) % 6 + 60) % 6;
    const offset = ((mPhase - (R_cmp % 6)) + 6) % 6;
    const layer = layers[R_cmp - B + offset];
    const val = layer[d + K][u * N + v];
    if (val !== 1 && val !== 2) throw Error(`Undetermined comparison in provedLe: u=${u} du=${du} v=${v} dv=${dv} p=${p}`);
    provedLeCalls++;
    return val === 1;
  }

  // Certify which species are identically constant for ALL r >= R_cmp
  let constCount = 0;
  for (let i = 0; i < N; i++) {
    let ok = true;
    for (let p = 0; p < 6; p++) {
      if (!provedLe(i, 0, i, 1, p) || !provedLe(i, 1, i, 0, p)) {
        ok = false;
        break;
      }
    }
    isConst[i] = ok;
    if (ok) constCount++;
  }

  // =========================================================================
  // PART 2: Build exact canonical forms r=0..45, extract period-6 template,
  //         and prove EVERY (phase, species) symbolically via provedLe!
  // =========================================================================
  const cNodes = [], cMap = new Map(), cBd = [];
  function mkCan(L, R) {
    const ls = [...new Set(L)].sort((a, b) => a - b);
    const rs = [...new Set(R)].sort((a, b) => a - b);
    const k = ls.join(",") + "|" + rs.join(",");
    if (cMap.has(k)) return cMap.get(k);
    const id = cNodes.length;
    cNodes.push([ls, rs]);
    let b = 0;
    for (const x of ls) if (cBd[x] + 1 > b) b = cBd[x] + 1;
    for (const y of rs) if (cBd[y] + 1 > b) b = cBd[y] + 1;
    cBd.push(b);
    cMap.set(k, id);
    return id;
  }
  const Z = mkCan([], []);
  const MONE = mkCan([], [Z]);
  const cCutMem = new Map();
  function cCutOf(id) {
    if (cCutMem.has(id)) return cCutMem.get(id);
    const [L, R] = cNodes[id];
    function run(rev) {
      const Ls = (rev ? R : L).map(x => cCutOf(x)[rev]);
      const Rs = (rev ? L : R).map(x => cCutOf(x)[rev]);
      let A0 = -1, A1 = -1, B0 = Infinity, B1 = Infinity;
      for (const t of Ls) { if (t[2] > A0) A0 = t[2]; if (t[3] > A1) A1 = t[3]; }
      for (const t of Rs) { if (t[0] < B0) B0 = t[0]; if (t[1] < B1) B1 = t[1]; }
      return solve4(A0, A1, B0, B1);
    }
    const p = run(0), q = run(1);
    const c = p.map((v, i) => (v >= 0 ? -v : q[(i + 2) % 4] + 1));
    const out = [p, q, c];
    cCutMem.set(id, out);
    return out;
  }
  const cLeMem = new Map();
  function cLe(a, b) {
    if (a === b) return true;
    const A = cCutOf(a)[2], Bb = cCutOf(b)[2];
    for (let i = 0; i < 4; i++) if (A[i] < Bb[i]) return false;
    if (Bb[2] < A[0] || Bb[3] < A[1]) return true;
    const k = a * 2000003 + b;
    if (cLeMem.has(k)) return cLeMem.get(k);
    let ok = true;
    for (const x of cNodes[a][0]) if (cLe(b, x)) { ok = false; break; }
    if (ok) for (const y of cNodes[b][1]) if (cLe(y, a)) { ok = false; break; }
    cLeMem.set(k, ok);
    return ok;
  }
  function canonGame(L, R) {
    function filt(arr, isL) {
      const u = [...new Set(arr)];
      return u.filter(x => !u.some(y => y !== x && (isL ? cLe(x, y) : cLe(y, x))));
    }
    let changed = true;
    while (changed) {
      changed = false;
      L = filt(L, true);
      R = filt(R, false);
      const cur = mkCan(L, R);
      const nL = [];
      for (const x of L) {
        let rev = -1;
        for (const xr of cNodes[x][1]) if (cLe(xr, cur)) { rev = xr; break; }
        if (rev !== -1) { nL.push(...cNodes[rev][0]); changed = true; }
        else nL.push(x);
      }
      if (changed) { L = nL; continue; }
      const nR = [];
      for (const y of R) {
        let rev = -1;
        for (const yl of cNodes[y][0]) if (cLe(cur, yl)) { rev = yl; break; }
        if (rev !== -1) { nR.push(...cNodes[rev][1]); changed = true; }
        else nR.push(y);
      }
      if (changed) { R = nR; continue; }
    }
    return mkCan(L, R);
  }

  const MAX_DIRECT_R = 45;
  const gCanMem = new Map();
  function Gcan(b, r) {
    if (!r) b = b.map(x => low(top(x)));
    b = canonB(b);
    const k = b.join() + ":" + r;
    if (gCanMem.has(k)) return gCanMem.get(k);
    const [mL, mR] = moves(b);
    const L = mL.map(seq => { const d = Math.min(r, seq.length - 1); return Gcan(seq[d], r - d); });
    const R = mR.map(seq => { const d = Math.min(r, seq.length - 1); return Gcan(seq[d], r - d); });
    const res = canonGame(L, R);
    gCanMem.set(k, res);
    return res;
  }
  const vals = Array.from({ length: MAX_DIRECT_R + 1 }, (_, r) => boards.map(b => Gcan(b, r)));

  const idxZero = vals[32].indexOf(Z);
  const idxMinusOne = vals[32].indexOf(MONE);
  if (idxZero < 0 || idxMinusOne < 0) throw Error("0 or -1 not in 231 species");

  // Extract canonical representative per phase p in 0..5 from r in 32..37:
  // For phase p, baseR(p) is the unique r in 32..37 with r % 6 === p
  const baseR = p => 32 + ((p - (32 % 6) + 6) % 6);
  const repByPhase = Array.from({ length: 6 }, () => new Array(N));
  const nodeToRep = Array.from({ length: MAX_DIRECT_R + 1 }, () => new Map());
  for (let r = 0; r <= MAX_DIRECT_R; r++) {
    for (let i = 0; i < N; i++) {
      if (!nodeToRep[r].has(vals[r][i])) nodeToRep[r].set(vals[r][i], i);
    }
  }
  for (let p = 0; p < 6; p++) {
    const r = baseR(p);
    for (let i = 0; i < N; i++) repByPhase[p][i] = nodeToRep[r].get(vals[r][i]);
  }

  // Extract zero-auxiliary period-6 template: tmpl[p][i] = { L: [[j, d], ...], R: [[j, d], ...] }
  // Always express options as [canonical_rep_j, delta] with delta in {0, 1, 2} (preferring smallest delta)
  const tmpl = Array.from({ length: 6 }, () => new Array(N));
  let maxTemplateDelta = 0, missingAux = 0;
  for (let p = 0; p < 6; p++) {
    const r = baseR(p);
    for (let i = 0; i < N; i++) {
      const u = vals[r][i];
      const mapSide = arr =>
        arr.map(ch => {
          if (ch === Z) return [idxZero, 0];
          if (ch === MONE) return [idxMinusOne, 0];
          for (let d = 0; d <= 6; d++) {
            if (nodeToRep[r - d].has(ch)) {
              if (d > maxTemplateDelta) maxTemplateDelta = d;
              const j = nodeToRep[r - d].get(ch);
              return [repByPhase[(p - d + 6) % 6][j], d];
            }
          }
          missingAux++;
          throw Error(`Auxiliary node found at r=${r}, species=${i}`);
        });
      tmpl[p][i] = { L: mapSide(cNodes[u][0]), R: mapSide(cNodes[u][1]) };
    }
  }
  if (missingAux !== 0 || maxTemplateDelta !== 2) {
    throw Error(`Expected missingAux=0, maxTemplateDelta=2, got ${missingAux}, ${maxTemplateDelta}`);
  }

  // Verify acyclicity of delta===0 edges at every phase p in 0..5 (Kahn's algorithm)
  const topoByPhase = [];
  for (let p = 0; p < 6; p++) {
    const indeg = new Array(N).fill(0);
    const revAdj = Array.from({ length: N }, () => []);
    for (let i = 0; i < N; i++) {
      const deps = new Set();
      for (const [j, d] of [...tmpl[p][i].L, ...tmpl[p][i].R]) {
        if (d === 0) deps.add(j);
      }
      indeg[i] = deps.size;
      for (const j of deps) revAdj[j].push(i);
    }
    const q = [];
    for (let i = 0; i < N; i++) if (indeg[i] === 0) q.push(i);
    const topo = [];
    while (q.length) {
      const u = q.shift();
      topo.push(u);
      for (const v of revAdj[u]) if (--indeg[v] === 0) q.push(v);
    }
    if (topo.length !== N) throw Error(`Cycle detected in delta=0 canonical template at phase ${p}`);
    topoByPhase.push(topo);
  }

  // =========================================================================
  // Non-circular strict-IH proof using ONLY provedLe + 4-threshold affine cut
  // =========================================================================
  // First verify that every constant species (isConst[i]) has only constant lag-0 options across all 6 phases
  // (so looking up tmpl[pw][w] for constant w equals its already-proved canonical form at r-1 < r).
  let constOptChecks = 0;
  for (let p = 0; p < 6; p++) {
    for (let i = 0; i < N; i++) {
      if (!isConst[i]) continue;
      for (const [j, d] of [...tmpl[p][i].L, ...tmpl[p][i].R]) {
        if (!isConst[j] || d !== 0) {
          throw Error(`Constant species ${i} at phase ${p} has non-constant/nonzero-lag option (${j}, ${d})`);
        }
        constOptChecks++;
      }
    }
  }

  // Exact symbolic 4-threshold affine cut of each species for all r >= 23
  function afNegAt(i, r) {
    const r0 = r % 2 === 1 ? 23 : 24;
    const base = afNeg(boards[i], r0);
    const steps = (r - r0) / 2;
    return base.map(([v, s]) => [v === Infinity ? Infinity : v + steps * s, s]);
  }
  function afPosAt(i, r) {
    const r0 = r % 2 === 1 ? 23 : 24;
    return afPos(boards[i], r0);
  }
  function afsAt(i, r) {
    const p = afPosAt(i, r), q = afNegAt(i, r);
    return p.map((x, j) => (x[0] === -1 ? add2(q[(j + 2) % 4], 1) : [-x[0], -x[1]]));
  }

  // Verify symbolic 4-threshold affine equality af(H) == af(G) for ALL 6 x 231 = 1,386 (p, i)
  let cutMatches = 0;
  for (let p = 0; p < 6; p++) {
    const r0 = baseR(p);
    for (let i = 0; i < N; i++) {
      const tL = tmpl[p][i].L, tR = tmpl[p][i].R;
      const Lp = tL.map(([j, d]) => afPosAt(j, r0 - d));
      const Rp = tR.map(([j, d]) => afPosAt(j, r0 - d));
      const hp = solA(
        mx(constant2(-1), ...Lp.map(x => x[2])),
        mx(constant2(-1), ...Lp.map(x => x[3])),
        mn(constant2(Infinity), ...Rp.map(x => x[0])),
        mn(constant2(Infinity), ...Rp.map(x => x[1]))
      );
      const gp = afPosAt(i, r0);
      if (!hp.every((x, k) => eq2(x, gp[k]))) throw Error(`H pos affine mismatch at p=${p}, i=${i}`);

      const Ln = tR.map(([j, d]) => afNegAt(j, r0 - d));
      const Rn = tL.map(([j, d]) => afNegAt(j, r0 - d));
      const hn = solA(
        mx(constant2(-1), ...Ln.map(x => x[2])),
        mx(constant2(-1), ...Ln.map(x => x[3])),
        mn(constant2(Infinity), ...Rn.map(x => x[0])),
        mn(constant2(Infinity), ...Rn.map(x => x[1]))
      );
      const gn = afNegAt(i, r0);
      if (!hn.every((x, k) => eq2(x, gn[k]))) throw Error(`H neg affine mismatch at p=${p}, i=${i}`);
      cutMatches++;
    }
  }

  function cutLeH(u, du, i, r0) {
    const A = afsAt(u, r0 - du), Bb = afsAt(i, r0);
    return [0, 1].some(k => strictCut(A[k], Bb[k + 2]));
  }
  function cutHLe(i, r0, v, dv) {
    const A = afsAt(i, r0), Bb = afsAt(v, r0 - dv);
    return [0, 1].some(k => strictCut(A[k], Bb[k + 2]));
  }

  let maxDepthUsed = 0;
  let cutShortcuts = 0;
  let tmplLookups = 0;
  let esFallbacks = 0;
  let canonicalityChecks = 0;

  for (let p = 0; p < 6; p++) {
    const r0 = baseR(p);
    const topo = topoByPhase[p];
    const rank = new Array(N);
    topo.forEach((u, k) => { rank[u] = k; });

    for (const i of topo) {
      // 1. Verify i == repByPhase[p][i] in provedLe
      const rep = repByPhase[p][i];
      if (!provedLe(i, 0, rep, 0, p) || !provedLe(rep, 0, i, 0, p)) {
        throw Error(`Rep equality failed at p=${p}, i=${i}`);
      }

      const tL = tmpl[p][i].L, tR = tmpl[p][i].R;
      const getOpts = (w, dw, side) => {
        if (isConst[w] || dw > 0 || rank[w] < rank[i]) {
          tmplLookups++;
          const baseD = isConst[w] ? 0 : dw;
          const pw = ((p - baseD) % 6 + 60) % 6;
          return (side === 0 ? tmpl[pw][w].L : tmpl[pw][w].R).map(([z, dz]) => [z, isConst[z] ? 0 : baseD + dz]);
        }
        esFallbacks++;
        return es[w][side].map(([z, dz]) => [z, isConst[z] ? 0 : dw + dz]);
      };

      function proveHLe(v, dv, depth) {
        if (isConst[v]) dv = 0;
        if (depth > maxDepthUsed) maxDepthUsed = depth;
        if (depth > 8) return false;
        if (cutHLe(i, r0, v, dv)) { cutShortcuts++; return true; }
        for (const [jx, dx] of tL) {
          if (provedLe(v, dv, jx, dx, p)) return false;
        }
        const Ropts = depth === 0 ? es[v][1].map(([w, c]) => [w, dv + c]) : getOpts(v, dv, 1);
        for (const [y, dy] of Ropts) {
          const dyN = isConst[y] ? 0 : dy;
          let blocked = false;
          for (const [jy, dhy] of tR) {
            if (provedLe(jy, dhy, y, dyN, p)) { blocked = true; break; }
          }
          if (!blocked) {
            for (const [yl, dyl] of getOpts(y, dyN, 0)) {
              if (proveHLe(yl, dyl, depth + 1)) { blocked = true; break; }
            }
          }
          if (!blocked) return false;
        }
        return true;
      }

      function proveLeH(u, du, depth) {
        if (isConst[u]) du = 0;
        if (depth > maxDepthUsed) maxDepthUsed = depth;
        if (depth > 8) return false;
        if (cutLeH(u, du, i, r0)) { cutShortcuts++; return true; }
        for (const [jy, dy] of tR) {
          if (provedLe(jy, dy, u, du, p)) return false;
        }
        const Lopts = depth === 0 ? es[u][0].map(([w, c]) => [w, du + c]) : getOpts(u, du, 0);
        for (const [x, dx] of Lopts) {
          const dxN = isConst[x] ? 0 : dx;
          let blocked = false;
          for (const [jx, dhx] of tL) {
            if (provedLe(x, dxN, jx, dhx, p)) { blocked = true; break; }
          }
          if (!blocked) {
            for (const [xr, dxr] of getOpts(x, dxN, 1)) {
              if (proveLeH(xr, dxr, depth + 1)) { blocked = true; break; }
            }
          }
          if (!blocked) return false;
        }
        return true;
      }

      // 2. Non-circular proof of H(i, r) <= G(i, r) AND G(i, r) <= H(i, r)
      if (!proveHLe(i, 0, 0)) throw Error(`proveHLe failed at p=${p}, i=${i}`);
      if (!proveLeH(i, 0, 0)) throw Error(`proveLeH failed at p=${p}, i=${i}`);

      // 3. Directly assert all 4 canonicality invariants on tmpl[p][i] via provedLe
      for (let a = 0; a < tL.length; a++) {
        for (let b = 0; b < tL.length; b++) {
          if (a !== b && provedLe(tL[a][0], tL[a][1], tL[b][0], tL[b][1], p)) {
            throw Error(`Left antichain violated at p=${p}, i=${i}`);
          }
        }
        const [u, du] = tL[a];
        const pu = ((p - du) % 6 + 60) % 6;
        for (const [ur, dur] of tmpl[pu][u].R) {
          if (provedLe(ur, du + dur, i, 0, p)) throw Error(`Left reversible option at p=${p}, i=${i}`);
        }
      }
      for (let a = 0; a < tR.length; a++) {
        for (let b = 0; b < tR.length; b++) {
          if (a !== b && provedLe(tR[a][0], tR[a][1], tR[b][0], tR[b][1], p)) {
            throw Error(`Right antichain violated at p=${p}, i=${i}`);
          }
        }
        const [v, dv] = tR[a];
        const pv = ((p - dv) % 6 + 60) % 6;
        for (const [vl, dvl] of tmpl[pv][v].L) {
          if (provedLe(i, 0, vl, dv + dvl, p)) throw Error(`Right reversible option at p=${p}, i=${i}`);
        }
      }
      canonicalityChecks++;
    }
  }
  if (maxLagUsed > K) throw Error(`maxLagUsed=${maxLagUsed} > K=${K}`);
  const R_symbolic_valid = R_cmp + maxLagUsed;

  // =========================================================================
  // PART 3: Rigorous All-r Canonical Birthday Proof (No-Overtaking Check!)
  // =========================================================================
  // Find earliest R_bd in [32..38] where for ALL p in 0..5 and ALL i in 0..230:
  //   b0[p][i] = cBd[vals[r][i]], Delta[p][i] = cBd[vals[r+6][i]] - b0[p][i]
  //   satisfies the exact no-overtaking inductive invariant!
  let R_bd = null;
  let bdBase = null, bdDelta = null;
  for (let cand = 32; cand <= 39; cand++) {
    const rFor = p => cand + ((p - (cand % 6) + 6) % 6);
    const b0 = Array.from({ length: 6 }, (_, p) => {
      const r = rFor(p);
      return Array.from({ length: N }, (_, i) => cBd[vals[r][i]]);
    });
    const del = Array.from({ length: 6 }, (_, p) => {
      const r = rFor(p);
      return Array.from({ length: N }, (_, i) => cBd[vals[r + 6][i]] - b0[p][i]);
    });
    let allOk = true;
    for (let p = 0; p < 6 && allOk; p++) {
      for (let i = 0; i < N; i++) {
        const opts = [...tmpl[p][i].L, ...tmpl[p][i].R];
        if (opts.length === 0) {
          if (b0[p][i] !== 0 || del[p][i] !== 0) { allOk = false; break; }
          continue;
        }
        let attainsBoth = false;
        for (const [j, d] of opts) {
          const pj = (p - d + 6) % 6;
          // Note: r - d might cross below cand if d > r - cand; adjust child base birthday by (r_child - rFor(pj))/6 * del[pj][j]!
          const rCur = rFor(p);
          const rChild = rCur - d;
          const rRef = rFor(pj);
          const qShift = (rChild - rRef) / 6; // integer 0 or -1!
          if (!Number.isInteger(qShift)) throw Error("Non-integer qShift");
          const bChild = b0[pj][j] + qShift * del[pj][j];
          const dChild = del[pj][j];
          if (bChild + 1 > b0[p][i] || dChild > del[p][i]) {
            allOk = false;
            break;
          }
          if (bChild + 1 === b0[p][i] && dChild === del[p][i]) {
            attainsBoth = true;
          }
        }
        if (!allOk || !attainsBoth) { allOk = false; break; }
      }
    }
    if (allOk) {
      R_bd = cand;
      bdBase = b0;
      bdDelta = del;
      break;
    }
  }
  if (R_bd === null) throw Error("No-overtaking birthday condition failed up to r=39!");

  // =========================================================================
  // PART 4: Exhaustive Direct Cross-Check (r=0..45, ALL 231 species = 10,626 pairs)
  //         Rebuild purely from r<=31 seed + period-6 template!
  // =========================================================================
  const SEED_MAX_R = 31;
  // Compact seed DAG containing all canonical nodes reachable from vals[0..31]
  const seedMap = new Map();
  const seedNodes = [];
  function exportSeed(u) {
    if (seedMap.has(u)) return seedMap.get(u);
    const L = cNodes[u][0].map(exportSeed);
    const R = cNodes[u][1].map(exportSeed);
    const id = seedNodes.length;
    seedNodes.push([L, R]);
    seedMap.set(u, id);
    return id;
  }
  const seedRoots = Array.from({ length: SEED_MAX_R + 1 }, (_, r) =>
    Array.from({ length: N }, (_, i) => exportSeed(vals[r][i]))
  );

  // Reconstruct from seed + template up to MAX_DIRECT_R and compare EVERY node against vals[r][i]!
  const reconNodes = seedNodes.map(([L, R]) => [L.slice(), R.slice()]);
  const reconKey = new Map(reconNodes.map(([L, R], i) => [L.join(",") + "|" + R.join(","), i]));
  const reconBd = [];
  for (let i = 0; i < reconNodes.length; i++) {
    let b = 0;
    for (const x of reconNodes[i][0]) if (reconBd[x] + 1 > b) b = reconBd[x] + 1;
    for (const y of reconNodes[i][1]) if (reconBd[y] + 1 > b) b = reconBd[y] + 1;
    reconBd.push(b);
  }
  function mkRecon(L, R) {
    const ls = [...new Set(L)].sort((a, b) => a - b);
    const rs = [...new Set(R)].sort((a, b) => a - b);
    const k = ls.join(",") + "|" + rs.join(",");
    if (reconKey.has(k)) return reconKey.get(k);
    const id = reconNodes.length;
    reconNodes.push([ls, rs]);
    let b = 0;
    for (const x of ls) if (reconBd[x] + 1 > b) b = reconBd[x] + 1;
    for (const y of rs) if (reconBd[y] + 1 > b) b = reconBd[y] + 1;
    reconBd.push(b);
    reconKey.set(k, id);
    return id;
  }
  const reconRoots = seedRoots.map(row => row.slice());
  for (let r = SEED_MAX_R + 1; r <= MAX_DIRECT_R; r++) {
    const p = r % 6;
    const row = new Array(N);
    for (const i of topoByPhase[p]) {
      const L = tmpl[p][i].L.map(([j, d]) => (d === 0 ? row[j] : reconRoots[r - d][j]));
      const R = tmpl[p][i].R.map(([j, d]) => (d === 0 ? row[j] : reconRoots[r - d][j]));
      row[i] = mkRecon(L, R);
    }
    reconRoots.push(row);
  }
  // Verify 100% isomorphism between reconRoots[r][i] and vals[r][i] for ALL r=0..45 and ALL 231 species!
  const iso = new Map();
  let crossChecks = 0;
  function checkIso(a, b) {
    if (iso.has(a)) return iso.get(a) === b;
    const [La, Ra] = reconNodes[a], [Lb, Rb] = cNodes[b];
    if (La.length !== Lb.length || Ra.length !== Rb.length) return false;
    // Match sorted by cNodes mapping? Note children are canonical sets; check structural bijection
    if (reconBd[a] !== cBd[b]) return false;
    // Since every child is visited in order, recursively match each element of La to unique element of Lb
    const matchSet = (A, B) => {
      const used = new Set();
      for (const x of A) {
        let hit = false;
        for (const y of B) {
          if (!used.has(y) && checkIso(x, y)) {
            used.add(y);
            hit = true;
            break;
          }
        }
        if (!hit) return false;
      }
      return true;
    };
    if (!matchSet(La, Lb) || !matchSet(Ra, Rb)) return false;
    iso.set(a, b);
    return true;
  }
  for (let r = 0; r <= MAX_DIRECT_R; r++) {
    for (let i = 0; i < N; i++) {
      if (!checkIso(reconRoots[r][i], vals[r][i])) {
        throw Error(`Reconstruction mismatch at r=${r}, species=${i}`);
      }
      if (r >= R_bd) {
        const p = r % 6;
        const rRef = R_bd + ((p - (R_bd % 6) + 6) % 6);
        const q = (r - rRef) / 6;
        const predBd = bdBase[p][i] + q * bdDelta[p][i];
        if (predBd !== cBd[vals[r][i]]) {
          throw Error(`Birthday formula mismatch at r=${r}, species=${i}: pred=${predBd} actual=${cBd[vals[r][i]]}`);
        }
      }
      crossChecks++;
    }
  }

  // Gather summary statistics on birthday slopes and per-phase distinct canonical classes
  const distinctPerPhase = Array.from({ length: 6 }, (_, p) => new Set(repByPhase[p]).size);
  const newNodesPerPhase = [];
  {
    const seen = new Set();
    for (let r = 0; r <= 37; r++) {
      let added = 0;
      function dfs(u) {
        if (seen.has(u)) return;
        seen.add(u);
        added++;
        for (const x of cNodes[u][0]) dfs(x);
        for (const y of cNodes[u][1]) dfs(y);
      }
      for (const u of vals[r]) dfs(u);
      if (r >= 32) newNodesPerPhase.push([r % 6, added]);
    }
  }
  let phaseIndepCount = 0;
  const indepSlopeHist = {};
  const phaseDepPatterns = {};
  for (let i = 0; i < N; i++) {
    const pat = [0, 1, 2, 3, 4, 5].map(p => bdDelta[p][i]);
    if (new Set(pat).size === 1) {
      phaseIndepCount++;
      indepSlopeHist[pat[0]] = (indepSlopeHist[pat[0]] || 0) + 1;
    } else {
      const k = pat.join(",");
      phaseDepPatterns[k] = (phaseDepPatterns[k] || 0) + 1;
    }
  }

  // Export compact JSON template for evaluation/four-all-boards.js
  // Include 4-threshold affine params for r>=23 (parity 0/1) and exact profiles for r=0..31!
  const profilesLow = Array.from({ length: SEED_MAX_R + 1 }, (_, r) =>
    boards.map(b => [tPos(b, r), tNeg(b, r)])
  );
  // Note: replace Infinity with null in JSON
  const serInf = arr => arr.map(v => (v === Infinity ? null : v));
  const affinePos = [23, 24].map(r => boards.map(b => afPos(b, r).map(([v, s]) => [v === Infinity ? null : v, s])));
  const affineNeg = [23, 24].map(r => boards.map(b => afNeg(b, r).map(([v, s]) => [v === Infinity ? null : v, s])));

  // Also store exact outcome class for r=0..31 and high-r (period 2 for r>=23, since 4-threshold determines sign!)
  // Outcome from canonical node: L if >0 (le(Z,u) && !le(u,Z)), R if <0, P if =0, N if ||0
  function outcomeOf(u) {
    const ge0 = cLe(Z, u), le0 = cLe(u, Z);
    return ge0 && le0 ? "P" : ge0 ? "L" : le0 ? "R" : "N";
  }
  const outcomesLow = Array.from({ length: SEED_MAX_R + 1 }, (_, r) =>
    Array.from({ length: N }, (_, i) => outcomeOf(vals[r][i]))
  );
  const outcomesHigh = Array.from({ length: 6 }, (_, p) => {
    const r = baseR(p);
    return Array.from({ length: N }, (_, i) => outcomeOf(vals[r][i]));
  });
  // Verify outcomesHigh matches provedLe against idxZero for ALL p in 0..5, ALL i in 0..230!
  for (let p = 0; p < 6; p++) {
    for (let i = 0; i < N; i++) {
      const ge0 = provedLe(idxZero, 0, i, 0, p);
      const le0 = provedLe(i, 0, idxZero, 0, p);
      const oc = ge0 && le0 ? "P" : ge0 ? "L" : le0 ? "R" : "N";
      if (oc !== outcomesHigh[p][i]) throw Error(`High outcome mismatch at p=${p}, i=${i}`);
    }
  }
  // Verify winning raw moves at high r (period 6!) for all 231 species directly via provedLe!
  const winMovesHigh = Array.from({ length: 6 }, (_, p) =>
    Array.from({ length: N }, (_, i) => {
      const mL = [], mR = [];
      es[i][0].forEach(([j, cost], mi) => {
        if (provedLe(idxZero, 0, j, cost, p)) mL.push(mi);
      });
      es[i][1].forEach(([j, cost], mi) => {
        if (provedLe(j, cost, idxZero, 0, p)) mR.push(mi);
      });
      return [mL, mR];
    })
  );

  const payload = {
    description: "Exact zero-auxiliary period-6 canonical recursion, birthday law, and 4-threshold affine evaluator for all 231 reachable 4x4 species.",
    speciesCount: N,
    zeroSpecies: idxZero,
    minusOneSpecies: idxMinusOne,
    seedMaxR: SEED_MAX_R,
    templateStartR: 32,
    birthdayFormulaStartR: R_bd,
    comparisonClosureStartR: R_cmp,
    symbolicProofValidFromR: R_symbolic_valid,
    boards,
    seedNodes,
    seedRoots,
    repByPhase,
    topoByPhase,
    template: tmpl,
    birthdayBase: bdBase,
    birthdayDelta: bdDelta,
    outcomesLow,
    outcomesHigh,
    winMovesHigh,
    profilesLow: profilesLow.map(row => row.map(([p, q]) => [serInf(p), serInf(q)])),
    affinePos,
    affineNeg,
  };
  const outJsonPath = path.join("results", "four-all-boards-canonical-template.json");
  const jsonStr = JSON.stringify(payload);
  fs.writeFileSync(outJsonPath, jsonStr, "utf8");
  const sha = crypto.createHash("sha256").update(jsonStr).digest("hex");

  const report = [
    "4x4 All-231-Species Exact Zero-Auxiliary Period-6 Canonical Recursion Certificate",
    "==================================================================================",
    `Reachable mirror-canonical stable 4x4 species: ${N} (compact C: ${C.length})`,
    `Constants inside D: 0 = species ${idxZero} (${boards[idxZero].join(",")}), -1 = species ${idxMinusOne} (${boards[idxMinusOne].join(",")})`,
    `Part 1 — 4-threshold affine checks: neg=${negAffineChecks}, pos=${posAffineChecks} (all slopes in {0, 2})`,
    `Part 1 — 231x231x${2 * K + 1} 2-layer comparison closure: period=${repeat.period}, startR=${R_cmp}, repeatR=${repeat.repeatR}, coords=${repeat.coordinates}, boundaryCalls=${boundaryCalls}`,
    `Part 1 — Constant species proved for all r>=${R_cmp}: ${constCount} / ${N}`,
    `Part 2 — Period-6 canonical template (r>=32): auxiliary nodes = ${missingAux}, max template lag = ${maxTemplateDelta}, lag-0 acyclic at all 6 phases`,
    `Part 2 — Non-circular strict-IH proof (4-threshold cut shortcut + Part 1 period-6 provedLe):`,
    `         constOptChecks=${constOptChecks}, cutMatches=${cutMatches}/1386, canonicalityChecks=${canonicalityChecks}/1386`,
    `         maxDepthUsed=${maxDepthUsed}, maxLagUsed=${maxLagUsed} <= K=${K}, tmplLookups=${tmplLookups}, esFallbacks=${esFallbacks}, cutShortcuts=${cutShortcuts}, provedLeCalls=${provedLeCalls}`,
    `         symbolic induction directly valid for ALL r >= ${R_symbolic_valid} (R_cmp=${R_cmp} + maxLagUsed=${maxLagUsed})`,
    `         new canonical nodes per phase (r mod 6): ${newNodesPerPhase.map(([p, c]) => `p${p}:${c}`).join(", ")} (total 6-cycle = ${newNodesPerPhase.reduce((s, x) => s + x[1], 0)})`,
    `         distinct canonical values per phase (r mod 6 = 0..5): ${distinctPerPhase.join(", ")}`,
    `Part 3 — Rigorous no-overtaking canonical birthday law valid for ALL r >= ${R_bd}:`,
    `         phase-independent 6-step slope species: ${phaseIndepCount} / ${N} -> ${JSON.stringify(indepSlopeHist)}`,
    `         phase-periodic 6-step slope species: ${N - phaseIndepCount} / ${N} -> ${Object.keys(phaseDepPatterns).length} distinct 6-phase patterns`,
    `Part 4 — Exhaustive direct cross-check (r=0..${MAX_DIRECT_R}, all ${N} species): ${crossChecks} (board, r) canonical forms & birthdays verified, 0 mismatches`,
    `Template JSON: ${outJsonPath} (${jsonStr.length} bytes, seedNodes=${seedNodes.length}, SHA-256=${sha})`,
  ];
  const outTxtPath = path.join("results", "four-all-boards-canonical.txt");
  fs.writeFileSync(outTxtPath, report.join("\n") + "\n", "utf8");
  console.log(report.join("\n"));
}

main();
