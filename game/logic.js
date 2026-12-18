/*
 * 消去ありブロック落としゲーム：ゲームロジック（表示から独立）
 *
 * ルールは ../RULES.md に従う。
 *  - 盤面は列ごとのビットマスク（ビット0 = 最下段）で表す。
 *  - ブロックは向き固定：V = 縦1×3、H = 横3×1、S = 正方形2×2（幅×高さ）。
 *  - 選んだ列位置から真下に落ち、既存ブロックに最初に当たった位置で止まる。
 *  - 着手後、残り消去回数 r > 0 なら、縦または横に4マス以上連続する占有マスを
 *    すべて同時に消し、各列を下に詰め、r を1減らす。さらに消せれば繰り返す（連鎖）。
 *  - 合法手がない手番プレイヤーの負け（通常プレイ規約）。
 *
 * ブラウザでは <script> で読み込むと window.BlockDrop、Node では require() で使える。
 */
(function (root, factory) {
  const api = factory();
  // factory 自体も公開する：file:// で Worker ファイルを読めないとき、
  // app.js が factory のソースから Blob URL の Worker を組み立てる。
  Object.defineProperty(api, "factory", { value: factory, enumerable: false });
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.BlockDrop = api;
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const PIECES = {
    V: { id: "V", w: 1, h: 3, name: "縦 1×3" },
    H: { id: "H", w: 3, h: 1, name: "横 3×1" },
    S: { id: "S", w: 2, h: 2, name: "正方形 2×2" },
  };

  const MODES = {
    impartial: { name: "不偏", L: ["V", "H", "S"], R: ["V", "H", "S"] },
    partizan: { name: "非不偏", L: ["V", "S"], R: ["H", "S"] },
  };

  const other = (p) => (p === "L" ? "R" : "L");
  const colHeight = (c) => (c ? 32 - Math.clz32(c) : 0);

  function piecesFor(mode, player) {
    const m = MODES[mode];
    if (!m) throw new Error("unknown mode: " + mode);
    return m[player];
  }

  // ---------------------------------------------------------------------------
  // 低レベル操作（列マスク配列）
  // ---------------------------------------------------------------------------

  /** ブロックを列 x（左端）に落としたときの底の行。置けなければ -1。 */
  function landingRow(cols, h, pieceId, x) {
    const p = PIECES[pieceId];
    if (x < 0 || x + p.w > cols.length) return -1;
    let base = 0;
    for (let i = x; i < x + p.w; i++) {
      const t = colHeight(cols[i]);
      if (t > base) base = t;
    }
    return base + p.h <= h ? base : -1;
  }

  /** 置いたあとの列マスク配列（消去前）。置けなければ null。 */
  function placeCols(cols, h, pieceId, x) {
    const base = landingRow(cols, h, pieceId, x);
    if (base < 0) return null;
    const p = PIECES[pieceId];
    const bits = ((1 << p.h) - 1) << base;
    const next = cols.slice();
    for (let i = x; i < x + p.w; i++) next[i] |= bits;
    return next;
  }

  /** 4連以上の部分のマスク（各ビット列について） */
  function runMask(m) {
    const s = m & (m >>> 1) & (m >>> 2) & (m >>> 3);
    return s | (s << 1) | (s << 2) | (s << 3);
  }

  /** 消去対象マス（列マスク配列）。なければ null。 */
  function findClearMask(cols, h) {
    const w = cols.length;
    const clear = new Array(w).fill(0);
    let any = false;
    // 縦
    for (let x = 0; x < w; x++) {
      const v = runMask(cols[x]);
      if (v) { clear[x] |= v; any = true; }
    }
    // 横
    if (w >= 4) {
      for (let y = 0; y < h; y++) {
        let row = 0;
        for (let x = 0; x < w; x++) if ((cols[x] >>> y) & 1) row |= 1 << x;
        const hr = runMask(row);
        if (hr) {
          any = true;
          for (let x = 0; x < w; x++) if ((hr >>> x) & 1) clear[x] |= 1 << y;
        }
      }
    }
    return any ? clear : null;
  }

  /** 4マス以上並んだ「ライン」（縦・横の極大な連続）の本数。消去の演出で使う */
  function countLines(cols, h) {
    const w = cols.length;
    let n = 0;
    const runs = (m, len) => {
      let k = 0, c = 0;
      for (let i = 0; i <= len; i++) {
        if (i < len && ((m >>> i) & 1)) k++;
        else { if (k >= 4) c++; k = 0; }
      }
      return c;
    };
    for (let x = 0; x < w; x++) n += runs(cols[x], h);
    for (let y = 0; y < h; y++) {
      let row = 0;
      for (let x = 0; x < w; x++) if ((cols[x] >>> y) & 1) row |= 1 << x;
      n += runs(row, w);
    }
    return n;
  }

  /** 消去マスを除き、各列を下に詰める */
  function compactCols(cols, clear) {
    return cols.map((c, x) => {
      let rest = c & ~clear[x];
      let out = 0, k = 0;
      for (let y = 0; rest; y++) {
        if (rest & 1) out |= 1 << k++;
        rest >>>= 1;
      }
      return out;
    });
  }

  /** 着手（落下＋連鎖消去）。{cols, r} を返す。置けなければ null。 */
  function applyCols(cols, h, r, pieceId, x) {
    let next = placeCols(cols, h, pieceId, x);
    if (!next) return null;
    while (r > 0) {
      const clear = findClearMask(next, h);
      if (!clear) break;
      next = compactCols(next, clear);
      r--;
    }
    return { cols: next, r };
  }

  function legalMovesCols(cols, h, mode, player) {
    const moves = [];
    for (const id of piecesFor(mode, player)) {
      const pw = PIECES[id].w;
      for (let x = 0; x + pw <= cols.length; x++) {
        if (landingRow(cols, h, id, x) >= 0) moves.push({ piece: id, x });
      }
    }
    return moves;
  }

  // ---------------------------------------------------------------------------
  // 高レベル状態（表示用に各マスの持ち主も追跡する）
  // ---------------------------------------------------------------------------

  /**
   * state = { w, h, mode, r, turn, cols: number[], owner: (0|"L"|"R")[][] }
   * owner[x][y] はマス (x, y) を置いたプレイヤー（0 = 空）。消去には影響しない。
   */
  function createGame(opts) {
    const w = opts.width ?? 5, h = opts.height ?? 5;
    if (w < 1 || h < 1 || w > 8 || h > 16) throw new Error("bad board size");
    const r = opts.r ?? 0;
    if (!Number.isInteger(r) || r < 0) throw new Error("r must be a non-negative integer");
    const mode = opts.mode ?? "partizan";
    if (!MODES[mode]) throw new Error("unknown mode: " + mode);
    return {
      w, h, mode, r,
      turn: opts.first ?? "L",
      cols: new Array(w).fill(0),
      owner: Array.from({ length: w }, () => new Array(h).fill(0)),
    };
  }

  function legalMoves(state) {
    return legalMovesCols(state.cols, state.h, state.mode, state.turn);
  }

  function isLegal(state, move) {
    return piecesFor(state.mode, state.turn).includes(move.piece) &&
      landingRow(state.cols, state.h, move.piece, move.x) >= 0;
  }

  /** 落下位置のプレビュー：置かれるマスの座標一覧。置けなければ null。 */
  function previewCells(state, move) {
    const base = landingRow(state.cols, state.h, move.piece, move.x);
    if (base < 0) return null;
    const p = PIECES[move.piece], cells = [];
    for (let i = 0; i < p.w; i++) for (let j = 0; j < p.h; j++) cells.push([move.x + i, base + j]);
    return cells;
  }

  /**
   * 着手を適用する。元の state は変更しない。
   * 返り値: { state, placed: [[x,y]...], clears: [{ before, cells: [[x,y]...] }...] }
   *   clears の各要素は連鎖の1段（before はその消去直前の盤面 state、lines は消えたラインの本数）。
   */
  function applyMove(state, move) {
    if (!isLegal(state, move)) throw new Error("illegal move: " + JSON.stringify(move));
    const placed = previewCells(state, move);
    let cols = placeCols(state.cols, state.h, move.piece, move.x);
    let owner = state.owner.map((c) => c.slice());
    for (const [x, y] of placed) owner[x][y] = state.turn;
    let r = state.r;
    const clears = [];
    while (r > 0) {
      const clear = findClearMask(cols, state.h);
      if (!clear) break;
      const cells = [];
      for (let x = 0; x < state.w; x++)
        for (let y = 0; y < state.h; y++) if ((clear[x] >>> y) & 1) cells.push([x, y]);
      clears.push({ before: { ...state, cols, owner, r }, cells, lines: countLines(cols, state.h) });
      owner = owner.map((col, x) => {
        const kept = col.filter((o, y) => o && !((clear[x] >>> y) & 1));
        while (kept.length < state.h) kept.push(0);
        return kept;
      });
      cols = compactCols(cols, clear);
      r--;
    }
    const next = { ...state, cols, owner, r, turn: other(state.turn) };
    return { state: next, placed, clears };
  }

  /** 勝者（手番側に合法手がなければ相手の勝ち）。対局中なら null。 */
  function winner(state) {
    return legalMoves(state).length === 0 ? other(state.turn) : null;
  }

  // ---------------------------------------------------------------------------
  // 探索（CPU）
  // ---------------------------------------------------------------------------

  class BudgetExceeded extends Error {}

  /**
   * 盤面サイズ・モードごとのソルバー。完全読みの結果はメモ化して使い回す。
   * key: 列マスクを 2^7 進でまとめた数（w <= 7, h <= 7 で 2^49 未満）× 2 + 手番。
   */
  class Solver {
    constructor(w, h, mode) {
      if (w > 7 || h > 7) throw new Error("Solver supports w, h <= 7");
      this.w = w; this.h = h; this.mode = mode;
      this.memo = []; // memo[r] : Map<key, boolean>（手番側が勝つか）
      this.nodes = 0;
      this.budget = Infinity;
    }

    key(cols, turn) {
      let k = 0;
      for (let i = cols.length - 1; i >= 0; i--) k = k * 128 + cols[i];
      return k * 2 + (turn === "L" ? 0 : 1);
    }

    /** 手番側が必勝なら true（完全読み）。node 予算を超えたら BudgetExceeded。 */
    wins(cols, r, turn) {
      let m = this.memo[r];
      if (!m) m = this.memo[r] = new Map();
      const k = this.key(cols, turn);
      const hit = m.get(k);
      if (hit !== undefined) return hit;
      if (++this.nodes > this.budget) throw new BudgetExceeded();
      let res = false;
      for (const mv of legalMovesCols(cols, this.h, this.mode, turn)) {
        const nx = applyCols(cols, this.h, r, mv.piece, mv.x);
        if (!this.wins(nx.cols, nx.r, other(turn))) { res = true; break; }
      }
      m.set(k, res);
      return res;
    }

    /** memo が大きくなりすぎたら捨てる（Map の上限とメモリ対策） */
    trimMemo(limit = MEMO_LIMIT) {
      let n = 0;
      for (const m of this.memo) if (m) n += m.size;
      for (const m of this.sgMemo || []) if (m) n += m.size;
      if (n > limit) { this.memo = []; this.sgMemo = []; }
    }

    /** 予算つき完全読み。決着がつけば true/false、予算切れなら null。 */
    tryWins(cols, r, turn, budget) {
      this.trimMemo();
      this.nodes = 0;
      this.budget = budget;
      try {
        return this.wins(cols, r, turn);
      } catch (e) {
        if (e instanceof BudgetExceeded) return null;
        throw e;
      } finally {
        this.budget = Infinity;
      }
    }

    /** 不偏モードの SG 値（完全読み）。node 予算を超えたら BudgetExceeded。 */
    sg(cols, r) {
      if (!this.sgMemo) this.sgMemo = [];
      let m = this.sgMemo[r];
      if (!m) m = this.sgMemo[r] = new Map();
      const k = this.key(cols, "L");
      const hit = m.get(k);
      if (hit !== undefined) return hit;
      if (++this.nodes > this.budget) throw new BudgetExceeded();
      const seen = new Set();
      for (const mv of legalMovesCols(cols, this.h, this.mode, "L")) {
        const nx = applyCols(cols, this.h, r, mv.piece, mv.x);
        seen.add(this.sg(nx.cols, nx.r));
      }
      let g = 0;
      while (seen.has(g)) g++;
      m.set(k, g);
      return g;
    }

    /** 予算つき SG 値。予算切れなら null。 */
    trySG(cols, r, budget) {
      this.trimMemo();
      this.nodes = 0;
      this.budget = budget;
      try {
        return this.sg(cols, r);
      } catch (e) {
        if (e instanceof BudgetExceeded) return null;
        throw e;
      } finally {
        this.budget = Infinity;
      }
    }

    /** 空盤面の勝敗分類（L / R / N / P） */
    classifyEmpty(r) {
      const empty = new Array(this.w).fill(0);
      const lFirst = this.wins(empty, r, "L") ? "L" : "R";
      const rFirst = this.wins(empty, r, "R") ? "R" : "L";
      if (lFirst === "L" && rFirst === "R") return "N";
      if (lFirst === "R" && rFirst === "L") return "P";
      return lFirst; // 両方同じ勝者
    }

    // ---- 深さ制限探索（大きい盤面用） ----

    evaluate(cols, r, turn) {
      // 評価：自分の合法手数 − 相手の合法手数
      return legalMovesCols(cols, this.h, this.mode, turn).length -
        legalMovesCols(cols, this.h, this.mode, other(turn)).length;
    }

    negamax(cols, r, turn, depth, alpha, beta, ply, deadline) {
      const m = this.memo[r];
      if (m) {
        const hit = m.get(this.key(cols, turn));
        if (hit !== undefined) return hit ? WIN - ply : -WIN + ply;
      }
      const moves = legalMovesCols(cols, this.h, this.mode, turn);
      if (moves.length === 0) return -WIN + ply;
      if (depth === 0) return this.evaluate(cols, r, turn);
      if ((++this.nodes & 1023) === 0 && Date.now() > deadline) throw new BudgetExceeded();
      let best = -Infinity;
      for (const mv of moves) {
        const nx = applyCols(cols, this.h, r, mv.piece, mv.x);
        const v = -this.negamax(nx.cols, nx.r, other(turn), depth - 1, -beta, -alpha, ply + 1, deadline);
        if (v > best) best = v;
        if (v > alpha) alpha = v;
        if (alpha >= beta) break;
      }
      return best;
    }

    /**
     * CPU の手を選ぶ。
     *  1. 予算内で完全読みを試みる。決着すれば勝ち手（なければ粘る手）を返す。
     *  2. 予算切れなら、時間制限つきの反復深化 αβ 探索で選ぶ。
     * 返り値: { move, exact: boolean, winning: boolean|null, depth }
     */
    chooseMove(state, opts = {}) {
      const budget = opts.nodeBudget ?? 400000;
      const timeMs = opts.timeMs ?? 800;
      const rand = opts.random ?? Math.random;
      const { cols, r, turn } = state;
      const moves = legalMovesCols(cols, this.h, this.mode, turn);
      if (moves.length === 0) return null;
      const children = moves.map((mv) => ({ mv, nx: applyCols(cols, this.h, r, mv.piece, mv.x) }));

      const exact = this.tryWins(cols, r, turn, budget);
      if (exact === true) {
        // 勝ち手が複数あればランダムに選ぶ（予算内で読めた子だけを候補にする）
        const pick = children.filter((c) => this.tryWins(c.nx.cols, c.nx.r, other(turn), budget) === false);
        return { move: pick[Math.floor(rand() * pick.length)].mv, exact: true, winning: true, depth: Infinity };
      }

      // 負け確定 or 未決着：深さ制限探索で最善（負けなら最も粘る手）を選ぶ
      const deadline = Date.now() + timeMs;
      let bestMoves = [children[0].mv], depthDone = 0;
      for (let depth = 1; depth <= 64; depth++) {
        try {
          this.nodes = 0;
          let best = -Infinity, cand = [];
          for (const c of children) {
            const v = -this.negamax(c.nx.cols, c.nx.r, other(turn), depth - 1, -Infinity, Infinity, 1, deadline);
            if (v > best) { best = v; cand = [c.mv]; } else if (v === best) cand.push(c.mv);
          }
          bestMoves = cand; depthDone = depth;
          if (Math.abs(best) > WIN - 1000) break; // 読み切った
        } catch (e) {
          if (e instanceof BudgetExceeded) break;
          throw e;
        }
      }
      return {
        move: bestMoves[Math.floor(rand() * bestMoves.length)],
        exact: exact === false,
        winning: exact === false ? false : null,
        depth: depthDone,
      };
    }

    /**
     * 強さを指定して手を選ぶ。level: "weak" | "normal" | "strong"。
     *  - weak  : ほぼランダム。即勝ちの手は半分くらいの確率で拾い、
     *            1手で負けが決まる手（相手に即勝ちを許す手）を少しだけ避ける。
     *  - normal: 浅い αβ 探索（既定で深さ 3・約 0.3 秒）＋評価のゆらぎ。
     *            即勝ちは逃さないが、ときどき（既定 20%）読みを無視して
     *            「1手負けではない手」から適当に選ぶミスをする。
     *  - strong: chooseMove（完全読み → 反復深化 αβ）。
     * 返り値は chooseMove と同じ形に level を加えたもの。
     */
    chooseMoveLevel(state, level, opts = {}) {
      const rand = opts.random ?? Math.random;
      if (level === "strong") return { ...this.chooseMove(state, opts), level };
      const info = quickScan(state);
      if (!info.length) return null;
      const pick = (arr) => arr[Math.floor(rand() * arr.length)].mv;
      const wins = info.filter((s) => s.immediateWin);
      const safe = info.filter((s) => !s.blunder);
      if (level === "weak") {
        let move;
        if (wins.length && rand() < 0.5) move = pick(wins);
        else if (safe.length && rand() < 0.6) move = pick(safe);
        else move = pick(info);
        return { move, level, exact: false, winning: null, depth: 0 };
      }
      if (level !== "normal") throw new Error("unknown level: " + level);
      if (wins.length) return { move: pick(wins), level, exact: true, winning: true, depth: 1 };
      const mistakeRate = opts.mistakeRate ?? 0.2;
      if (rand() < mistakeRate) {
        return { move: pick(safe.length ? safe : info), level, exact: false, winning: null, depth: 0, mistake: true };
      }
      const maxDepth = opts.maxDepth ?? 3;
      const deadline = Date.now() + (opts.timeMs ?? 300);
      const noise = opts.noise ?? 1.5;
      const { turn } = state;
      // memo に完全読みの結果が入っていると強くなりすぎるので、ここでは使わない
      const savedMemo = this.memo;
      this.memo = [];
      let scores = null, depthDone = 0;
      try {
        for (let depth = 1; depth <= maxDepth; depth++) {
          try {
            this.nodes = 0;
            const s = info.map((c) =>
              -this.negamax(c.nx.cols, c.nx.r, other(turn), depth - 1, -Infinity, Infinity, 1, deadline));
            scores = s; depthDone = depth;
          } catch (e) {
            if (e instanceof BudgetExceeded) break;
            throw e;
          }
        }
      } finally {
        this.memo = savedMemo;
      }
      if (!scores) scores = info.map((c) => (c.blunder ? -WIN : 0));
      let best = -Infinity, cand = [];
      info.forEach((c, i) => {
        const v = scores[i] + (Math.abs(scores[i]) < WIN - 1000 ? (rand() * 2 - 1) * noise : 0);
        if (v > best) { best = v; cand = [c]; } else if (v === best) cand.push(c);
      });
      return { move: pick(cand), level, exact: false, winning: null, depth: depthDone };
    }
  }

  const WIN = 1e6;
  const MEMO_LIMIT = 6000000; // memo の合計がこれを超えたら捨てる（Map の上限は約 1600 万）

  /** 各合法手について「即勝ち（相手に手がない）」「1手負け（相手に即勝ちの返し手がある）」を調べる */
  function quickScan(state) {
    const { cols, h, mode, turn, r } = state;
    const opp = other(turn);
    return legalMovesCols(cols, h, mode, turn).map((mv) => {
      const nx = applyCols(cols, h, r, mv.piece, mv.x);
      const replies = legalMovesCols(nx.cols, h, mode, opp);
      const immediateWin = replies.length === 0;
      let blunder = false;
      for (const om of replies) {
        const n2 = applyCols(nx.cols, h, nx.r, om.piece, om.x);
        if (legalMovesCols(n2.cols, h, mode, turn).length === 0) { blunder = true; break; }
      }
      return { mv, nx, immediateWin, blunder };
    });
  }

  /** 左手番・右手番それぞれの勝敗から分類 N / P / L / R を決める（どちらか不明なら null） */
  function outcomeClass(lWins, rWins) {
    if (lWins === null || rWins === null) return null;
    if (lWins && rWins) return "N";
    if (!lWins && !rWins) return "P";
    return lWins ? "L" : "R";
  }

  /**
   * ヒント（必勝法の表示）用の解析。手番側の各合法手を「勝ち・負け・不明」に分類する。
   *   win     : その手を打てば手番側の必勝（相手から見て必敗の局面に移る）
   *   lose    : その手を打つと、相手が正しく打てば手番側の負け
   *   unknown : 予算（ノード数・時間）の範囲では読み切れなかった
   * 完全読みは Solver の memo を使い回す。読み切れなかった手は、時間制限つきの深さ制限 αβ 探索で
   * 評価し（score・depth）、その深さの中で決着が見えれば win / lose に確定させる。
   * opts: { nodeBudget, perMoveBudget, timeMs }
   * 返り値（構造化複製できる素のオブジェクト）:
   *   { turn, moves: [{ piece, x, eval, exact, score?, depth? }], win: true|false|null,
   *     cls: "N"|"P"|"L"|"R"|null, lWins, rWins, sg: number|null, best: { piece, x, kind }|null,
   *     complete: boolean, depth: number }
   */
  function analyzeHint(solver, st, opts = {}) {
    const budget = opts.nodeBudget ?? 400000;    // この解析全体で使うノード数の目安
    let left = budget;
    const spend = (fn, cap) => {
      const res = fn(Math.max(1, Math.min(cap, left)));
      left -= Math.min(solver.nodes, left);
      return res;
    };
    const timeMs = opts.timeMs ?? 600;
    const { cols, r, turn, h, mode } = st;
    const opp = other(turn);
    const legal = legalMovesCols(cols, h, mode, turn);
    const children = legal.map((mv) => ({ mv, nx: applyCols(cols, h, r, mv.piece, mv.x) }));

    // 1. 局面全体の勝敗（手番側）
    let win = legal.length ? spend((b) => solver.tryWins(cols, r, turn, b), Math.floor(budget / 2)) : false;
    const perMove = opts.perMoveBudget ?? Math.max(5000, Math.floor(left / Math.max(1, legal.length)));

    // 2. 各手の勝敗（子局面は相手の手番）
    const moves = children.map((c) => {
      const oppWins = left > 0 ? spend((b) => solver.tryWins(c.nx.cols, c.nx.r, opp, b), perMove) : null;
      const ev = oppWins === false ? "win" : oppWins === true ? "lose" : "unknown";
      return { piece: c.mv.piece, x: c.mv.x, eval: ev, exact: ev !== "unknown" };
    });
    if (moves.some((m) => m.eval === "win")) win = true;
    else if (moves.every((m) => m.eval === "lose")) win = false;

    // 3. 読み切れなかった手：深さ制限つき反復深化 αβ で評価する
    let depthDone = 0;
    const unknown = moves.map((m, i) => i).filter((i) => moves[i].eval === "unknown");
    if (unknown.length) {
      const deadline = Date.now() + timeMs;
      for (let depth = 1; depth <= 64; depth++) {
        try {
          solver.nodes = 0;
          const scores = unknown.map((i) => {
            const c = children[i];
            return -solver.negamax(c.nx.cols, c.nx.r, opp, depth - 1, -Infinity, Infinity, 1, deadline);
          });
          unknown.forEach((i, k) => { moves[i].score = scores[k]; moves[i].depth = depth; });
          depthDone = depth;
          if (scores.every((v) => Math.abs(v) > WIN - 1000)) break;
        } catch (e) {
          if (e instanceof BudgetExceeded) break;
          throw e;
        }
      }
      for (const i of unknown) {
        const m = moves[i];
        if (m.score === undefined) continue;
        // 深さ制限の中で強制勝ち・強制負けが見えたら確定（αβ は窓を狭めていないので値は正確）
        if (m.score > WIN - 1000) { m.eval = "win"; m.exact = true; }
        else if (m.score < -WIN + 1000) { m.eval = "lose"; m.exact = true; }
      }
      if (moves.some((m) => m.eval === "win")) win = true;
      else if (moves.every((m) => m.eval === "lose")) win = false;
    }

    // 4. 局面の分類（非不偏：N/P/L/R、不偏：SG 値）
    let lWins = null, rWins = null, sg = null, cls = null;
    if (mode === "impartial") {
      sg = spend((b) => solver.trySG(cols, r, b), budget);
      if (sg !== null) win = sg > 0;
      cls = win === null ? null : win ? "N" : "P";
      lWins = rWins = win;
    } else {
      const otherWins = !legalMovesCols(cols, h, mode, opp).length ? false
        : left > 0 ? spend((b) => solver.tryWins(cols, r, opp, b), budget) : null;
      if (turn === "L") { lWins = win; rWins = otherWins; } else { rWins = win; lWins = otherWins; }
      cls = outcomeClass(lWins, rWins);
    }

    // 5. 最善手：勝ち手があればその1つ。なければ深さ制限の評価がいちばん高い手（負け確定なら粘る手）
    let best = null;
    const winning = moves.filter((m) => m.eval === "win");
    if (winning.length) {
      best = { piece: winning[0].piece, x: winning[0].x, kind: "win" };
    } else if (moves.length) {
      const pool = moves.filter((m) => m.eval === "unknown");
      if (pool.length) {
        const top = pool.reduce((a, b) => ((b.score ?? -Infinity) > (a.score ?? -Infinity) ? b : a));
        best = { piece: top.piece, x: top.x, kind: "estimate" };
      } else {
        // すべて負け：相手の手が多く残る（すぐには終わらない）手を選ぶ
        let top = null, topScore = -Infinity;
        children.forEach((c, i) => {
          const v = solver.evaluate(c.nx.cols, c.nx.r, turn);
          if (v > topScore) { topScore = v; top = moves[i]; }
        });
        best = { piece: top.piece, x: top.x, kind: "lost" };
      }
    }

    return {
      turn, moves, win, cls, lWins, rWins, sg, best,
      complete: moves.every((m) => m.exact) && cls !== null,
      depth: depthDone,
    };
  }

  const LEVELS = {
    weak: { name: "よわい", short: "ほぼランダム" },
    normal: { name: "ふつう", short: "浅い読み・たまにミス" },
    strong: { name: "つよい", short: "完全読み" },
  };

  /**
   * CPU 思考の要求を処理する（Web Worker とメインスレッドの両方から使う）。
   * cache は Solver を盤面サイズ・モード・強さごとに保持する Map。
   *  { type: "move", state, level, opts }   → { move, ... } | null
   *  { type: "analyze", state, budget }     → { result: true|false|null, good: move[] }
   *  { type: "hint", state, opts }          → analyzeHint の結果
   */
  function handleCpuRequest(msg, cache) {
    const st = msg.state;
    const getSolver = (tag) => {
      const key = `${st.w}x${st.h}:${st.mode}:${tag}`;
      let s = cache.get(key);
      if (!s) { s = new Solver(st.w, st.h, st.mode); cache.set(key, s); }
      return s;
    };
    if (msg.type === "move") {
      const level = msg.level || "strong";
      // 「ふつう」「よわい」は完全読みの memo を共有しないよう別のソルバーを使う
      return getSolver(level === "strong" ? "exact" : "light").chooseMoveLevel(st, level, msg.opts || {});
    }
    if (msg.type === "analyze") {
      const s = getSolver("exact");
      const budget = msg.budget ?? 3000000;
      const result = s.tryWins(st.cols, st.r, st.turn, budget);
      let good = [];
      if (result === true) {
        good = legalMovesCols(st.cols, st.h, st.mode, st.turn).filter((mv) => {
          const nx = applyCols(st.cols, st.h, st.r, mv.piece, mv.x);
          return s.tryWins(nx.cols, nx.r, other(st.turn), budget) === false;
        });
      }
      return { result, good };
    }
    if (msg.type === "hint") {
      return analyzeHint(getSolver("exact"), st, msg.opts || {});
    }
    throw new Error("unknown request: " + msg.type);
  }

  return {
    PIECES, MODES, LEVELS, other, piecesFor, colHeight,
    landingRow, placeCols, findClearMask, countLines, compactCols, applyCols, legalMovesCols,
    createGame, legalMoves, isLegal, previewCells, applyMove, winner,
    Solver, quickScan, handleCpuRequest, analyzeHint, outcomeClass,
  };
});
