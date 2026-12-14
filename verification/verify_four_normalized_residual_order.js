#!/usr/bin/env node
"use strict";
// Verification of:
// 1. Base inequalities on results/four-exact-root-base-dag.json for F/Q-shift induction.
// 2. Four non-circular finite induction certificates proving -up < W_s - W_r < up for all r, s >= 24
//    (and testing extension down to anchors s = 15..23).
// 3. Exhaustive independent cross-check of all 171 pairs 24 <= s < r <= 42 across Delta in [-2, 2], eps in {0, 1} (1,710 comparisons).
// 4. Exact canonicalization and audit of low budgets r = 0..25, saving results/four-exact-root-low-dag.json,
//    and checking W_r / Z_r matrices on 15 <= r, s <= 25.

const fs = require("node:fs");
const path = require("node:path");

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

function makeDagEngine() {
  const nodes = [];
  const ids = new Map();
  const tPos = [];
  const tNeg = [];
  const taus = [];

  function mk(L, R) {
    L = [...new Set(L)].sort((a, b) => a - b);
    R = [...new Set(R)].sort((a, b) => a - b);
    const k = L.join(",") + "|" + R.join(",");
    if (ids.has(k)) return ids.get(k);
    const id = nodes.length;
    nodes.push({ L, R });
    ids.set(k, id);
    let A0 = -1, A1 = -1, B0 = Infinity, B1 = Infinity;
    for (const l of L) { A0 = Math.max(A0, tPos[l][2]); A1 = Math.max(A1, tPos[l][3]); }
    for (const r of R) { B0 = Math.min(B0, tPos[r][0]); B1 = Math.min(B1, tPos[r][1]); }
    const p = solve4(A0, A1, B0, B1);
    tPos.push(p);
    A0 = -1; A1 = -1; B0 = Infinity; B1 = Infinity;
    for (const r of R) { A0 = Math.max(A0, tNeg[r][2]); A1 = Math.max(A1, tNeg[r][3]); }
    for (const l of L) { B0 = Math.min(B0, tNeg[l][0]); B1 = Math.min(B1, tNeg[l][1]); }
    const q = solve4(A0, A1, B0, B1);
    tNeg.push(q);
    taus.push([
      p[0] >= 0 ? -p[0] : q[2] + 1,
      p[1] >= 0 ? -p[1] : q[3] + 1,
      p[2] >= 0 ? -p[2] : q[0] + 1,
      p[3] >= 0 ? -p[3] : q[1] + 1,
    ]);
    return id;
  }

  // Canonical shifted down options: d(k, e) = k*dn + e* (k >= 0, e in {0,1})
  // d(0,0)=0, d(0,1)=*, d(1,0)={*|0}, d(1,1)={0|0,*}, d(k,e)={d(k-1,1-e)|0} for k>=2.
  const dnL = (k, e) => (k === 0 ? (e ? [[0, 0]] : []) : k === 1 ? (e ? [[0, 0]] : [[0, 1]]) : [[k - 1, 1 - e]]);
  const dnR = (k, e) => (k === 0 ? (e ? [[0, 0]] : []) : k === 1 ? (e ? [[0, 0], [0, 1]] : [[0, 0]]) : [[0, 0]]);

  const mLE = new Map();
  const mGE = new Map();

  // a <= b + d(k, e)  <=>  a + k*up + e* <= b
  function leShift(a, b, k, e) {
    if (a === b && k === 0 && e === 0) return true;
    const ta = taus[a], tb = taus[b];
    const A0 = ta[0 ^ e] - k, A1 = ta[1 ^ e] - k, A2 = ta[2 + (0 ^ e)] - k, A3 = ta[2 + (1 ^ e)] - k;
    if (A0 < tb[0] || A1 < tb[1] || A2 < tb[2] || A3 < tb[3]) return false;
    if (tb[2] < A0 || tb[3] < A1) return true;
    const key = a + "," + b + "," + k + "," + e;
    if (mLE.has(key)) return mLE.get(key);
    for (const aL of nodes[a].L) if (geShift(aL, b, k, e)) { mLE.set(key, false); return false; }
    for (const bR of nodes[b].R) if (geShift(a, bR, k, e)) { mLE.set(key, false); return false; }
    for (const [kk, ee] of dnR(k, e)) if (geShift(a, b, kk, ee)) { mLE.set(key, false); return false; }
    mLE.set(key, true);
    return true;
  }

  // b + d(k, e) <= a  <=>  b <= a + k*up + e*
  function geShift(a, b, k, e) {
    if (a === b && k === 0 && e === 0) return true;
    const ta = taus[a], tb = taus[b];
    const A0 = ta[0 ^ e] - k, A1 = ta[1 ^ e] - k, A2 = ta[2 + (0 ^ e)] - k, A3 = ta[2 + (1 ^ e)] - k;
    if (tb[0] < A0 || tb[1] < A1 || tb[2] < A2 || tb[3] < A3) return false;
    if (A2 < tb[0] || A3 < tb[1]) return true;
    const key = a + "," + b + "," + k + "," + e;
    if (mGE.has(key)) return mGE.get(key);
    for (const bL of nodes[b].L) if (leShift(a, bL, k, e)) { mGE.set(key, false); return false; }
    for (const [kk, ee] of dnL(k, e)) if (leShift(a, b, kk, ee)) { mGE.set(key, false); return false; }
    for (const aR of nodes[a].R) if (leShift(aR, b, k, e)) { mGE.set(key, false); return false; }
    mGE.set(key, true);
    return true;
  }

  function cmpShift(a, b, k, e) {
    const l = leShift(a, b, k, e), g = geShift(a, b, k, e);
    return l && g ? "=" : l ? "<" : g ? ">" : "||";
  }

  function le(a, b) { return leShift(a, b, 0, 0); }
  function rel(a, b) { return cmpShift(a, b, 0, 0); }

  return { nodes, tPos, tNeg, taus, mk, leShift, geShift, cmpShift, le, rel };
}

function predictWsMinusWr(s, r, Delta, eps) {
  // Exact theorem for cmp(W_s - W_r, Delta*up + eps*) when r > s >= 24
  if (Delta <= -1) return ">";
  if (Delta >= 2) return "<";
  if (Delta === 0 && eps === 0) return Math.floor(r / 2) > Math.floor(s / 2) ? ">" : "||";
  if (Delta === 0 && eps === 1) return "||";
  if (Delta === 1 && eps === 0) return "<";
  if (Delta === 1 && eps === 1) return "||";
  throw Error("unreachable");
}

function runCertificate(eng, label, rootA, anchorB, off, shiftBase) {
  const { nodes, taus, geShift } = eng;
  const memo = new Map();
  function ok(t, b) {
    if (t > 30) return false;
    const key = t + "," + b;
    if (memo.has(key)) return memo.get(key);
    const kBase = t + shiftBase + 1;
    const eBase = (t + shiftBase) % 2;
    // 1. Base case m = t + shiftBase: rootA >= b + D_{t + shiftBase}
    if (!geShift(rootA, b, kBase, eBase)) { memo.set(key, false); return false; }
    // 2. Right option 0 guard: 0 >= b + D_m for all m >= t + shiftBase
    const tb = taus[b];
    if (Math.min(tb[0], tb[1]) < -(t + shiftBase)) { memo.set(key, false); return false; }
    // 3. Non-circular Q -> F^2 guard: Left replies F^2(E_{6j}) -> E_{6j+1}
    if (Math.max(tb[0], tb[1]) < off - t) { memo.set(key, false); return false; }
    // 4. Threshold leaf: max(tau_L(b)) >= off - t + 1
    if (Math.max(tb[0], tb[1]) >= off - t + 1) { memo.set(key, true); return true; }
    // 5. Right move b -> bL
    for (const bL of nodes[b].L) {
      let win = ok(t + 1, bL);
      if (!win) {
        for (const bLR of nodes[bL].R) {
          if (ok(t, bLR)) { win = true; break; }
        }
      }
      if (!win) { memo.set(key, false); return false; }
    }
    memo.set(key, true);
    return true;
  }

  const passed = ok(0, anchorB);
  const states = [];
  const vis = new Set();
  let leaves = 0, maxT = 0;

  function trace(t, b) {
    const key = t + "," + b;
    if (vis.has(key)) return;
    vis.add(key);
    if (t > maxT) maxT = t;
    const tb = taus[b];
    if (Math.max(tb[0], tb[1]) >= off - t + 1) {
      leaves++;
      states.push({ t, b, kind: "leaf", tauL: [tb[0], tb[1]] });
      return;
    }
    const replies = [];
    for (const bL of nodes[b].L) {
      if (ok(t + 1, bL)) {
        replies.push({ bL, reply: "spine", nextT: t + 1, nextB: bL });
        trace(t + 1, bL);
      } else {
        const bLR = nodes[bL].R.find(x => ok(t, x));
        replies.push({ bL, reply: "reverse", nextT: t, nextB: bLR });
        trace(t, bLR);
      }
    }
    states.push({ t, b, kind: "internal", tauL: [tb[0], tb[1]], replies });
  }
  if (passed) trace(0, anchorB);
  return { label, passed, stateCount: vis.size, leaves, maxT, states };
}

function main() {
  const repoRoot = path.resolve(__dirname, "..");
  const basePath = path.join(repoRoot, "results", "four-exact-root-base-dag.json");
  const base = JSON.parse(fs.readFileSync(basePath, "utf8"));

  // ===== Part 1 & 2 & 3 on base DAG =====
  const eng = makeDagEngine();
  const baseMap = [];
  for (let i = 0; i < base.nodes.length; i++) {
    const n = base.nodes[i];
    const id = eng.mk(n.L.map(x => baseMap[x]), n.R.map(x => baseMap[x]));
    if (id !== i) throw Error("base DAG indexing mismatch at " + i);
    baseMap.push(id);
  }
  const Z = 0;
  if (eng.nodes[Z].L.length !== 0 || eng.nodes[Z].R.length !== 0) throw Error("node 0 is not zero");
  const F = x => eng.mk([x], [Z]);
  const Qop = x => eng.mk([F(x)], [F(F(x))]);

  const G = { 24: base.roots["24"], 25: base.roots["25"] };
  for (let r = 26; r <= 42; r++) {
    const s = r - 2, x = G[s], a = eng.nodes[x].L[0];
    G[r] = F(F(r % 6 <= 3 ? x : eng.mk([a], [x])));
  }
  const A24 = eng.nodes[G[24]].L[0];
  const A25 = eng.nodes[G[25]].L[0];
  const Q26 = Qop(G[24]);

  // Check 1: Base inequalities & thresholds
  const tNeg24 = eng.tNeg[G[24]], tNeg25 = eng.tNeg[G[25]];
  const tPos24 = eng.tPos[G[24]], tPos25 = eng.tPos[G[25]];
  if (tNeg24.join() !== "16,16,15,15") throw Error("tNeg24 mismatch: " + tNeg24);
  if (tNeg25.join() !== "17,17,16,16") throw Error("tNeg25 mismatch: " + tNeg25);
  if (tPos24.join() !== "-1,-1,-1,-1") throw Error("tPos24 mismatch: " + tPos24);
  if (tPos25.join() !== "-1,-1,-1,-1") throw Error("tPos25 mismatch: " + tPos25);

  const baseChecks = {
    "F(G24) vs G24+dn*": eng.cmpShift(F(G[24]), G[24], 1, 1),
    "F(G25) vs G25+dn*": eng.cmpShift(F(G[25]), G[25], 1, 1),
    "G26 vs G25+dn*": eng.cmpShift(G[26], G[25], 1, 1),
    "G27 vs G24+3dn*": eng.cmpShift(G[27], G[24], 3, 1),
    "A25 vs G24+dn*": eng.cmpShift(A25, G[24], 1, 1),
    "G25 vs A24+2dn": eng.cmpShift(G[25], A24, 2, 0),
    "G25 vs G24": eng.rel(G[25], G[24]),
    "A25 vs A24": eng.rel(A25, A24),
  };
  const expectedBase = {
    "F(G24) vs G24+dn*": "<",
    "F(G25) vs G25+dn*": "<",
    "G26 vs G25+dn*": "<",
    "G27 vs G24+3dn*": "<",
    "A25 vs G24+dn*": ">",
    "G25 vs A24+2dn": "<",
    "G25 vs G24": "<",
    "A25 vs A24": "<",
  };
  for (const [k, exp] of Object.entries(expectedBase)) {
    if (baseChecks[k] !== exp) throw Error(`Base check failed for ${k}: got ${baseChecks[k]}, expected ${exp}`);
  }

  // Check 2: Four non-circular finite induction certificates
  const certs = [
    runCertificate(eng, "E vs G24 (even r>=24)", G[24], G[24], 16, 0),
    runCertificate(eng, "O vs G24 (odd  r>=25)", G[25], G[24], 16, 1),
    runCertificate(eng, "O vs G25 (odd  r>=25)", G[25], G[25], 17, 0),
    runCertificate(eng, "E vs G25 (even r>=26)", Q26, G[25], 17, 1),
  ];
  for (const c of certs) {
    if (!c.passed) throw Error("Certificate failed: " + c.label);
  }

  // Check 3: Exhaustive independent cross-check on 24 <= s < r <= 42
  let pairCount = 0, shiftChecks = 0;
  for (let s = 24; s <= 42; s++) {
    for (let r = s + 1; r <= 42; r++) {
      pairCount++;
      const d = r - s;
      for (const Delta of [-2, -1, 0, 1, 2]) {
        for (const eps of [0, 1]) {
          const m = d + Delta;
          const e = (d + eps) % 2;
          let got;
          if (m >= 0) {
            // cmp(G_r, G_s + m*dn + e*): '<' means W_s - W_r > Delta*up + eps*
            const c = eng.cmpShift(G[r], G[s], m, e);
            got = c === "<" ? ">" : c === ">" ? "<" : c;
          } else {
            // m = -1 (only when d=1, Delta=-2):
            // W_s - W_r vs -2*up + eps*  <=>  G_s - G_r + (2 - d)up + e* vs 0  <=>  G_s vs G_r + (-m)*dn + e*
            const c = eng.cmpShift(G[s], G[r], -m, e);
            // G_s > G_r + (-m)*dn + e*  <=>  G_s - G_r + (-m)*up + e* > 0  <=>  W_s - W_r > Delta*up + eps*
            got = c;
          }
          const exp = predictWsMinusWr(s, r, Delta, eps);
          if (got !== exp) {
            throw Error(`Cross-check mismatch at s=${s}, r=${r}, Delta=${Delta}, eps=${eps}: got ${got}, exp ${exp}`);
          }
          shiftChecks++;
        }
      }
    }
  }

  // ===== Part 4: Exact canonicalization of r = 0..25 & low-budget extension =====
  const n = 4;
  const top = x => (x ? 32 - Math.clz32(x) : 0);
  const low = h => (1 << h) - 1;
  const pc = x => { let p = 0; while (x) { p++; x &= x - 1; } return p; };
  function clear4(b) {
    const d = b.map(x => { const y = x & (x >> 1) & (x >> 2) & (x >> 3); return y | (y << 1) | (y << 2) | (y << 3); });
    const y = b[0] & b[1] & b[2] & b[3];
    for (let j = 0; j < 4; j++) d[j] |= y;
    return d.some(Boolean) ? b.map((x, i) => low(pc(x & ~d[i]))) : null;
  }
  const canonBoard = b => (b.join() <= b.slice().reverse().join() ? b : b.slice().reverse());
  const movesMem = new Map();
  function moves4(b) {
    const key = b.join();
    if (movesMem.has(key)) return movesMem.get(key);
    const out = [[], []];
    for (const [t, w, h] of [[0, 1, 3], [2, 2, 2], [1, 3, 1]]) {
      for (let i = 0; i + w <= n; i++) {
        const y = Math.max(...b.slice(i, i + w).map(top));
        if (y + h > n) continue;
        const c = b.slice();
        for (let j = i; j < i + w; j++) c[j] |= low(h) << y;
        const seq = [c];
        let cur = c, nx;
        while ((nx = clear4(cur))) { seq.push(nx); cur = nx; }
        if (t !== 1) out[0].push(seq);
        if (t !== 0) out[1].push(seq);
      }
    }
    movesMem.set(key, out);
    return out;
  }

  const rawEng = makeDagEngine();
  const rawZero = rawEng.mk([], []);
  const rawGameMem = new Map();
  function rawGame(b, r) {
    if (!r) b = b.map(x => low(top(x)));
    b = canonBoard(b);
    const k = b.join() + ":" + r;
    if (rawGameMem.has(k)) return rawGameMem.get(k);
    const [L, R] = moves4(b).map(side => side.map(seq => {
      const d = Math.min(r, seq.length - 1);
      return rawGame(seq[d], r - d);
    }));
    const id = rawEng.mk(L, R);
    rawGameMem.set(k, id);
    return id;
  }

  const rankMemo = new Map();
  function rankRaw(a) {
    if (!rankMemo.has(a)) {
      const n0 = rawEng.nodes[a];
      rankMemo.set(a, 1 + Math.max(-1, ...n0.L.map(rankRaw), ...n0.R.map(rankRaw)));
    }
    return rankMemo.get(a);
  }
  const canMemo = new Map();
  function canonicalize(a) {
    if (canMemo.has(a)) return canMemo.get(a);
    let L = [...new Set(rawEng.nodes[a].L.map(canonicalize))];
    let R = [...new Set(rawEng.nodes[a].R.map(canonicalize))];
    const dom = (arr, isR) => arr.filter((x, i) =>
      !arr.some((y, j) => i !== j && (isR ? rawEng.le(y, x) : rawEng.le(x, y)) &&
        (!(isR ? rawEng.le(x, y) : rawEng.le(y, x)) || j < i))
    );
    while (true) {
      L = dom(L, false);
      R = dom(R, true);
      let changed = false;
      for (let i = 0; i < L.length; i++) {
        const t = rawEng.nodes[L[i]].R.find(y => rawEng.le(y, a));
        if (t !== undefined) {
          L = [...new Set([...L.slice(0, i), ...L.slice(i + 1), ...rawEng.nodes[t].L])];
          changed = true;
          break;
        }
      }
      if (changed) continue;
      for (let i = 0; i < R.length; i++) {
        const t = rawEng.nodes[R[i]].L.find(y => rawEng.le(a, y));
        if (t !== undefined) {
          R = [...new Set([...R.slice(0, i), ...R.slice(i + 1), ...rawEng.nodes[t].R])];
          changed = true;
          break;
        }
      }
      if (!changed) break;
    }
    const b = rawEng.mk(L, R);
    if (!rawEng.le(a, b) || !rawEng.le(b, a)) throw Error("canonicalization changed value");
    canMemo.set(a, b);
    canMemo.set(b, b);
    return b;
  }

  const rawRoots = [];
  const canRoots = [];
  for (let r = 0; r <= 25; r++) {
    rawRoots[r] = rawGame([0, 0, 0, 0], r);
    canRoots[r] = canonicalize(rawRoots[r]);
  }

  // Audit all reachable canonical nodes of G_0..G_25
  const canAll = new Set();
  function collect(a) {
    if (canAll.has(a)) return;
    canAll.add(a);
    for (const c of rawEng.nodes[a].L) collect(c);
    for (const c of rawEng.nodes[a].R) collect(c);
  }
  for (let r = 0; r <= 25; r++) collect(canRoots[r]);
  for (const a of canAll) {
    const { L, R } = rawEng.nodes[a];
    for (let i = 0; i < L.length; i++) {
      if (L.some((x, j) => j !== i && rawEng.le(L[i], x))) throw Error("canonical audit L dom");
      if (rawEng.nodes[L[i]].R.some(x => rawEng.le(x, a))) throw Error("canonical audit L rev");
    }
    for (let i = 0; i < R.length; i++) {
      if (R.some((x, j) => j !== i && rawEng.le(x, R[i]))) throw Error("canonical audit R dom");
      if (rawEng.nodes[R[i]].L.some(x => rawEng.le(a, x))) throw Error("canonical audit R rev");
    }
  }

  // Verify G_24 and G_25 match base DAG (same birthday & exact canonical subgraph size 781)
  const baseSub = new Set();
  function collectSub(a) {
    if (baseSub.has(a)) return;
    baseSub.add(a);
    for (const c of rawEng.nodes[a].L) collectSub(c);
    for (const c of rawEng.nodes[a].R) collectSub(c);
  }
  collectSub(canRoots[24]);
  collectSub(canRoots[25]);
  if (baseSub.size !== base.nodes.length) {
    throw Error(`G24/G25 canonical subgraph size mismatch: ${baseSub.size} vs ${base.nodes.length}`);
  }
  if (rankRaw(canRoots[24]) !== 48 || rankRaw(canRoots[25]) !== 55) {
    throw Error("G24/G25 birthday mismatch");
  }

  // Export shared bottom-up canonical DAG for r = 0..25
  const sortedCan = [...canAll].sort((a, b) => rankRaw(a) - rankRaw(b) || a - b);
  const idxMap = new Map(sortedCan.map((a, i) => [a, i]));
  const lowSummary = [];
  const lowRootsObj = {};
  for (let r = 0; r <= 25; r++) {
    const id = canRoots[r];
    lowRootsObj[String(r)] = idxMap.get(id);
    const l0 = rawEng.le(rawZero, id), g0 = rawEng.le(id, rawZero);
    const outcome = l0 && g0 ? "P" : l0 ? "L" : g0 ? "R" : "N";
    lowSummary.push({ r, root: idxMap.get(id), birthday: rankRaw(id), outcome, tau: rawEng.taus[id] });
  }
  const lowDag = {
    encoding: "bottom-up canonical Conway DAG for 4x4 empty board r=0..25; L and R are node indices; birthday is canonical",
    roots: lowRootsObj,
    nodes: sortedCan.map(a => ({
      L: rawEng.nodes[a].L.map(x => idxMap.get(x)),
      R: rawEng.nodes[a].R.map(x => idxMap.get(x)),
      birthday: rankRaw(a),
    })),
  };
  const lowDagPath = path.join(repoRoot, "results", "four-exact-root-low-dag.json");
  const lowDagStr = JSON.stringify(lowDag);
  fs.writeFileSync(lowDagPath, lowDagStr + "\n", "utf8");

  // Check W_r and Z_r order matrices on 15 <= r, s <= 25
  const lowWMatrix = {};
  const lowZMatrix = {};
  for (let r = 15; r <= 25; r++) {
    lowWMatrix[r] = [];
    lowZMatrix[r] = [];
    for (let s = 15; s <= 25; s++) {
      let cw, cz;
      if (r >= s) {
        cw = rawEng.cmpShift(canRoots[r], canRoots[s], r - s, (r - s) % 2);
        cz = rawEng.cmpShift(canRoots[r], canRoots[s], r - s, 0);
      } else {
        const tw = rawEng.cmpShift(canRoots[s], canRoots[r], s - r, (s - r) % 2);
        const tz = rawEng.cmpShift(canRoots[s], canRoots[r], s - r, 0);
        cw = tw === "<" ? ">" : tw === ">" ? "<" : tw;
        cz = tz === "<" ? ">" : tz === ">" ? "<" : tz;
      }
      lowWMatrix[r].push(cw);
      lowZMatrix[r].push(cz);
      // Verify Z_r exact law for all 15 <= r, s <= 25
      const expZ = r === s ? "=" : (r % 2 !== s % 2) ? "||" : (r > s ? "<" : ">");
      if (cz !== expZ) throw Error(`Low Z mismatch at (${r},${s}): got ${cz}, exp ${expZ}`);
      // Verify W_r exact law for all 15 <= r, s <= 25
      let expW;
      if (r === s) expW = "=";
      else if ((r === 15 && s === 16) || (r === 16 && s === 15)) expW = "||";
      else if (r === 15) expW = ">";
      else if (s === 15) expW = "<";
      else if (Math.floor(r / 2) === Math.floor(s / 2)) expW = "||";
      else expW = Math.floor(r / 2) > Math.floor(s / 2) ? "<" : ">";
      if (cw !== expW) throw Error(`Low W mismatch at (${r},${s}): got ${cw}, exp ${expW}`);
    }
  }

  // Test low-anchor gap certificates (s = 15..23) against E (even r>=24) and O (odd r>=25)
  // For anchor s in 15..23:
  //   E (even r = 24 + 2j, d = r - s = (24 - s) + 2j): E_{m - (24 - s) - t} >= b + D_m for m >= t + (24 - s)
  //   base m = t + (24 - s): G24 >= b + D_{t + (24 - s)}, off = s - 8!
  //   O (odd r = 25 + 2j, d = r - s = (25 - s) + 2j): O_{m - (25 - s) - t} >= b + D_m for m >= t + (25 - s)
  //   base m = t + (25 - s): G25 >= b + D_{t + (25 - s)}, off = s - 8!
  const lowAnchorCerts = [];
  for (let s = 15; s <= 23; s++) {
    const cE = runCertificate(rawEng, `E vs G${s}`, canRoots[24], canRoots[s], s - 8, 24 - s);
    const cO = runCertificate(rawEng, `O vs G${s}`, canRoots[25], canRoots[s], s - 8, 25 - s);
    // Also check finite range s < r < 24 directly: W_s - W_r < up <=> G_r > G_s + D_{r-s}
    let finGapAllPass = true;
    for (let r = s + 1; r <= 25; r++) {
      if (rawEng.cmpShift(canRoots[r], canRoots[s], r - s + 1, (r - s) % 2) !== ">") {
        finGapAllPass = false;
      }
    }
    // Check strictness A_r >= G_s + D_{r-s} for r>=24: tau_R(A_r) - (r-s+1) = s - 9 < s - 8 = tau_L(G_s)!
    const strictTau = rawEng.taus[canRoots[s]][0] === s - 8;
    lowAnchorCerts.push({
      s,
      E_pass: cE.passed, E_states: cE.stateCount, E_maxT: cE.maxT,
      O_pass: cO.passed, O_states: cO.stateCount, O_maxT: cO.maxT,
      finGapAllPass,
      strictTau,
    });
  }

  // Also cross-check ALL pairs 15 <= s < r <= 25 for ALL Delta in [-2, 2], eps in {0, 1}!
  const lowPairExceptions = [];
  let lowShiftChecks = 0;
  for (let s = 15; s <= 25; s++) {
    for (let r = s + 1; r <= 25; r++) {
      const d = r - s;
      for (const Delta of [-2, -1, 0, 1, 2]) {
        for (const eps of [0, 1]) {
          const m = d + Delta;
          const e = (d + eps) % 2;
          let got;
          if (m >= 0) {
            const c = rawEng.cmpShift(canRoots[r], canRoots[s], m, e);
            got = c === "<" ? ">" : c === ">" ? "<" : c;
          } else {
            got = rawEng.cmpShift(canRoots[s], canRoots[r], -m, e);
          }
          const exp = predictWsMinusWr(s, r, Delta, eps);
          if (got !== exp) lowPairExceptions.push({ s, r, Delta, eps, got, exp });
          lowShiftChecks++;
        }
      }
    }
  }

  const out = {
    baseNodes: base.nodes.length,
    baseChecks,
    certificates: certs.map(({ label, passed, stateCount, leaves, maxT, states }) => ({
      label, passed, stateCount, leaves, maxT, states,
    })),
    highCrossCheck: { range: "24 <= s < r <= 42", pairs: pairCount, shiftComparisons: shiftChecks, mismatches: 0 },
    lowDag: {
      file: "results/four-exact-root-low-dag.json",
      bytes: lowDagStr.length + 1,
      canonicalNodes: lowDag.nodes.length,
      auditedNodes: canAll.size,
      roots: lowSummary,
    },
    lowWAndZVerified15to25: true,
    lowAnchorCerts,
    lowShiftChecks,
    lowPairExceptions,
  };

  const logPath = path.join(repoRoot, "results", "four-normalized-residual-order.txt");
  const summaryLines = [
    "=== 4x4 Normalized Residual Order Verification ===",
    `Base DAG nodes: ${out.baseNodes}`,
    "Base checks: " + JSON.stringify(baseChecks),
    "",
    "=== Four Non-Circular Gap Certificates (r >= 24) ===",
    ...certs.map(c => `${c.label}: PASS=${c.passed}, states=${c.stateCount}, leaves=${c.leaves}, maxT=${c.maxT}`),
    "",
    `High cross-check (24 <= s < r <= 42): ${pairCount} pairs, ${shiftChecks} shift comparisons, 0 mismatches`,
    "",
    "=== Low-Budget Canonical DAG (r = 0..25) ===",
    `File: results/four-exact-root-low-dag.json (${out.lowDag.bytes} bytes, ${out.lowDag.canonicalNodes} canonical nodes, all audited)`,
    ...lowSummary.map(x => `  r=${String(x.r).padStart(2)}: outcome=${x.outcome}, birthday=${String(x.birthday).padStart(2)}, root=${x.root}, tau=${JSON.stringify(x.tau)}`),
    "",
    "=== Low-Anchor Gap Certificates (s = 15..23) ===",
    ...lowAnchorCerts.map(x => `  s=${x.s}: E_pass=${x.E_pass}(${x.E_states},t<=${x.E_maxT}) O_pass=${x.O_pass}(${x.O_states},t<=${x.O_maxT}) finGap=${x.finGapAllPass} strictTau=${x.strictTau}`),
    "",
    `Low shift cross-check (15 <= s < r <= 25): ${lowShiftChecks} comparisons, exceptions vs r>=24 law: ${lowPairExceptions.length}`,
    ...lowPairExceptions.map(x => "  EXC: " + JSON.stringify(x)),
    "",
    "=== Full Certificate State Tables (r >= 24) ===",
    ...certs.flatMap(c => [
      `--- ${c.label} ---`,
      ...c.states.map(st =>
        st.kind === "leaf"
          ? `  (t=${st.t}, b=${st.b}) LEAF tauL=${JSON.stringify(st.tauL)}`
          : `  (t=${st.t}, b=${st.b}) tauL=${JSON.stringify(st.tauL)} -> ` +
            st.replies.map(rp => `bL=${rp.bL}:${rp.reply}(${rp.nextT},${rp.nextB})`).join(", ")
      ),
    ]),
  ];
  fs.writeFileSync(logPath, summaryLines.join("\n") + "\n", "utf8");
  console.log(summaryLines.slice(0, 65).join("\n"));
}

main();
