#!/usr/bin/env node
/*
 * ゲームロジックのテスト。実行: node game/test.js
 *  - 落下・消去・連鎖・合法手・勝敗の単体テスト
 *  - CPU の完全読みと、リポジトリの既知の結果（README.md / results/）との照合
 */
"use strict";
const assert = require("assert");
const fs = require("fs");
const path = require("path");
const G = require("./logic.js");

let passed = 0, failed = 0;
function test(name, fn) {
  const t0 = Date.now();
  try {
    fn();
    passed++;
    console.log(`ok   ${name} (${Date.now() - t0} ms)`);
  } catch (e) {
    failed++;
    console.log(`FAIL ${name}\n     ${e.stack.split("\n").slice(0, 3).join("\n     ")}`);
  }
}

// 列マスクを文字列で作る補助：rows[0] が最上段、'#' = 占有
function colsFrom(rows) {
  const h = rows.length, w = rows[0].length, cols = new Array(w).fill(0);
  for (let j = 0; j < h; j++) for (let x = 0; x < w; x++) if (rows[j][x] === "#") cols[x] |= 1 << (h - 1 - j);
  return cols;
}

// ---------------------------------------------------------------------------
test("重力：縦は列の一番上に積まれ、はみ出す位置には置けない", () => {
  let cols = [0, 0, 0];
  assert.strictEqual(G.landingRow(cols, 5, "V", 0), 0);
  cols = G.placeCols(cols, 5, "V", 0);
  assert.deepStrictEqual(cols, [0b111, 0, 0]);
  assert.strictEqual(G.landingRow(cols, 5, "V", 0), -1); // 3+3 > 5
  assert.strictEqual(G.landingRow(cols, 6, "V", 0), 3);
  assert.strictEqual(G.landingRow(cols, 5, "V", 3), -1); // 盤外
  assert.strictEqual(G.landingRow(cols, 5, "S", 2), -1); // 盤外
});

test("重力：横ブロックは一番高い列で止まり、下に穴ができる", () => {
  const cols = G.placeCols([0b11, 0, 0b1], 4, "H", 0);
  assert.deepStrictEqual(cols, [0b111, 0b100, 0b101]);
  assert.strictEqual(G.colHeight(cols[1]), 3);
});

test("消去：横4連を消して詰め、r を1減らす", () => {
  // 下段に ### . を置き、右端に縦を落として横4連を作る
  const h = 4;
  const cols = colsFrom(["....", "....", "....", "###."]);
  const res = G.applyCols(cols, h, 1, "V", 3);
  assert.deepStrictEqual(res.cols, [0, 0, 0, 0b11]); // 縦の残り2マスが下に詰まる
  assert.strictEqual(res.r, 0);
});

test("消去：r=0 なら消さない", () => {
  const cols = colsFrom(["....", "....", "....", "###."]);
  const res = G.applyCols(cols, 4, 0, "V", 3);
  assert.deepStrictEqual(res.cols, [1, 1, 1, 0b111]);
  assert.strictEqual(res.r, 0);
});

test("消去：縦4連", () => {
  const res = G.applyCols([0b1, 0], 5, 2, "V", 0);
  assert.deepStrictEqual(res.cols, [0, 0]);
  assert.strictEqual(res.r, 1);
});

test("消去：縦と横の同時消去は1回と数え、交差は一度だけ消す", () => {
  // 幅4・高さ5。列2 に縦を落とすと、行1 の横4連と列2 の縦4連が同時にできる
  const h = 5;
  const cols = colsFrom([
    "....",
    "....",
    "....",
    "##.#",
    ".###",
  ]);
  const placed = G.placeCols(cols, h, "V", 2);
  const clear = G.findClearMask(placed, h);
  const n = clear.reduce((s, c) => s + (c.toString(2).match(/1/g) || []).length, 0);
  assert.strictEqual(n, 7); // 横4 + 縦4 − 交差1
  const res = G.applyCols(cols, h, 5, "V", 2);
  assert.deepStrictEqual(res.cols, [0, 1, 0, 1]);
  assert.strictEqual(res.r, 4); // 何本消えても1回
});

test("連鎖：横消去で詰めた結果できた縦4連も消す（r=5 → 3）", () => {
  // 幅4・高さ6。列0 は穴あり（下から 1,1,0,1,1,1）。列3 に縦を落とすと行0 が横4連。
  // 消して詰めると列0 が4マス連続になり、2段目の消去が起こる。
  const h = 6;
  const cols = colsFrom([
    "#...",
    "#...",
    "#...",
    "....",
    "#...",
    "###.",
  ]);
  const res = G.applyCols(cols, h, 5, "V", 3);
  assert.deepStrictEqual(res.cols, [0, 0, 0, 0b11]);
  assert.strictEqual(res.r, 3);
  // r=1 なら1段目だけで止まる
  const res1 = G.applyCols(cols, h, 1, "V", 3);
  assert.deepStrictEqual(res1.cols, [0b1111, 0, 0, 0b11]);
  assert.strictEqual(res1.r, 0);
  // applyMove はアニメーション用に連鎖の各段を返す
  const st = { ...G.createGame({ width: 4, height: h, r: 5, mode: "impartial" }), cols };
  st.owner = st.owner.map((col, x) => col.map((_, y) => ((cols[x] >>> y) & 1 ? "R" : 0)));
  const out = G.applyMove(st, { piece: "V", x: 3 });
  assert.strictEqual(out.clears.length, 2);
  assert.strictEqual(out.clears[0].cells.length, 4);
  assert.strictEqual(out.clears[1].cells.length, 4);
  assert.deepStrictEqual(out.state.owner[3], ["L", "L", 0, 0, 0, 0]);
});

test("連鎖：探索で見つけた2段以上の連鎖例でも applyMove と applyCols が一致", () => {
  // 小さい盤面で2段連鎖が起きる着手を探し、applyMove の clears が2段になることを確かめる
  const w = 4, h = 5;
  let found = null;
  const seen = new Set();
  const stack = [new Array(w).fill(0)];
  while (stack.length && !found) {
    const cols = stack.pop();
    const k = cols.join(",");
    if (seen.has(k)) continue;
    seen.add(k);
    for (const id of ["V", "H", "S"]) {
      for (let x = 0; x + G.PIECES[id].w <= w; x++) {
        const p = G.placeCols(cols, h, id, x);
        if (!p) continue;
        const res = G.applyCols(cols, h, 9, id, x);
        if (res.r <= 7) { found = { cols, id, x, res }; break; }
        if (!G.findClearMask(p, h)) stack.push(p);
      }
      if (found) break;
    }
  }
  assert.ok(found, "2段連鎖の例が見つからない");
  const st = { ...G.createGame({ width: w, height: h, r: 9, mode: "impartial" }), cols: found.cols };
  st.owner = st.owner.map((col, x) => col.map((_, y) => ((found.cols[x] >>> y) & 1 ? "L" : 0)));
  const out = G.applyMove(st, { piece: found.id, x: found.x });
  assert.strictEqual(out.clears.length, 9 - found.res.r);
  assert.ok(out.clears.length >= 2);
  assert.deepStrictEqual(out.state.cols, found.res.cols);
  // 同じ例を r=1 で打つと1段だけ消える
  const out1 = G.applyMove({ ...st, r: 1 }, { piece: found.id, x: found.x });
  assert.strictEqual(out1.clears.length, 1);
  assert.strictEqual(out1.state.r, 0);
});

test("合法手：非不偏では左は縦と正方形、右は横と正方形のみ", () => {
  const s = G.createGame({ width: 5, height: 5, r: 0, mode: "partizan", first: "L" });
  const lm = G.legalMoves(s);
  assert.deepStrictEqual([...new Set(lm.map((m) => m.piece))].sort(), ["S", "V"]);
  assert.strictEqual(lm.length, 5 + 4);
  const rs = { ...s, turn: "R" };
  assert.deepStrictEqual([...new Set(G.legalMoves(rs).map((m) => m.piece))].sort(), ["H", "S"]);
  assert.strictEqual(G.legalMoves(rs).length, 3 + 4);
  assert.throws(() => G.applyMove(s, { piece: "H", x: 0 }));
  const imp = G.createGame({ width: 5, height: 5, mode: "impartial" });
  assert.strictEqual(G.legalMoves(imp).length, 5 + 3 + 4);
});

test("勝敗：置ける手がない手番の人が負け", () => {
  // 3×3 非不偏：左が V を3本置くと盤が埋まり…手番の右に手がなければ左の勝ち
  let s = G.createGame({ width: 3, height: 3, r: 0, mode: "partizan", first: "L" });
  assert.strictEqual(G.winner(s), null);
  s = G.applyMove(s, { piece: "V", x: 1 }).state; // 中央に縦 → 右は横も正方形も置けない
  assert.strictEqual(s.turn, "R");
  assert.strictEqual(G.legalMoves(s).length, 0);
  assert.strictEqual(G.winner(s), "L");
});

test("applyMove と applyCols の一致・持ち主の追跡（ランダム対局 2000 局）", () => {
  let seed = 12345;
  const rand = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
  for (let g = 0; g < 2000; g++) {
    const w = 3 + Math.floor(rand() * 5), h = 3 + Math.floor(rand() * 5);
    const mode = rand() < 0.5 ? "impartial" : "partizan";
    let s = G.createGame({ width: w, height: h, r: Math.floor(rand() * 6), mode, first: rand() < 0.5 ? "L" : "R" });
    for (;;) {
      const moves = G.legalMoves(s);
      if (!moves.length) break;
      const mv = moves[Math.floor(rand() * moves.length)];
      const fast = G.applyCols(s.cols, h, s.r, mv.piece, mv.x);
      s = G.applyMove(s, mv).state;
      assert.deepStrictEqual(s.cols, fast.cols);
      assert.strictEqual(s.r, fast.r);
      for (let x = 0; x < w; x++)
        for (let y = 0; y < h; y++) assert.strictEqual(!!s.owner[x][y], !!((s.cols[x] >>> y) & 1));
      if (s.r === 0) assert.ok(true);
    }
  }
});

// ---------------------------------------------------------------------------
// 既知の結果との照合
// ---------------------------------------------------------------------------

// README.md「現在の正方形空盤面の主結果」より（非不偏：左 V/S・右 H/S）
const PARTIZAN_KNOWN = {
  3: (r) => "L",                                   // 全 r で L（水準 A）
  4: (r) => (r <= 3 ? "L" : r <= 7 ? "P" : "R"),   // 0〜3: L、4〜7: P、8以上: R
  5: (r) => (r === 0 ? "R" : "L"),                 // 0: R、1以上: L
};

test("完全読み：3×3 非不偏は r=0..10 ですべて L", () => {
  const s = new G.Solver(3, 3, "partizan");
  for (let r = 0; r <= 10; r++) assert.strictEqual(s.classifyEmpty(r), PARTIZAN_KNOWN[3](r), `r=${r}`);
});

test("完全読み：4×4 非不偏は r=0..3 L、4..7 P、8..12 R", () => {
  const s = new G.Solver(4, 4, "partizan");
  for (let r = 0; r <= 12; r++) assert.strictEqual(s.classifyEmpty(r), PARTIZAN_KNOWN[4](r), `r=${r}`);
});

test("完全読み：5×5 非不偏は r=0 R、r=1..10 L", () => {
  const s = new G.Solver(5, 5, "partizan");
  for (let r = 0; r <= 10; r++) assert.strictEqual(s.classifyEmpty(r), PARTIZAN_KNOWN[5](r), `r=${r}`);
});

test("完全読み：6×6 非不偏は r=0 N、r=1 R", () => {
  // README.md：6×6 非不偏は 0: N、1以上: R
  const s = new G.Solver(6, 6, "partizan");
  assert.strictEqual(s.classifyEmpty(0), "N");
  assert.strictEqual(s.classifyEmpty(1), "R");
});

// 不偏：results/impartial-square-sg-345.json の厳密 SG 値と照合
function sgOf(solverMemo, w, h, cols, r) {
  const k = cols.join(",") + "|" + r;
  if (solverMemo.has(k)) return solverMemo.get(k);
  const opts = new Set();
  for (const mv of G.legalMovesCols(cols, h, "impartial", "L")) {
    const nx = G.applyCols(cols, h, r, mv.piece, mv.x);
    opts.add(sgOf(solverMemo, w, h, nx.cols, nx.r));
  }
  let g = 0;
  while (opts.has(g)) g++;
  solverMemo.set(k, g);
  return g;
}

const SG_JSON = path.join(__dirname, "..", "results", "impartial-square-sg-345.json");
const sgData = JSON.parse(fs.readFileSync(SG_JSON, "utf8")).sizes;
function knownSG(n, r) {
  const e = sgData[String(n)];
  return r < e.empty_start ? e.preperiod[r] : e.cycle[(r - e.empty_start) % e.period];
}

for (const [n, maxR] of [[3, 6], [4, 14], [5, 4]]) {
  test(`不偏 ${n}×${n}：r=0..${maxR} の勝敗（N/P）と SG 値が results/ の表と一致`, () => {
    const solver = new G.Solver(n, n, "impartial");
    const memo = new Map();
    const empty = new Array(n).fill(0);
    for (let r = 0; r <= maxR; r++) {
      const g = knownSG(n, r);
      assert.strictEqual(sgOf(memo, n, n, empty, r), g, `SG r=${r}`);
      assert.strictEqual(solver.classifyEmpty(r), g > 0 ? "N" : "P", `outcome r=${r}`);
    }
  });
}

test("CPU：必勝局面では勝ち手を選ぶ（3×3 非不偏・左先手）", () => {
  const solver = new G.Solver(3, 3, "partizan");
  const s = G.createGame({ width: 3, height: 3, r: 2, mode: "partizan", first: "L" });
  for (let i = 0; i < 20; i++) {
    const res = solver.chooseMove(s);
    assert.ok(res.exact && res.winning);
    const nx = G.applyMove(s, res.move).state;
    assert.strictEqual(solver.wins(nx.cols, nx.r, nx.turn), false);
  }
});

test("CPU：大きい盤面（7×7）では時間制限つき探索で合法手を返す", () => {
  const solver = new G.Solver(7, 7, "impartial");
  const s = G.createGame({ width: 7, height: 7, r: 3, mode: "impartial" });
  const t0 = Date.now();
  const res = solver.chooseMove(s, { nodeBudget: 20000, timeMs: 300 });
  assert.ok(G.isLegal(s, res.move));
  assert.ok(Date.now() - t0 < 3000);
  assert.ok(res.depth >= 1);
});

// ---------------------------------------------------------------------------
// CPU の強さ（よわい・ふつう・つよい）
// ---------------------------------------------------------------------------

/** 再現できる乱数（mulberry32） */
function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** 2つの CPU（強さ指定）を対局させ、勝者を返す。各手の合法性も確かめる。 */
function playOut(w, h, r, mode, first, levelL, levelR, rand, check) {
  const solvers = { L: new G.Solver(w, h, mode), R: new G.Solver(w, h, mode) };
  const lv = { L: levelL, R: levelR };
  let s = G.createGame({ width: w, height: h, r, mode, first });
  for (let ply = 0; ply < 500; ply++) {
    const win = G.winner(s);
    if (win) return win;
    const res = solvers[s.turn].chooseMoveLevel(s, lv[s.turn], { random: rand, timeMs: 200, nodeBudget: 300000 });
    if (check) check(s, res);
    assert.ok(G.isLegal(s, res.move), `illegal ${JSON.stringify(res.move)}`);
    s = G.applyMove(s, res.move).state;
  }
  throw new Error("game did not end");
}

test("よわい：いろいろな盤面・モードで合法手しか打たない（300 局）", () => {
  const rand = rng(1);
  let moves = 0;
  for (let g = 0; g < 300; g++) {
    const w = 3 + (g % 5), h = 3 + ((g * 3) % 5), mode = g % 2 ? "impartial" : "partizan";
    playOut(w, h, g % 4, mode, g % 3 ? "L" : "R", "weak", "weak", rand, (s, res) => {
      moves++;
      assert.strictEqual(res.level, "weak");
      assert.ok(G.legalMoves(s).some((m) => m.piece === res.move.piece && m.x === res.move.x));
    });
  }
  assert.ok(moves > 1000);
});

test("よわい：ほぼランダムだが、即勝ちの手はランダムより高い確率で選ぶ", () => {
  // ランダム対局から「即勝ちの手と、そうでない手が両方ある」局面を集める
  const rand = rng(7), positions = [];
  for (let g = 0; g < 400 && positions.length < 40; g++) {
    let s = G.createGame({ width: 4, height: 4, r: 1, mode: "impartial" });
    while (!G.winner(s)) {
      const info = G.quickScan(s);
      const k = info.filter((c) => c.immediateWin).length;
      if (k > 0 && k <= info.length / 3) { positions.push({ s, frac: k / info.length }); break; }
      const ms = G.legalMoves(s);
      s = G.applyMove(s, ms[Math.floor(rand() * ms.length)]).state;
    }
  }
  assert.ok(positions.length >= 20, "test positions");
  const solver = new G.Solver(4, 4, "impartial");
  let hit = 0, expectRandom = 0, trials = 0;
  for (const { s, frac } of positions) {
    for (let t = 0; t < 25; t++) {
      const res = solver.chooseMoveLevel(s, "weak", { random: rand });
      const nx = G.applyMove(s, res.move).state;
      if (G.legalMoves(nx).length === 0) hit++;
      expectRandom += frac;
      trials++;
    }
  }
  // 一様ランダムなら expectRandom/trials（1/3 以下）。よわいは半分以上の確率で即勝ちを拾うので明らかに上回る
  assert.ok(hit / trials > 0.5, `hit rate ${hit / trials}`);
  assert.ok(hit / trials > expectRandom / trials + 0.2);
  // ただし毎回ではない（よわいので取りこぼす）
  assert.ok(hit < trials, "weak should sometimes miss");
});

test("ふつう：合法手だけを打ち、即勝ちの手があれば必ず選ぶ", () => {
  const rand = rng(11);
  let wins = 0;
  for (let g = 0; g < 60; g++) {
    const w = 3 + (g % 4), mode = g % 2 ? "impartial" : "partizan";
    playOut(w, w, g % 3, mode, "L", "normal", "weak", rand, (s, res) => {
      if (res.level !== "normal") return;
      const info = G.quickScan(s);
      if (info.some((c) => c.immediateWin)) {
        wins++;
        const nx = G.applyMove(s, res.move).state;
        assert.strictEqual(G.legalMoves(nx).length, 0, "normal missed an immediate win");
      }
    });
  }
  assert.ok(wins > 10);
});

test("ふつう：ときどきミスをする（ミス率 0 なら起きず、既定では起きる）", () => {
  const s = G.createGame({ width: 5, height: 5, r: 1, mode: "partizan" });
  const solver = new G.Solver(5, 5, "partizan");
  const rand = rng(3);
  let mistakes = 0;
  for (let t = 0; t < 100; t++) if (solver.chooseMoveLevel(s, "normal", { random: rand, timeMs: 50 }).mistake) mistakes++;
  assert.ok(mistakes > 5 && mistakes < 40, `mistakes ${mistakes}`);
  for (let t = 0; t < 30; t++) assert.ok(!solver.chooseMoveLevel(s, "normal", { random: rand, timeMs: 50, mistakeRate: 0 }).mistake);
});

test("つよい：小さい盤面の必勝局面では勝ちを逃さない（3×3・4×4 のランダム局面）", () => {
  const rand = rng(5);
  let checked = 0;
  for (const [n, mode] of [[3, "partizan"], [3, "impartial"], [4, "partizan"], [4, "impartial"]]) {
    const oracle = new G.Solver(n, n, mode);
    const cpu = new G.Solver(n, n, mode);
    for (let g = 0; g < 40; g++) {
      let s = G.createGame({ width: n, height: n, r: g % 5, mode, first: g % 2 ? "L" : "R" });
      while (!G.winner(s)) {
        if (oracle.wins(s.cols, s.r, s.turn)) {
          const res = cpu.chooseMoveLevel(s, "strong", { random: rand });
          assert.strictEqual(res.level, "strong");
          assert.ok(res.exact && res.winning);
          const nx = G.applyMove(s, res.move).state;
          assert.strictEqual(oracle.wins(nx.cols, nx.r, nx.turn), false, "strong let a win slip");
          checked++;
        }
        const ms = G.legalMoves(s);
        s = G.applyMove(s, ms[Math.floor(rand() * ms.length)]).state;
      }
    }
  }
  assert.ok(checked > 200, `checked ${checked}`);
});

test("つよい：5×5 非不偏 r=1（左の必勝）で左を持てば、よわい・ふつう相手に全勝", () => {
  const rand = rng(9);
  for (const opp of ["weak", "normal"]) {
    for (const first of ["L", "R"]) {
      for (let g = 0; g < 3; g++) {
        assert.strictEqual(playOut(5, 5, 1, "partizan", first, "strong", opp, rand), "L", `${opp} first=${first}`);
      }
    }
  }
});

test("強さの順序：ふつうはよわいに、つよいはふつうに勝ち越す（4×4 不偏 r=2、先後入れ替え）", () => {
  const rand = rng(13);
  const score = (a, b, games) => {
    let aw = 0;
    for (let g = 0; g < games; g++) {
      const aSide = g % 2 ? "L" : "R";
      const win = playOut(4, 4, 2, "impartial", g % 4 < 2 ? "L" : "R",
        aSide === "L" ? a : b, aSide === "L" ? b : a, rand);
      if (win === aSide) aw++;
    }
    return aw / games;
  };
  const nw = score("normal", "weak", 40), sn = score("strong", "normal", 40);
  assert.ok(nw > 0.55, `normal vs weak ${nw}`);
  assert.ok(sn >= 0.5, `strong vs normal ${sn}`);
});

test("handleCpuRequest（Worker とメインスレッド共通）：強さ別の手と形勢判断を返す", () => {
  const cache = new Map();
  const s = G.createGame({ width: 3, height: 3, r: 2, mode: "partizan", first: "L" });
  const st = { w: s.w, h: s.h, mode: s.mode, r: s.r, turn: s.turn, cols: s.cols };
  for (const level of ["weak", "normal", "strong"]) {
    const res = G.handleCpuRequest({ type: "move", state: st, level, opts: { random: rng(2) } }, cache);
    assert.strictEqual(res.level, level);
    assert.ok(G.isLegal(s, res.move));
  }
  const a = G.handleCpuRequest({ type: "analyze", state: st }, cache);
  assert.strictEqual(a.result, true); // 3×3 非不偏は L の勝ち
  assert.ok(a.good.length > 0);
  // ふつう・よわいは完全読み用のソルバーと別のものを使う
  assert.ok(cache.has("3x3:partizan:exact") && cache.has("3x3:partizan:light"));
  // 結果は構造化複製できる（postMessage で送れる）
  assert.deepStrictEqual(structuredClone(a), a);
});

// ---------------------------------------------------------------------------
// 消去のライン数（カットイン演出で使う）
test("ライン数：横4連は1本、5連も1本、縦横の交差は2本", () => {
  assert.strictEqual(G.countLines(colsFrom(["....", "....", "....", "####"]), 4), 1);
  assert.strictEqual(G.countLines(colsFrom([".....", "#####"]), 2), 1);
  assert.strictEqual(G.countLines(colsFrom(["..#.", "..#.", "..#.", "####"]), 4), 2);
  assert.strictEqual(G.countLines(colsFrom(["###.", "...."]), 2), 0);
  // applyMove の clears に本数が入る
  const st = { ...G.createGame({ width: 4, height: 4, r: 1, mode: "impartial" }), cols: colsFrom(["....", "....", "....", "###."]) };
  st.owner = st.cols.map((c) => Array.from({ length: 4 }, (_, y) => ((c >>> y) & 1 ? "L" : 0)));
  const res = G.applyMove(st, { piece: "V", x: 3 });
  assert.strictEqual(res.clears.length, 1);
  assert.strictEqual(res.clears[0].lines, 1);
});

// ---------------------------------------------------------------------------
// ヒント（必勝法の表示）：analyzeHint の結果を、別に作ったソルバーの完全読みと照合する
function randomPosition(w, h, mode, r, plies, rand) {
  let st = G.createGame({ width: w, height: h, r, mode, first: rand() < 0.5 ? "L" : "R" });
  for (let i = 0; i < plies; i++) {
    const ms = G.legalMoves(st);
    if (!ms.length) break;
    st = G.applyMove(st, ms[Math.floor(rand() * ms.length)]).state;
  }
  return st;
}
const plainState = (s) => ({ w: s.w, h: s.h, mode: s.mode, r: s.r, turn: s.turn, cols: s.cols.slice() });

/** 参照：予算なしの完全読みで、各合法手が勝ちか（相手が必敗になるか） */
function referenceHint(st) {
  const ref = new G.Solver(st.w, st.h, st.mode);
  const opp = G.other(st.turn);
  const moves = G.legalMovesCols(st.cols, st.h, st.mode, st.turn).map((mv) => {
    const nx = G.applyCols(st.cols, st.h, st.r, mv.piece, mv.x);
    return { key: mv.piece + mv.x, win: !ref.wins(nx.cols, nx.r, opp) };
  });
  const lWins = ref.wins(st.cols, st.r, "L"), rWins = ref.wins(st.cols, st.r, "R");
  return { moves, win: ref.wins(st.cols, st.r, st.turn), cls: G.outcomeClass(lWins, rWins) };
}

test("ヒント：既知の小さい盤面で「勝ち」と出る手が完全読みの必勝手と一致する（3×3〜5×5・両モード・ランダム局面 約 120 個）", () => {
  const rand = rng(11);
  let checked = 0, winMoves = 0;
  for (const [w, h, mode, r] of [[3, 3, "partizan", 2], [4, 4, "partizan", 3], [4, 4, "impartial", 2], [5, 5, "partizan", 1], [5, 4, "impartial", 1], [4, 5, "partizan", 4]]) {
    const solver = new G.Solver(w, h, mode);   // ゲームと同じく memo を使い回す
    for (let k = 0; k < 20; k++) {
      const st = randomPosition(w, h, mode, r, Math.floor(rand() * 6), rand);
      if (G.winner(st)) continue;
      const hint = G.analyzeHint(solver, plainState(st), { nodeBudget: 5e6 });
      const ref = referenceHint(st);
      assert.strictEqual(hint.complete, true, "小さい盤面は読み切れる");
      assert.strictEqual(hint.win, ref.win);
      assert.strictEqual(hint.cls, ref.cls, `分類 ${w}x${h} ${mode}`);
      assert.strictEqual(hint.moves.length, ref.moves.length);
      for (const m of hint.moves) {
        const rm = ref.moves.find((x) => x.key === m.piece + m.x);
        assert.ok(rm, "合法手だけを評価する");
        assert.strictEqual(m.eval, rm.win ? "win" : "lose", `${m.piece}${m.x} @ ${w}x${h} ${mode}`);
        if (rm.win) winMoves++;
      }
      // 最善手：勝ちがあれば勝ち手、なければ「負け確定」
      if (ref.win) assert.ok(hint.best.kind === "win" && ref.moves.find((x) => x.key === hint.best.piece + hint.best.x).win);
      else assert.strictEqual(hint.best.kind, "lost");
      checked++;
    }
  }
  assert.ok(checked >= 90 && winMoves > 20, `checked=${checked} winMoves=${winMoves}`);
});

test("ヒント：空盤面の分類が既知の結果と一致（4×4 非不偏 r=0..7、5×5 非不偏 r=0..2、不偏の SG 値）", () => {
  const s4 = new G.Solver(4, 4, "partizan");
  const empty = (w) => new Array(w).fill(0);
  for (let r = 0; r <= 7; r++) {
    const hint = G.analyzeHint(s4, { w: 4, h: 4, mode: "partizan", r, turn: "L", cols: empty(4) }, { nodeBudget: 5e6 });
    assert.strictEqual(hint.cls, r <= 3 ? "L" : "P", `4x4 r=${r}`);
  }
  const s5 = new G.Solver(5, 5, "partizan");
  for (const [r, cls] of [[0, "R"], [1, "L"], [2, "L"]]) {
    assert.strictEqual(G.analyzeHint(s5, { w: 5, h: 5, mode: "partizan", r, turn: "R", cols: empty(5) }, { nodeBudget: 5e6 }).cls, cls, `5x5 r=${r}`);
  }
  for (const [n, maxR] of [[3, 6], [4, 8]]) {
    const s = new G.Solver(n, n, "impartial");
    for (let r = 0; r <= maxR; r++) {
      const hint = G.analyzeHint(s, { w: n, h: n, mode: "impartial", r, turn: "L", cols: empty(n) }, { nodeBudget: 5e6 });
      const g = knownSG(n, r);
      assert.strictEqual(hint.sg, g, `SG ${n}x${n} r=${r}`);
      assert.strictEqual(hint.cls, g > 0 ? "N" : "P");
      assert.strictEqual(hint.moves.some((m) => m.eval === "win"), g > 0);
    }
  }
});

test("ヒント：予算が足りないときは「不明」にし、確定させた手は完全読みと矛盾しない（5×5 小予算）", () => {
  const rand = rng(5);
  let unknown = 0, decided = 0;
  for (const mode of ["partizan", "impartial"]) {
    for (let k = 0; k < 8; k++) {
      const st = randomPosition(5, 5, mode, 2, Math.floor(rand() * 3), rand);
      if (G.winner(st)) continue;
      const hint = G.analyzeHint(new G.Solver(5, 5, mode), plainState(st), { nodeBudget: 300, timeMs: 20 });
      const ref = referenceHint(st);
      for (const m of hint.moves) {
        const rm = ref.moves.find((x) => x.key === m.piece + m.x);
        if (m.eval === "unknown") { unknown++; assert.strictEqual(m.exact, false); continue; }
        decided++;
        assert.strictEqual(m.eval, rm.win ? "win" : "lose", `${mode} ${m.piece}${m.x}`);
      }
      if (hint.win !== null) assert.strictEqual(hint.win, ref.win);
      if (hint.cls !== null) assert.strictEqual(hint.cls, ref.cls);
      if (!hint.complete) assert.ok(hint.moves.some((m) => !m.exact) || hint.cls === null);
    }
  }
  assert.ok(unknown > 0, "小予算では読み切れない手が出る");
});

test("ヒント：7×7 では読み切れず、不明の手に深さ制限つきの評価（深さ・点数）を付ける", () => {
  const st = G.createGame({ width: 7, height: 7, r: 3, mode: "partizan" });
  const t0 = Date.now();
  const hint = G.analyzeHint(new G.Solver(7, 7, "partizan"), plainState(st), { nodeBudget: 30000, timeMs: 150 });
  assert.ok(Date.now() - t0 < 3000, "予算内で返る");
  assert.strictEqual(hint.complete, false);
  assert.strictEqual(hint.cls, null);
  assert.ok(hint.depth >= 1);
  for (const m of hint.moves) {
    assert.strictEqual(m.eval, "unknown");
    assert.ok(Number.isFinite(m.score) && m.depth >= 1);
  }
  assert.strictEqual(hint.best.kind, "estimate");
  // Worker から返せる形（構造化複製）
  const viaReq = G.handleCpuRequest({ type: "hint", state: plainState(st), opts: { nodeBudget: 2000, timeMs: 30 } }, new Map());
  assert.deepStrictEqual(structuredClone(viaReq), viaReq);
});

console.log(`\n${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
