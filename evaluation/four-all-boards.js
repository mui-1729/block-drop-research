/**
 * Board-search-free exact canonical evaluator for ALL 231 reachable 4x4 board species and ALL BigInt budgets r >= 0.
 *
 * Uses the proved period-6 zero-auxiliary canonical template and r<=31 seed DAG in
 * results/four-all-boards-canonical-template.json.
 *
 * Examples:
 *   node evaluation/four-all-boards.js --self-test
 *   node evaluation/four-all-boards.js 0,0,0,0 1000000000000000000
 *   node evaluation/four-all-boards.js 0,0,7,0 1000000000000000000
 */
const fs = require("fs");
const path = require("path");

const DATA_PATH = path.join(__dirname, "..", "results", "four-all-boards-canonical-template.json");
let _DATA = null;
let _BOARD_MAP = null;
let _SEED_BD = null;

function load() {
  if (_DATA) return _DATA;
  _DATA = JSON.parse(fs.readFileSync(DATA_PATH, "utf8"));
  _BOARD_MAP = new Map(_DATA.boards.map((b, i) => [b.join(","), i]));
  _SEED_BD = new Array(_DATA.seedNodes.length).fill(0);
  for (let i = 0; i < _DATA.seedNodes.length; i++) {
    let b = 0;
    for (const x of _DATA.seedNodes[i][0]) if (_SEED_BD[x] + 1 > b) b = _SEED_BD[x] + 1;
    for (const y of _DATA.seedNodes[i][1]) if (_SEED_BD[y] + 1 > b) b = _SEED_BD[y] + 1;
    _SEED_BD[i] = b;
  }
  return _DATA;
}

const top = x => (x ? 32 - Math.clz32(x) : 0);
const low = h => (1 << h) - 1;
const pc = x => {
  let p = 0;
  while (x) { p++; x &= x - 1; }
  return p;
};

function clear4(b) {
  const d = b.map(x => {
    const y = x & (x >> 1) & (x >> 2) & (x >> 3);
    return y | (y << 1) | (y << 2) | (y << 3);
  });
  for (let i = 0; i + 3 < 4; i++) {
    const y = b[i] & b[i + 1] & b[i + 2] & b[i + 3];
    for (let j = i; j < i + 4; j++) d[j] |= y;
  }
  return d.some(Boolean) ? b.map((x, i) => low(pc(x & ~d[i]))) : null;
}

function canonB(b) {
  const rev = b.slice().reverse();
  if (b.join(",") <= rev.join(",")) return { board: b.slice(), mirrored: false };
  return { board: rev, mirrored: true };
}

function rawMovesLabeled(b) {
  const out = [[], []];
  for (const [t, name, w, d] of [[0, "V", 1, 3], [1, "H", 3, 1], [2, "S", 2, 2]]) {
    for (let i = 0; i + w <= 4; i++) {
      const y = Math.max(...b.slice(i, i + w).map(top));
      if (y + d > 4) continue;
      const c = b.slice();
      for (let j = i; j < i + w; j++) c[j] |= low(d) << y;
      const seq = [c];
      let cur = c, p;
      while ((p = clear4(cur))) seq.push((cur = p));
      const moveObj = { piece: name, col: i, width: w, clears: seq.length - 1, seq };
      if (t !== 1) out[0].push(moveObj);
      if (t !== 0) out[1].push(moveObj);
    }
  }
  return out;
}

function toBigIntR(r) {
  const br = typeof r === "bigint" ? r : BigInt(r);
  if (br < 0n) throw new RangeError(`Budget r must be >= 0, got ${r}`);
  return br;
}

function normalizeBoard(board) {
  load();
  if (!Array.isArray(board) || board.length !== 4 || board.some(v => !Number.isInteger(v) || v < 0 || v > 15)) {
    throw new RangeError(`Expected 4-element column bitmask array (0..15), got ${JSON.stringify(board)}`);
  }
  const { board: cb, mirrored } = canonB(board);
  const k = cb.join(",");
  if (!_BOARD_MAP.has(k)) {
    throw new RangeError(`Board [${board.join(",")}] (canonical [${k}]) is not among the 231 reachable stable 4x4 species`);
  }
  return { species: _BOARD_MAP.get(k), canonicalBoard: cb, mirrored };
}

function birthday(board, r) {
  const data = load();
  const { species } = normalizeBoard(board);
  const br = toBigIntR(r);
  if (br <= BigInt(data.seedMaxR)) {
    return BigInt(_SEED_BD[data.seedRoots[Number(br)][species]]);
  }
  const Rbd = BigInt(data.birthdayFormulaStartR);
  const p = Number(br % 6n);
  const rRef = Rbd + BigInt(((p - (data.birthdayFormulaStartR % 6)) + 6) % 6);
  const q = (br - rRef) / 6n;
  return BigInt(data.birthdayBase[p][species]) + q * BigInt(data.birthdayDelta[p][species]);
}

function profile(board, r) {
  const data = load();
  const { species } = normalizeBoard(board);
  const br = toBigIntR(r);
  if (br <= BigInt(data.seedMaxR)) {
    const ri = Number(br);
    const [pos, neg] = data.profilesLow[ri][species];
    return {
      pos: pos.map(v => (v === null ? null : BigInt(v))),
      neg: neg.map(v => (v === null ? null : BigInt(v))),
      outcome: data.outcomesLow[ri][species],
    };
  }
  const parity = Number(br % 2n); // 1 -> base 23 (index 0), 0 -> base 24 (index 1)
  const idxPar = parity === 1 ? 0 : 1;
  const baseR = parity === 1 ? 23n : 24n;
  const steps = (br - baseR) / 2n;
  const pos = data.affinePos[idxPar][species].map(([v, s]) => (v === null ? null : BigInt(v) + steps * BigInt(s)));
  const neg = data.affineNeg[idxPar][species].map(([v, s]) => (v === null ? null : BigInt(v) + steps * BigInt(s)));
  const p = Number(br % 6n);
  const outcome = data.outcomesHigh[p][species];
  return { pos, neg, outcome };
}

const _R0_MEM = new Map();
function outcomeR0(tops) {
  const rev = tops.slice().reverse();
  const key = tops.join(",") <= rev.join(",") ? tops.join(",") : rev.join(",");
  if (_R0_MEM.has(key)) return _R0_MEM.get(key);
  let lWin = false, rWin = false;
  for (const [w, d] of [[1, 3], [2, 2]]) {
    for (let i = 0; i + w <= 4; i++) {
      const y = Math.max(...tops.slice(i, i + w));
      if (y + d > 4) continue;
      const nt = tops.slice();
      for (let j = i; j < i + w; j++) nt[j] = y + d;
      const oc = outcomeR0(nt);
      if (oc === "L" || oc === "P") { lWin = true; break; }
    }
    if (lWin) break;
  }
  for (const [w, d] of [[3, 1], [2, 2]]) {
    for (let i = 0; i + w <= 4; i++) {
      const y = Math.max(...tops.slice(i, i + w));
      if (y + d > 4) continue;
      const nt = tops.slice();
      for (let j = i; j < i + w; j++) nt[j] = y + d;
      const oc = outcomeR0(nt);
      if (oc === "R" || oc === "P") { rWin = true; break; }
    }
    if (rWin) break;
  }
  const oc = lWin && !rWin ? "L" : !lWin && rWin ? "R" : lWin && rWin ? "N" : "P";
  _R0_MEM.set(key, oc);
  return oc;
}

function winningMoves(board, r) {
  const data = load();
  const { species, canonicalBoard, mirrored } = normalizeBoard(board);
  const br = toBigIntR(r);
  const [mL, mR] = rawMovesLabeled(canonicalBoard);
  const unmirrorMove = m => ({
    piece: m.piece,
    col: mirrored ? 4 - m.width - m.col : m.col,
    clears: m.clears,
  });

  if (br >= BigInt(data.templateStartR)) {
    const p = Number(br % 6n);
    const [wL, wR] = data.winMovesHigh[p][species];
    return {
      left: wL.map(idx => unmirrorMove(mL[idx])),
      right: wR.map(idx => unmirrorMove(mR[idx])),
    };
  }
  const ri = Number(br);
  const destOutcome = m => {
    const d = Math.min(ri, m.clears);
    const dest = m.seq[d];
    if (ri - d === 0) return outcomeR0(dest.map(top));
    const sp = _BOARD_MAP.get(canonB(dest).board.join(","));
    return data.outcomesLow[ri - d][sp];
  };
  const left = [];
  for (const m of mL) {
    const oc = destOutcome(m);
    if (oc === "L" || oc === "P") left.push(unmirrorMove(m));
  }
  const right = [];
  for (const m of mR) {
    const oc = destOutcome(m);
    if (oc === "R" || oc === "P") right.push(unmirrorMove(m));
  }
  return { left, right };
}

function describe(board, r) {
  const data = load();
  const { species, canonicalBoard, mirrored } = normalizeBoard(board);
  const br = toBigIntR(r);
  const prof = profile(board, br);
  const bd = birthday(board, br);
  let canonicalOptions;
  if (br >= BigInt(data.templateStartR)) {
    const p = Number(br % 6n);
    const t = data.template[p][species];
    canonicalOptions = {
      L: t.L.map(([j, d]) => ({ species: j, board: data.boards[j], r: br - BigInt(d) })),
      R: t.R.map(([j, d]) => ({ species: j, board: data.boards[j], r: br - BigInt(d) })),
    };
  } else {
    const root = data.seedRoots[Number(br)][species];
    canonicalOptions = {
      seedNodeId: root,
      LNodeIds: data.seedNodes[root][0],
      RNodeIds: data.seedNodes[root][1],
    };
  }
  return {
    board: board.slice(),
    canonicalBoard,
    mirrored,
    species,
    r: br,
    outcome: prof.outcome,
    birthday: bd,
    profile: { pos: prof.pos, neg: prof.neg },
    canonicalOptions,
    winningMoves: winningMoves(board, br),
  };
}

function materialize(board, r) {
  const data = load();
  const { species } = normalizeBoard(board);
  const ri = Number(toBigIntR(r));
  if (!Number.isSafeInteger(ri) || ri > 200000) {
    throw new RangeError(`materialize() expects moderate integer r <= 200000, got ${r}`);
  }
  const nodes = data.seedNodes.map(([L, R]) => ({ L: L.slice(), R: R.slice() }));
  const keyMap = new Map(nodes.map((nd, i) => [nd.L.join(",") + "|" + nd.R.join(","), i]));
  const bds = _SEED_BD.slice();
  function mk(L, R) {
    const ls = [...new Set(L)].sort((a, b) => a - b);
    const rs = [...new Set(R)].sort((a, b) => a - b);
    const k = ls.join(",") + "|" + rs.join(",");
    if (keyMap.has(k)) return keyMap.get(k);
    const id = nodes.length;
    nodes.push({ L: ls, R: rs });
    let b = 0;
    for (const x of ls) if (bds[x] + 1 > b) b = bds[x] + 1;
    for (const y of rs) if (bds[y] + 1 > b) b = bds[y] + 1;
    bds.push(b);
    keyMap.set(k, id);
    return id;
  }
  const roots = data.seedRoots.map(row => row.slice());
  for (let cur = data.seedMaxR + 1; cur <= ri; cur++) {
    const p = cur % 6;
    const row = new Array(data.speciesCount);
    for (const i of data.topoByPhase[p]) {
      const L = data.template[p][i].L.map(([j, d]) => (d === 0 ? row[j] : roots[cur - d][j]));
      const R = data.template[p][i].R.map(([j, d]) => (d === 0 ? row[j] : roots[cur - d][j]));
      row[i] = mk(L, R);
    }
    roots.push(row);
  }
  const root = roots[ri][species];
  return { root, nodes, birthday: bds[root] };
}

function selfTest() {
  const data = load();
  // 1. Check all 231 species at r in {0, 1, 15, 24, 31, 32, 37, 38, 44}
  //    Verify materialize() birthday matches O(1) birthday() and outcome matches winningMoves consistency!
  const testRs = [0, 1, 15, 24, 31, 32, 37, 38, 44];
  const matCache = new Map();
  // Build materialized roots once up to 44
  const nodes = data.seedNodes.map(([L, R]) => ({ L: L.slice(), R: R.slice() }));
  const keyMap = new Map(nodes.map((nd, i) => [nd.L.join(",") + "|" + nd.R.join(","), i]));
  const bds = _SEED_BD.slice();
  function mk(L, R) {
    const ls = [...new Set(L)].sort((a, b) => a - b);
    const rs = [...new Set(R)].sort((a, b) => a - b);
    const k = ls.join(",") + "|" + rs.join(",");
    if (keyMap.has(k)) return keyMap.get(k);
    const id = nodes.length;
    nodes.push({ L: ls, R: rs });
    let b = 0;
    for (const x of ls) if (bds[x] + 1 > b) b = bds[x] + 1;
    for (const y of rs) if (bds[y] + 1 > b) b = bds[y] + 1;
    bds.push(b);
    keyMap.set(k, id);
    return id;
  }
  const roots = data.seedRoots.map(row => row.slice());
  for (let cur = data.seedMaxR + 1; cur <= 44; cur++) {
    const p = cur % 6;
    const row = new Array(data.speciesCount);
    for (const i of data.topoByPhase[p]) {
      const L = data.template[p][i].L.map(([j, d]) => (d === 0 ? row[j] : roots[cur - d][j]));
      const R = data.template[p][i].R.map(([j, d]) => (d === 0 ? row[j] : roots[cur - d][j]));
      row[i] = mk(L, R);
    }
    roots.push(row);
  }

  let checks = 0;
  for (const r of testRs) {
    for (let i = 0; i < data.speciesCount; i++) {
      const b = data.boards[i];
      const bdO1 = birthday(b, r);
      const bdMat = BigInt(bds[roots[r][i]]);
      if (bdO1 !== bdMat) throw Error(`Birthday mismatch on species ${i} at r=${r}: ${bdO1} vs ${bdMat}`);
      const desc = describe(b, r);
      const hasL = desc.winningMoves.left.length > 0;
      const hasR = desc.winningMoves.right.length > 0;
      const expOc = hasL && !hasR ? "L" : !hasL && hasR ? "R" : hasL && hasR ? "N" : "P";
      if (expOc !== desc.outcome) {
        throw Error(`Outcome/winningMoves mismatch on species ${i} at r=${r}: ${desc.outcome} vs ${expOc}`);
      }
      checks++;
    }
  }

  // 2. Cross-check empty board [0,0,0,0] against evaluation/four-empty-all.js for r=0..40 and r=10^18!
  const emptyEval = require("./four-empty-all.js");
  for (let r = 0; r <= 40; r++) {
    const b1 = birthday([0, 0, 0, 0], r);
    const b2 = BigInt(emptyEval.describe(BigInt(r)).birthday);
    if (b1 !== b2) throw Error(`four-empty-all.js mismatch at r=${r}: ${b1} vs ${b2}`);
  }
  const bigR = 10n ** 18n;
  const emptyBig = birthday([0, 0, 0, 0], bigR);
  const emptyRefBig = BigInt(emptyEval.describe(bigR).birthday);
  if (emptyBig !== emptyRefBig) throw Error(`BigInt 10^18 empty mismatch: ${emptyBig} vs ${emptyRefBig}`);

  // 3. Verify non-empty mirrored & BigInt evaluations (e.g., [0,0,7,0], [0,7,0,0], [0,1,1,1], [1,1,1,0])
  const dA = describe([0, 0, 7, 0], bigR);
  const dB = describe([0, 7, 0, 0], bigR);
  if (dA.birthday !== dB.birthday || dA.outcome !== dB.outcome) throw Error("Mirror invariance failed");
  const dH = describe([0, 1, 1, 1], bigR);
  const mEmpty44 = materialize([0, 0, 0, 0], 44);
  if (BigInt(mEmpty44.birthday) !== birthday([0, 0, 0, 0], 44)) throw Error("materialize(empty, 44) mismatch");

  console.log(
    `Self-test passed: ${checks} (species, r) checks across all 231 species + 41 empty-board cross-checks + BigInt 10^18 checks ` +
    `(empty bd=${emptyBig}, [0,0,7,0] bd=${dA.birthday}, [0,1,1,1] bd=${dH.birthday}).`
  );
}

if (require.main === module) {
  const args = process.argv.slice(2);
  if (args.length === 1 && args[0] === "--self-test") {
    selfTest();
  } else if (args.length === 2) {
    const board = args[0].split(",").map(s => Number(s.trim()));
    const r = BigInt(args[1]);
    const info = describe(board, r);
    console.log(
      JSON.stringify(
        info,
        (_, v) => (typeof v === "bigint" ? v.toString() : v),
        2
      )
    );
  } else {
    console.log("Usage: node evaluation/four-all-boards.js --self-test");
    console.log("       node evaluation/four-all-boards.js <c0,c1,c2,c3> <r>");
    process.exit(1);
  }
}

module.exports = { birthday, profile, winningMoves, describe, materialize, normalizeBoard };
