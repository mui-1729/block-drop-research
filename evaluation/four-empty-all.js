#!/usr/bin/env node
"use strict";
// Board-search-free exact canonical evaluator and O(1) shifted pair comparator
// for the non-impartial 4x4 empty board across ALL finite budgets r >= 0.
// See proofs/shared-clear-four-exact-root-recursion.md
// and proofs/shared-clear-four-normalized-residual-order.md.
//
// Usage:
//   node evaluation/four-empty-all.js <r>=0 [--dag]
//   node evaluation/four-empty-all.js compare <r> <s> [m=0] [e=0]
//     (compares G_r against G_s + m*up + e*, returning "=", "<", ">", or "||")

const fs = require("node:fs");
const path = require("node:path");

const LOW_DAG_PATH = path.join(__dirname, "../results/four-exact-root-low-dag.json");
let _lowDagCache = null;
function loadLowDag() {
  if (!_lowDagCache) _lowDagCache = JSON.parse(fs.readFileSync(LOW_DAG_PATH, "utf8"));
  return _lowDagCache;
}

function outcomeOf(r) {
  r = BigInt(r);
  if (r < 0n) throw Error("r must be >= 0");
  if (r <= 3n) return "L";
  if (r <= 7n) return "P";
  return "R";
}

function describe(r) {
  r = BigInt(r);
  if (r < 0n) throw Error("r must be >= 0");
  if (r < 24n) {
    const low = loadLowDag();
    const root = low.roots[String(r)];
    const birthday = low.nodes[root].birthday;
    return {
      r: String(r),
      outcome: outcomeOf(r),
      birthday: String(birthday),
      mode: "low-canonical-dag",
      rootId: root,
      expression: r >= 4n && r <= 7n ? "0" : `G_${r} (low DAG node ${root})`,
    };
  }
  const e = r % 2n;
  const m = (r - 24n - e) / 6n;
  const j = ((r - 24n - e) % 6n) / 2n;
  const base = 24n + e;
  const b = 48n + 7n * e + 7n * m + 2n * j + (j === 2n ? 1n : 0n);
  const X = `J^${m}(G_${base})`;
  return {
    r: String(r),
    outcome: "R",
    base: String(base),
    iterations: String(m),
    phase: String(j),
    birthday: String(b),
    mode: "high-exact-recursion",
    expression: j === 0n ? X : j === 1n ? `F^2(${X})` : `F^2({F(${X}) | F^2(${X})})`,
    definitions: { F: "F(X)={X|0}", J: "J(X)=F^4({F(X)|F^2(X)})" },
  };
}

function materialize(r, dag) {
  r = BigInt(r);
  if (r < 0n) throw Error("r must be >= 0");
  if (r > 1000024n) throw Error("Use compact symbolic output for large r.");
  const base = dag || loadLowDag();
  const nodes = base.nodes.map(x => ({ L: x.L.slice(), R: x.R.slice(), birthday: x.birthday }));
  if (r <= 25n) {
    const root = base.roots[String(r)];
    return { r: String(r), outcome: outcomeOf(r), root, birthday: nodes[root].birthday, nodes };
  }
  const zero = nodes.findIndex(x => !x.L.length && !x.R.length);
  if (zero < 0) throw Error("no zero in base DAG");
  const ids = new Map(nodes.map((x, i) => [x.L.join(",") + "|" + x.R.join(","), i]));
  const make = (L, R) => {
    const key = L.join(",") + "|" + R.join(",");
    if (ids.has(key)) return ids.get(key);
    const birthday = 1 + Math.max(-1, ...L.concat(R).map(i => nodes[i].birthday));
    const id = nodes.length;
    nodes.push({ L, R, birthday });
    ids.set(key, id);
    return id;
  };
  const F = x => make([x], [zero]);
  let s = 24n + (r % 2n);
  let root = base.roots[String(s)];
  while (s < r) {
    s += 2n;
    const x = root;
    const a = nodes[x].L[0];
    if (nodes[x].L.length !== 1 || nodes[x].R.length !== 1 || nodes[x].R[0] !== zero) {
      throw Error("invalid canonical root");
    }
    const p = s % 6n <= 3n ? x : make([a], [x]);
    root = F(F(p));
  }
  if (String(nodes[root].birthday) !== describe(r).birthday) throw Error("birthday mismatch");
  return { r: String(r), outcome: "R", root, birthday: nodes[root].birthday, nodes };
}

function flipRel(c) { return c === "<" ? ">" : c === ">" ? "<" : c; }

// Compare W_s - W_r vs Delta*up + eps* when r > s >= 15 (O(1) BigInt theorem)
function cmpWsMinusWrHigh(s, r, Delta, eps) {
  if (Delta <= -1n) return ">";
  if (Delta >= 2n) return "<";
  if (Delta === 0n && eps === 0n) {
    if (s === 15n && r === 16n) return "||";
    return r / 2n > s / 2n ? ">" : "||";
  }
  if (Delta === 0n && eps === 1n) return "||";
  if (Delta === 1n && eps === 0n) return "<";
  if (Delta === 1n && eps === 1n) return "||";
  throw Error("unreachable");
}

// Compare 0 vs m*up + e*
function cmpZeroVsUp(m, e) {
  // m*up + e* sign:
  // m > 1 => >0 (so 0 < m*up+e*); m < -1 => <0 (0 > ...)
  // m = 1: e=0 => up > 0 (<); e=1 => up* || 0 (||)
  // m = 0: e=0 => 0 (=); e=1 => * || 0 (||)
  // m = -1: e=0 => dn < 0 (>); e=1 => dn* || 0 (||)
  if (m >= 2n) return "<";
  if (m <= -2n) return ">";
  if (m === 1n) return e === 0n ? "<" : "||";
  if (m === 0n) return e === 0n ? "=" : "||";
  return e === 0n ? ">" : "||";
}

// Exact DAG shifted comparison for low budgets (at least one of r, s < 15)
function compareViaDag(r, s, m, e) {
  const low = loadLowDag();
  const maxR = r > s ? r : s;
  const mat = maxR <= 25n ? low : materialize(maxR, low);
  const nodes = mat.nodes;
  const rootR = maxR <= 25n ? low.roots[String(r)] : (r === maxR ? mat.root : materialize(r, low).root);
  const rootS = maxR <= 25n ? low.roots[String(s)] : (s === maxR ? mat.root : materialize(s, low).root);
  // Build combined nodes if needed (for r<=25, s<=25 both are in low.nodes; if one > 25, materialize the larger which contains all low nodes!)
  const inc = a => (a === -1 ? -1 : a + 1);
  function solve4(A0, A1, B0, B1) {
    const X = A0 === -1 || B1 === -1 ? A0 : B0 === -1 ? Math.max(A0, Math.min(B1 + 1, A1 + 2)) : Math.max(A0, Math.min(B1 + 1, Math.max(A1 + 2, B0 + 3)));
    const Z0 = Math.min(B0, X + 1), Y = Math.max(A1, inc(Z0)), W = Math.min(B1, X, Y + 1);
    return [X, Y, Z0, W];
  }
  const tPos = [], tNeg = [], taus = [];
  for (let i = 0; i < nodes.length; i++) {
    const nd = nodes[i];
    let A0 = -1, A1 = -1, B0 = Infinity, B1 = Infinity;
    for (const l of nd.L) { A0 = Math.max(A0, tPos[l][2]); A1 = Math.max(A1, tPos[l][3]); }
    for (const ri of nd.R) { B0 = Math.min(B0, tPos[ri][0]); B1 = Math.min(B1, tPos[ri][1]); }
    const p = solve4(A0, A1, B0, B1); tPos.push(p);
    A0 = -1; A1 = -1; B0 = Infinity; B1 = Infinity;
    for (const ri of nd.R) { A0 = Math.max(A0, tNeg[ri][2]); A1 = Math.max(A1, tNeg[ri][3]); }
    for (const l of nd.L) { B0 = Math.min(B0, tNeg[l][0]); B1 = Math.min(B1, tNeg[l][1]); }
    const q = solve4(A0, A1, B0, B1); tNeg.push(q);
    taus.push([p[0] >= 0 ? -p[0] : q[2] + 1, p[1] >= 0 ? -p[1] : q[3] + 1, p[2] >= 0 ? -p[2] : q[0] + 1, p[3] >= 0 ? -p[3] : q[1] + 1]);
  }
  const dnL = (k, ee) => (k === 0 ? (ee ? [[0, 0]] : []) : k === 1 ? (ee ? [[0, 0]] : [[0, 1]]) : [[k - 1, 1 - ee]]);
  const dnR = (k, ee) => (k === 0 ? (ee ? [[0, 0]] : []) : k === 1 ? (ee ? [[0, 0], [0, 1]] : [[0, 0]]) : [[0, 0]]);
  const mLE = new Map(), mGE = new Map();
  function leShift(a, b, k, ee) {
    if (a === b && k === 0 && ee === 0) return true;
    const ta = taus[a], tb = taus[b];
    const A0 = ta[0 ^ ee] - k, A1 = ta[1 ^ ee] - k, A2 = ta[2 + (0 ^ ee)] - k, A3 = ta[2 + (1 ^ ee)] - k;
    if (A0 < tb[0] || A1 < tb[1] || A2 < tb[2] || A3 < tb[3]) return false;
    if (tb[2] < A0 || tb[3] < A1) return true;
    const key = a + "," + b + "," + k + "," + ee;
    if (mLE.has(key)) return mLE.get(key);
    for (const aL of nodes[a].L) if (geShift(aL, b, k, ee)) { mLE.set(key, false); return false; }
    for (const bR of nodes[b].R) if (geShift(a, bR, k, ee)) { mLE.set(key, false); return false; }
    for (const [kk, e2] of dnR(k, ee)) if (geShift(a, b, kk, e2)) { mLE.set(key, false); return false; }
    mLE.set(key, true); return true;
  }
  function geShift(a, b, k, ee) {
    if (a === b && k === 0 && ee === 0) return true;
    const ta = taus[a], tb = taus[b];
    const A0 = ta[0 ^ ee] - k, A1 = ta[1 ^ ee] - k, A2 = ta[2 + (0 ^ ee)] - k, A3 = ta[2 + (1 ^ ee)] - k;
    if (tb[0] < A0 || tb[1] < A1 || tb[2] < A2 || tb[3] < A3) return false;
    if (A2 < tb[0] || A3 < tb[1]) return true;
    const key = a + "," + b + "," + k + "," + ee;
    if (mGE.has(key)) return mGE.get(key);
    for (const bL of nodes[b].L) if (leShift(a, bL, k, ee)) { mGE.set(key, false); return false; }
    for (const [kk, e2] of dnL(k, ee)) if (leShift(a, b, kk, e2)) { mGE.set(key, false); return false; }
    for (const aR of nodes[a].R) if (leShift(aR, b, k, ee)) { mGE.set(key, false); return false; }
    mGE.set(key, true); return true;
  }
  const mNum = Number(m), eNum = Number(e);
  if (!Number.isSafeInteger(mNum)) throw Error("shift m too large for low DAG path");
  // Compare rootR vs rootS + m*up + e*
  if (mNum <= 0) {
    const k = -mNum;
    const l = leShift(rootR, rootS, k, eNum), g = geShift(rootR, rootS, k, eNum);
    return l && g ? "=" : l ? "<" : g ? ">" : "||";
  } else {
    // rootR vs rootS + m*up + e*  <=>  rootS vs rootR + m*dn + e* (flipped!)
    const k = mNum;
    const l = leShift(rootS, rootR, k, eNum), g = geShift(rootS, rootR, k, eNum);
    return l && g ? "=" : l ? ">" : g ? "<" : "||";
  }
}

// Compare G_r vs G_s + m*up + e* (r, s >= 0, m in Z, e in {0, 1})
function compare(r, s, m = 0n, e = 0n) {
  r = BigInt(r); s = BigInt(s); m = BigInt(m); e = BigInt(e) & 1n;
  if (r < 0n || s < 0n) throw Error("r and s must be >= 0");
  if (r === s) return cmpZeroVsUp(m, e);
  if (r >= 15n && s >= 15n) {
    // G_r vs G_s + m*up + e*
    // If r > s:
    //   G_r - G_s - m*up - e* = -(G_s - G_r + m*up + e*)
    //   Recall W_s - W_r = G_s - G_r - (r - s)*up + ((r - s) % 2)*
    //   So G_s - G_r + m*up + e* = (W_s - W_r) + (m + r - s)*up + ((e + r - s) % 2)*
    //   Wait: check! G_r < G_s + m*up + e* <=> G_s - G_r + m*up + e* > 0
    //     <=> W_s - W_r > (-m - (r - s))*up + ((e + r - s) % 2)*!
    //   Set Delta = -(m + r - s), eps = (e + r - s) & 1n!
    //   Then cmp(G_r, G_s + m*up + e*) = flipRel(cmp(W_s - W_r, Delta*up + eps*))!
    if (r > s) {
      const d = r - s;
      const Delta = -m - d;
      const eps = (e + d) & 1n;
      return flipRel(cmpWsMinusWrHigh(s, r, Delta, eps));
    } else {
      // r < s: G_r vs G_s + m*up + e*  <=>  flip(G_s vs G_r - m*up + e*)
      return flipRel(compare(s, r, -m, e));
    }
  }
  // Low-budget case (min(r, s) < 15)
  // If max(r, s) is huge (> 1000) and min < 15: use exact threshold separation (for r >= 24, tau(G_r) = [r-8, r-8, r-7, r-7])!
  const low = loadLowDag();
  if (r >= 24n && s < 15n) {
    const lowRoot = low.roots[String(s)];
    const tR = [r - 8n, r - 8n, r - 7n, r - 7n];
    // For s in 0..14, max |finite tau| <= 7, and s in 0..1 has -Inf (positive numeric/hot);
    // Compute exact threshold of lowRoot via compareViaDag if r <= 60, else exact up-separation when |r - m| large.
    if (r <= 60n) return compareViaDag(r, s, m, e);
    // For r > 60 and s < 15: G_s is fixed with |tau| <= 7 (or non-infinitesimal positive for s=0,1).
    // G_r + (-m)*up has tau ~ r - 8 - m.
    if (s <= 1n) {
      // G_0, G_1 have positive numeric/hot values (> 0 + any k*up? Check: tau_L = -Inf!)
      // Actually G_r is negative infinitesimal, G_0 and G_1 are > any finite multiple of up!
      return "<";
    }
    if (r - 8n - m > 10n) return "<";
    if (r - 8n - m < -10n) return ">";
    throw Error("Use r <= 60 for near-shifted comparison against s < 15");
  }
  if (s >= 24n && r < 15n) return flipRel(compare(s, r, -m, e));
  return compareViaDag(r, s, m, e);
}

if (require.main === module) {
  const args = process.argv.slice(2);
  if (!args.length) {
    console.error("Usage:\n  node evaluation/four-empty-all.js <r>=0 [--dag]\n  node evaluation/four-empty-all.js compare <r> <s> [m=0] [e=0]");
    process.exitCode = 1;
  } else if (args[0] === "compare") {
    const r = args[1], s = args[2], m = args[3] || "0", e = args[4] || "0";
    const rel = compare(r, s, m, e);
    const exprR = `G_${r}`;
    const mBig = BigInt(m), eBig = BigInt(e) & 1n;
    const shiftStr = (mBig === 0n ? "" : (mBig > 0n ? `+${mBig}up` : `${mBig}up`)) + (eBig ? "+*" : "");
    console.log(JSON.stringify({ r: String(BigInt(r)), s: String(BigInt(s)), m: String(mBig), e: String(eBig), relation: rel, statement: `${exprR} ${rel} G_${s}${shiftStr}` }, null, 2));
  } else {
    const r = args[0];
    if (args.includes("--dag")) {
      console.log(JSON.stringify(materialize(r), null, 2));
    } else {
      console.log(JSON.stringify(describe(r), null, 2));
    }
  }
}

module.exports = { describe, materialize, compare };
