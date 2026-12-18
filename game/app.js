/* 表示と操作。ゲームのルールはすべて logic.js（window.BlockDrop）に任せる。 */
(function () {
  "use strict";
  const G = window.BlockDrop;
  const $ = (id) => document.getElementById(id);
  const NAME = { L: "左", R: "右" };
  const KEYS = ["1", "2", "3"];
  const sleep = (ms) => new Promise((res) => setTimeout(res, ms));

  let settings = null;   // { w, h, r, mode, opp, first }
  let state = null;      // 現在の局面（logic.js の state）
  let history = [];      // [{ state, logLen, last }]
  let logItems = [];     // 棋譜の各行
  let last = [];         // 直前に置かれたマス
  let sel = { L: null, R: null };
  let hoverCol = null;
  let busy = false;      // アニメーション中・CPU 思考中
  let token = 0;         // リスタート・戻すで古い非同期処理を無効化する
  let solver = null, solverKey = "";

  // ---------------------------------------------------------------- 設定
  function initSettingsUI() {
    for (const id of ["opt-w", "opt-h"]) {
      const s = $(id);
      for (let n = 3; n <= 7; n++) s.add(new Option(String(n), String(n), n === 5, n === 5));
    }
    $("btn-new").onclick = () => { settings = readSettings(); newGame(); };
    $("btn-restart").onclick = () => newGame();
    $("btn-undo").onclick = undo;
    $("btn-hint").onclick = hint;
  }

  function readSettings() {
    let r = parseInt($("opt-r").value, 10);
    if (!Number.isFinite(r) || r < 0) r = 0;
    if (r > 99) r = 99;
    $("opt-r").value = r;
    return {
      w: +$("opt-w").value,
      h: +$("opt-h").value,
      r,
      mode: document.querySelector("input[name=mode]:checked").value,
      opp: $("opt-opp").value,
      first: $("opt-first").value,
    };
  }

  const isCpu = (p) =>
    settings.opp === "cpuLR" || (settings.opp === "cpuR" && p === "R") || (settings.opp === "cpuL" && p === "L");

  function getSolver() {
    const key = `${settings.w}x${settings.h}:${settings.mode}`;
    if (key !== solverKey) { solver = new G.Solver(settings.w, settings.h, settings.mode); solverKey = key; }
    return solver;
  }

  // ---------------------------------------------------------------- 対局の流れ
  function newGame() {
    token++;
    busy = false;
    state = G.createGame({ width: settings.w, height: settings.h, r: settings.r, mode: settings.mode, first: settings.first });
    history = [];
    logItems = [];
    last = [];
    hoverCol = null;
    sel = { L: G.piecesFor(settings.mode, "L")[0], R: G.piecesFor(settings.mode, "R")[0] };
    buildBoard();
    buildPieces();
    setMessage(`${settings.w}×${settings.h}・${G.MODES[settings.mode].name}・r=${settings.r} で開始。`);
    refresh();
    maybeCpu();
  }

  async function play(move) {
    if (busy || G.winner(state) || !G.isLegal(state, move)) return;
    const my = ++token;
    busy = true;
    const mover = state.turn;
    history.push({ state, logLen: logItems.length, last });
    const res = G.applyMove(state, move);
    addLog(mover, move, res);
    updateStatus(true);

    // アニメーション：落下 → 連鎖の各段の消去 → 最終盤面
    const firstBoard = res.clears.length ? res.clears[0].before : res.state;
    renderBoard(firstBoard, { drop: res.placed, last: res.placed });
    await sleep(200);
    for (let i = 0; i < res.clears.length; i++) {
      if (my !== token) return;
      const c = res.clears[i];
      setMessage(`消去！${res.clears.length > 1 ? `（連鎖 ${i + 1}/${res.clears.length}）` : ""} 残り ${c.before.r - 1} 回`);
      renderBoard(c.before, { clearing: c.cells });
      await sleep(460);
    }
    if (my !== token) return;
    state = res.state;
    last = res.clears.length ? [] : res.placed;
    busy = false;
    if (!res.clears.length) setMessage("&nbsp;");
    refresh();
    maybeCpu();
  }

  function undo() {
    if (!history.length) return;
    token++;
    busy = false;
    const pop = () => {
      const h = history.pop();
      state = h.state;
      last = h.last;
      logItems.length = h.logLen;
    };
    pop();
    // CPU 対戦では、人間の手番まで戻す
    if (settings.opp === "cpuR" || settings.opp === "cpuL") {
      while (history.length && isCpu(state.turn)) pop();
    }
    setMessage("1手戻しました。");
    refresh();
    maybeCpu();
  }

  function maybeCpu() {
    if (G.winner(state) || !isCpu(state.turn)) return;
    const my = token;
    busy = true;
    updateStatus();
    setMessage(`CPU（${NAME[state.turn]}）が考えています…`);
    setTimeout(() => {
      if (my !== token) return;
      const res = getSolver().chooseMove(state, { nodeBudget: 600000, timeMs: 900 });
      if (my !== token) return;
      busy = false;
      const how = res.exact
        ? (res.winning ? "完全読み：CPU 必勝" : "完全読み：CPU 不利（粘ります）")
        : `深さ ${res.depth} まで読みました`;
      play(res.move).then(() => { if (!G.winner(state) && !isCpu(state.turn)) setMessage(`CPU は ${describe(res.move)}（${how}）`); });
    }, settings.opp === "cpuLR" ? 500 : 250);
  }

  function hint() {
    if (busy) return;
    if (G.winner(state)) { setMessage("対局は終わっています。"); return; }
    const s = getSolver();
    const res = s.tryWins(state.cols, state.r, state.turn, 3000000);
    if (res === null) { setMessage("この局面は大きすぎて読み切れませんでした。"); return; }
    const p = state.turn, winnerName = res ? NAME[p] : NAME[G.other(p)];
    let msg = `完全読み：手番の${NAME[p]}が${res ? "必勝" : "必敗"}（${winnerName}の勝ち）。`;
    if (res) {
      const good = G.legalMoves(state).filter((mv) => {
        const nx = G.applyCols(state.cols, state.h, state.r, mv.piece, mv.x);
        return s.tryWins(nx.cols, nx.r, G.other(p), 3000000) === false;
      });
      msg += ` 勝ち手：${good.map(describe).join("、")}`;
    }
    setMessage(msg);
  }

  // ---------------------------------------------------------------- 描画
  function buildBoard() {
    const b = $("board");
    b.innerHTML = "";
    const size = Math.max(36, Math.min(64, Math.floor(420 / Math.max(settings.w, settings.h))));
    document.documentElement.style.setProperty("--cell", size + "px");
    b.style.gridTemplateColumns = `repeat(${settings.w}, var(--cell))`;
    for (let y = settings.h - 1; y >= 0; y--) {
      for (let x = 0; x < settings.w; x++) {
        const c = document.createElement("div");
        c.className = "cell";
        c.dataset.x = x;
        c.dataset.y = y;
        b.appendChild(c);
      }
    }
    b.onmousemove = (e) => {
      const c = e.target.closest(".cell");
      if (!c) return;
      const x = +c.dataset.x;
      if (x !== hoverCol) { hoverCol = x; refreshBoard(); }
    };
    b.onmouseleave = () => { hoverCol = null; refreshBoard(); };
    b.onclick = (e) => {
      const c = e.target.closest(".cell");
      if (!c) return;
      hoverCol = +c.dataset.x;
      const mv = currentMove();
      if (mv) play(mv);
    };
  }

  function cellEl(x, y) {
    return $("board").children[(settings.h - 1 - y) * settings.w + x];
  }

  /** 表示用の着手：カーソル列を中心に、盤内に収まるよう左端を決める */
  function currentMove() {
    if (hoverCol === null) return null;
    const id = sel[state.turn];
    const pw = G.PIECES[id].w;
    const x = Math.max(0, Math.min(settings.w - pw, hoverCol - Math.floor((pw - 1) / 2)));
    return { piece: id, x };
  }

  function renderBoard(st, opts = {}) {
    const b = $("board");
    b.classList.toggle("hover-col", opts.hover != null);
    for (let x = 0; x < st.w; x++) {
      for (let y = 0; y < st.h; y++) {
        const el = cellEl(x, y);
        const o = st.owner[x][y];
        el.className = "cell" + (o ? " " + o : "");
      }
    }
    for (const [x, y] of opts.last || []) cellEl(x, y).classList.add("last");
    for (const [x, y] of opts.drop || []) cellEl(x, y).classList.add("drop");
    for (const [x, y] of opts.clearing || []) cellEl(x, y).classList.add("clearing");
    if (opts.ghost) {
      for (const [x, y] of opts.ghost.cells) cellEl(x, y).classList.add("ghost", opts.ghost.owner);
    }
    if (opts.badCols) {
      for (const x of opts.badCols) for (let y = 0; y < st.h; y++) if (!st.owner[x][y]) cellEl(x, y).classList.add("ghost-bad");
    }
    if (opts.hover != null) {
      for (let y = 0; y < st.h; y++) cellEl(opts.hover, y).classList.add("colhl");
    }
  }

  function refreshBoard() {
    if (busy) return;
    const opts = { last };
    const over = G.winner(state);
    if (!over && !isCpu(state.turn)) {
      const mv = currentMove();
      if (mv) {
        opts.hover = hoverCol;
        const cells = G.previewCells(state, mv);
        if (cells) opts.ghost = { cells, owner: state.turn };
        else opts.badCols = Array.from({ length: G.PIECES[mv.piece].w }, (_, i) => mv.x + i);
      }
    }
    renderBoard(state, opts);
  }

  function buildPieces() {
    for (const p of ["L", "R"]) {
      const box = $("pieces-" + p);
      box.innerHTML = "";
      G.piecesFor(settings.mode, p).forEach((id, i) => {
        const pc = G.PIECES[id];
        const btn = document.createElement("button");
        btn.className = "piece-btn";
        btn.dataset.piece = id;
        btn.title = pc.name;
        const mini = document.createElement("div");
        mini.className = "mini";
        mini.style.gridTemplateColumns = `repeat(${pc.w}, 9px)`;
        for (let k = 0; k < pc.w * pc.h; k++) mini.appendChild(document.createElement("i"));
        const label = document.createElement("span");
        label.textContent = pc.name;
        const key = document.createElement("span");
        key.className = "key";
        key.textContent = `[${KEYS[i]}]`;
        btn.append(mini, label, key);
        btn.onclick = () => { if (state.turn === p) { sel[p] = id; refresh(); } };
        box.appendChild(btn);
      });
    }
  }

  function updateStatus(moving = false) {
    const over = G.winner(state);
    const t = $("turn");
    if (over && !moving) {
      t.textContent = `${NAME[over]}の勝ち`;
      t.className = "turn " + over;
    } else {
      t.textContent = `手番：${NAME[state.turn]}${isCpu(state.turn) ? "（CPU）" : ""}`;
      t.className = "turn " + state.turn;
    }
    $("budget").textContent = state.r;
    for (const p of ["L", "R"]) {
      $("player-" + p).classList.toggle("active", !over && state.turn === p);
      $("who-" + p).textContent = isCpu(p) ? "CPU" : "人間";
      for (const btn of $("pieces-" + p).children) {
        btn.classList.toggle("selected", sel[p] === btn.dataset.piece);
        btn.disabled = over || state.turn !== p || isCpu(p) || busy;
      }
    }
    $("btn-undo").disabled = !history.length;
    $("btn-hint").disabled = busy || !!over;
  }

  function refresh() {
    updateStatus();
    refreshBoard();
    renderLog();
    const over = G.winner(state);
    const ov = $("overlay");
    if (over) {
      ov.innerHTML = `<div>${NAME[over]}の勝ち！<br><small>${NAME[state.turn]}は置ける手がありません</small></div>`;
      ov.classList.remove("hidden");
    } else {
      ov.classList.add("hidden");
    }
  }

  function setMessage(html) { $("message").innerHTML = html; }

  function describe(mv) {
    const pc = G.PIECES[mv.piece];
    const cols = pc.w === 1 ? `${mv.x + 1}列` : `${mv.x + 1}〜${mv.x + pc.w}列`;
    return `${pc.name}を${cols}`;
  }

  function addLog(p, mv, res) {
    let text = `${NAME[p]}：${describe(mv)}`;
    if (res.clears.length) text += ` <span class="clr">消去${res.clears.length > 1 ? "×" + res.clears.length : ""}（r→${res.state.r}）</span>`;
    logItems.push({ p, text });
  }

  function renderLog() {
    const ol = $("log");
    ol.innerHTML = logItems.map((it) => `<li class="${it.p}">${it.text}</li>`).join("");
    ol.scrollTop = ol.scrollHeight;
  }

  // ---------------------------------------------------------------- キーボード
  document.addEventListener("keydown", (e) => {
    if (e.target.matches("input, select")) return;
    if (e.key === "z" || e.key === "Z") { undo(); return; }
    if (busy || G.winner(state) || isCpu(state.turn)) return;
    const p = state.turn, list = G.piecesFor(settings.mode, p);
    const i = KEYS.indexOf(e.key);
    if (i >= 0 && i < list.length) { sel[p] = list[i]; refresh(); return; }
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      const d = e.key === "ArrowLeft" ? -1 : 1;
      hoverCol = hoverCol === null ? Math.floor(settings.w / 2) : Math.max(0, Math.min(settings.w - 1, hoverCol + d));
      refreshBoard();
      e.preventDefault();
    } else if (e.key === "Enter" || e.key === " ") {
      const mv = currentMove();
      if (mv) play(mv);
      e.preventDefault();
    }
  });

  initSettingsUI();
  settings = readSettings();
  newGame();
})();
