/* 表示と操作。ゲームのルールと CPU の思考はすべて logic.js（window.BlockDrop）に任せる。 */
(function () {
  "use strict";
  const G = window.BlockDrop;
  const $ = (id) => document.getElementById(id);
  const NAME = { L: "左", R: "右" };
  const KEYS = ["1", "2", "3"];
  const STORE_KEY = "blockdrop.settings.v1";
  const motion = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };
  const reduced = () => motion.matches;
  const sleep = (ms) => new Promise((res) => setTimeout(res, ms));

  let settings = null;   // { w, h, r, mode, opp, first, level }
  let state = null;      // 現在の局面（logic.js の state）
  let history = [];      // [{ state, logLen, last }]
  let logItems = [];     // 棋譜の各行 { p, html, clears }
  let last = [];         // 直前に置かれたマス
  let sel = { L: null, R: null };
  let cursorX = null;    // 次に置くブロックの左端の列（人間の手番で使う）
  let busy = false;      // アニメーション中・CPU 思考中
  let thinking = false;  // CPU 思考中
  let analyzing = false; // 形勢判断中
  let token = 0;         // リスタート・戻すで古い非同期処理を無効化する
  let resultHidden = false;

  // ================================================================ CPU エンジン
  // Web Worker（cpu-worker.js）で考える。file:// などで Worker が使えなければメインスレッドで同じ処理を動かす。
  const Engine = (() => {
    const cache = new Map();
    let worker = null, reason = "", seq = 0;
    const pending = new Map(); // id -> { msg, resolve, reject }

    function spawn() {
      worker = null;
      if (typeof Worker === "undefined") { reason = "このブラウザは Web Worker 非対応"; return status(); }
      try {
        const w = new Worker("cpu-worker.js");
        w.onmessage = (e) => {
          const p = pending.get(e.data.id);
          if (!p) return;
          pending.delete(e.data.id);
          if (e.data.ok) p.resolve(e.data.res); else p.reject(new Error(e.data.error));
        };
        w.onerror = (e) => { if (e && e.preventDefault) e.preventDefault(); fallback(location.protocol === "file:" ? "file:// で開いているため" : "Worker を起動できなかったため"); };
        worker = w;
        reason = "";
      } catch (err) {
        reason = location.protocol === "file:" ? "file:// で開いているため" : "Worker を作れなかったため";
      }
      status();
    }

    function fallback(why) {
      if (worker) worker.terminate();
      worker = null;
      reason = why;
      const list = [...pending.values()];
      pending.clear();
      for (const p of list) runMain(p.msg).then(p.resolve, p.reject);
      status();
    }

    function runMain(msg) {
      // 「考えています…」を描画してから重い処理に入る
      return new Promise((resolve, reject) => setTimeout(() => {
        try { resolve(G.handleCpuRequest(msg, cache)); } catch (e) { reject(e); }
      }, 40));
    }

    function request(msg) {
      if (!worker) return runMain(msg);
      const id = ++seq;
      return new Promise((resolve, reject) => {
        pending.set(id, { msg, resolve, reject });
        worker.postMessage({ id, msg });
      });
    }

    /** 考え中の要求を打ち切る（Worker なら作り直す。メインスレッドは token で結果を捨てる） */
    function cancel() {
      if (!worker || !pending.size) return;
      worker.terminate();
      for (const p of pending.values()) p.resolve(null);
      pending.clear();
      spawn();
    }

    function moveOpts(level) {
      if (level === "strong") return worker ? { nodeBudget: 1500000, timeMs: 1500 } : { nodeBudget: 600000, timeMs: 900 };
      if (level === "normal") return { timeMs: 300 };
      return {};
    }

    function status() {
      const el = $("engine-status");
      if (!el) return;
      el.textContent = worker ? "CPU は Web Worker で思考中（画面は固まりません）" : `CPU はメインスレッドで思考（${reason}）`;
      el.classList.toggle("main", !worker);
    }

    return { spawn, request, cancel, moveOpts, get usingWorker() { return !!worker; } };
  })();

  // ================================================================ BGM
  // game/audio/ の mp3 をループ再生する。ブラウザの自動再生制限があるので、最初のクリックかキー操作のあとで鳴らす。
  // ファイルが見つからない曲は選択肢を無効にして案内を出す。
  const Bgm = (() => {
    const TRACKS = { 1: "audio/puzzle_bgm.mp3", 2: "audio/puzzle_bgm_2.mp3", 3: "audio/puzzle_bgm_3.mp3" };
    const AUDIO_KEY = "blockdrop.audio.v1";
    const avail = {};          // 曲番号 -> true（読める）/ false（ファイルなし）/ undefined（確認中）
    let choice = "off", volume = 50, unlocked = false, audio = null;

    function load() {
      try {
        const a = JSON.parse(localStorage.getItem(AUDIO_KEY) || "null");
        if (a && (a.bgm === "off" || TRACKS[a.bgm])) choice = String(a.bgm);
        if (a && Number.isFinite(a.volume)) volume = Math.max(0, Math.min(100, a.volume));
      } catch (e) { /* 読めなければ既定値 */ }
    }
    function save() {
      try { localStorage.setItem(AUDIO_KEY, JSON.stringify({ bgm: choice, volume })); } catch (e) { /* 無視 */ }
    }

    function probe() {
      for (const k of Object.keys(TRACKS)) {
        const a = new Audio();
        a.preload = "metadata";
        a.addEventListener("loadedmetadata", () => { avail[k] = true; ui(); }, { once: true });
        a.addEventListener("error", () => { avail[k] = false; ui(); apply(); }, { once: true });
        a.src = TRACKS[k];
      }
    }

    const all = (sel) => document.querySelectorAll(sel);
    function ui() {
      for (const input of all("input[data-bgm]")) {
        const v = input.value;
        input.disabled = v !== "off" && avail[v] === false;
        input.checked = v === choice;
        const label = input.nextElementSibling;
        if (label) label.title = input.disabled ? "ファイルが見つかりません" : "";
      }
      for (const r of all("input[data-vol]")) r.value = volume;
      for (const o of all("[data-vol-out]")) o.textContent = volume;
      const missing = Object.keys(TRACKS).filter((k) => avail[k] === false);
      let text = "", warn = false;
      if (missing.length === 3) {
        text = "BGM のファイルが見つかりません。game/audio/ に puzzle_bgm.mp3・puzzle_bgm_2.mp3・puzzle_bgm_3.mp3 を置くと選べます。";
        warn = true;
      } else if (choice !== "off" && avail[choice] === false) {
        text = `BGM ${choice} のファイル（${TRACKS[choice]}）が見つかりません。`;
        warn = true;
      } else if (missing.length) {
        text = `見つからない曲は選べません：${missing.map((k) => "BGM " + k).join("・")}`;
      } else if (choice !== "off" && !unlocked) {
        text = "スタートを押すと再生が始まります（ブラウザの自動再生制限のため）。";
      } else if (choice !== "off") {
        text = "ループ再生中。";
      }
      for (const note of all("[data-bgm-note]")) {
        note.textContent = text;
        note.classList.toggle("warn", warn);
      }
    }

    function apply() {
      const want = choice !== "off" && avail[choice] !== false && unlocked;
      if (!want) { if (audio) audio.pause(); ui(); return; }
      if (!audio) { audio = new Audio(); audio.loop = true; audio.preload = "auto"; }
      if (audio.dataset.track !== choice) {
        audio.src = TRACKS[choice];
        audio.dataset.track = choice;
      }
      audio.volume = (volume / 100) ** 2;   // 耳の感覚に近づける
      if (!document.hidden) audio.play().catch(() => { /* 再生できないときは次の操作で再試行 */ unlocked = false; ui(); });
      ui();
    }

    function unlock() {
      if (unlocked) return;
      unlocked = true;
      apply();
    }

    function init() {
      load();
      probe();
      ui();
      for (const input of all("input[data-bgm]")) {
        input.addEventListener("change", (e) => { if (!e.target.checked) return; choice = e.target.value; save(); unlocked = true; apply(); });
      }
      for (const r of all("input[data-vol]")) {
        r.addEventListener("input", (e) => {
          volume = +e.target.value;
          for (const o of all("[data-vol-out]")) o.textContent = volume;
          for (const x of all("input[data-vol]")) if (x !== e.target) x.value = volume;
          if (audio) audio.volume = (volume / 100) ** 2;
        });
        r.addEventListener("change", save);
      }
      for (const ev of ["pointerdown", "keydown"]) window.addEventListener(ev, unlock, { capture: true });
      document.addEventListener("visibilitychange", () => {
        if (!audio) return;
        if (document.hidden) audio.pause(); else apply();
      });
    }

    return { init, get state() { return { choice, volume, unlocked, avail: { ...avail }, playing: !!audio && !audio.paused }; } };
  })();

  // ================================================================ 設定
  function loadSaved() {
    try { return JSON.parse(localStorage.getItem(STORE_KEY) || "null"); } catch (e) { return null; }
  }
  function save() {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(settings)); } catch (e) { /* 保存できない環境では無視 */ }
  }
  function setRadio(name, value) {
    const el = document.querySelector(`input[name=${name}][value="${value}"]`);
    if (el) el.checked = true;
  }

  const SIZE_MIN = 3, SIZE_MAX = 7;
  const radioValue = (name) => { const el = document.querySelector(`input[name=${name}]:checked`); return el ? el.value : null; };

  function setLevelUI(level) {
    for (const el of document.querySelectorAll("input[data-level]")) el.checked = el.value === level;
    const lv = G.LEVELS[level];
    for (const el of document.querySelectorAll("[data-level-desc]")) el.textContent = lv ? lv.short : "";
  }

  function applyToUI(s) {
    if (!s || typeof s !== "object") return;
    const inRange = (n) => Number.isInteger(n) && n >= SIZE_MIN && n <= SIZE_MAX;
    if (inRange(s.w)) $("opt-w").value = String(s.w);
    if (inRange(s.h)) $("opt-h").value = String(s.h);
    if (Number.isInteger(s.r) && s.r >= 0 && s.r <= 99) $("opt-r").value = String(s.r);
    if (G.MODES[s.mode]) setRadio("mode", s.mode);
    if (["human", "cpuR", "cpuL", "cpuLR"].includes(s.opp)) setRadio("opp", s.opp);
    if (s.first === "L" || s.first === "R") setRadio("first", s.first);
    if (G.LEVELS[s.level]) setLevelUI(s.level);
  }

  /** スタート画面の盤面サイズ表示（数字・プレビュー・プリセット）を更新する */
  function updateSizeUI() {
    const w = +$("opt-w").value, h = +$("opt-h").value;
    $("size-w").textContent = w;
    $("size-h").textContent = h;
    const pv = $("size-preview");
    const box = 136, gap = 3;
    const cell = Math.floor((box - gap * (Math.max(w, h) - 1)) / Math.max(w, h));
    pv.style.gridTemplateColumns = `repeat(${w}, ${cell}px)`;
    pv.style.gridAutoRows = cell + "px";
    // 見本として少しブロックを置く
    const sample = new Set(["0,0", "0,1", "0,2", "2,0", "3,0", "4,0", "3,1", "4,1"].filter((k) => { const [x, y] = k.split(",").map(Number); return x < w && y < h; }));
    pv.innerHTML = "";
    for (let y = h - 1; y >= 0; y--) for (let x = 0; x < w; x++) {
      const i = document.createElement("i");
      if (sample.has(x + "," + y)) i.className = x === 0 ? "L" : "R";
      pv.appendChild(i);
    }
    for (const b of document.querySelectorAll("[data-preset]")) b.classList.toggle("on", b.dataset.preset === `${w}x${h}`);
    for (const b of document.querySelectorAll("[data-step]")) {
      const k = b.dataset.step, d = +b.dataset.d;
      const v = k === "r" ? +$("opt-r").value : +$("opt-" + k).value;
      const min = k === "r" ? 0 : SIZE_MIN, max = k === "r" ? 99 : SIZE_MAX;
      b.disabled = d < 0 ? v <= min : v >= max;
    }
    const opp = radioValue("opp");
    for (const el of document.querySelectorAll(".start .segmented")) el.classList.toggle("off", opp === "human");
  }

  function initSettingsUI() {
    applyToUI(loadSaved());
    if (!document.querySelector("input[data-level]:checked")) setLevelUI("strong");
    setLevelUI(radioValue("level") || "strong");
    for (const b of document.querySelectorAll("[data-step]")) {
      b.addEventListener("click", () => {
        const k = b.dataset.step, d = +b.dataset.d;
        const el = $("opt-" + k);
        const min = k === "r" ? 0 : SIZE_MIN, max = k === "r" ? 99 : SIZE_MAX;
        el.value = String(Math.max(min, Math.min(max, (parseInt(el.value, 10) || 0) + d)));
        updateSizeUI();
      });
    }
    for (const b of document.querySelectorAll("[data-preset]")) {
      b.addEventListener("click", () => {
        const [w, h] = b.dataset.preset.split("x");
        $("opt-w").value = w;
        $("opt-h").value = h;
        updateSizeUI();
      });
    }
    $("opt-r").addEventListener("input", updateSizeUI);
    for (const el of document.querySelectorAll("input[name=opp]")) el.addEventListener("change", updateSizeUI);
    updateSizeUI();

    $("btn-start").onclick = startGame;
    $("btn-home").onclick = showStart;
    $("rb-home").onclick = showStart;
    $("btn-restart").onclick = () => newGame();
    $("btn-undo").onclick = undo;
    $("btn-hint").onclick = () => { closeMenu(); hint(); };
    $("btn-menu").onclick = () => (menuOpen() ? closeMenu() : openMenu());
    $("btn-menu-close").onclick = closeMenu;
    $("scrim").onclick = closeMenu;
    $("rb-again").onclick = () => newGame();
    $("rb-undo").onclick = undo;
    $("rb-view").onclick = () => { resultHidden = true; refresh(); };
    $("message").addEventListener("click", (e) => {
      if (e.target.closest("[data-show-result]")) { resultHidden = false; refresh(); }
    });
    for (const el of document.querySelectorAll("input[data-level]")) el.addEventListener("change", onLevelChange);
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
      mode: radioValue("mode"),
      opp: radioValue("opp"),
      first: radioValue("first"),
      level: radioValue("level") || "strong",
    };
  }

  // ================================================================ 画面の切り替え
  const onGame = () => !$("game").hidden;

  function startGame() {
    settings = readSettings();
    save();
    $("start").hidden = true;
    $("game").hidden = false;
    document.body.classList.replace("on-start", "on-game");
    newGame();
  }

  function showStart() {
    token++;
    Engine.cancel();
    busy = false;
    thinking = false;
    closeMenu();
    applyToUI(settings);
    updateSizeUI();
    $("game").hidden = true;
    $("start").hidden = false;
    document.body.classList.replace("on-game", "on-start");
    window.scrollTo(0, 0);
    $("btn-start").focus();
  }

  const menuOpen = () => !$("menu").hidden;
  function openMenu() {
    $("menu-game").textContent = `${settings.w}×${settings.h}・${G.MODES[settings.mode].name}・r=${settings.r}・${{ human: "2人対戦", cpuR: "CPU が右", cpuL: "CPU が左", cpuLR: "CPU 同士" }[settings.opp]}`;
    $("menu").hidden = false;
    $("scrim").hidden = false;
    $("btn-menu").setAttribute("aria-expanded", "true");
    $("btn-menu-close").focus();
    renderLog();
  }
  function closeMenu() {
    if ($("menu").hidden) return;
    $("menu").hidden = true;
    $("scrim").hidden = true;
    $("btn-menu").setAttribute("aria-expanded", "false");
  }

  /** 強さはゲーム中でも変えられる。考え中なら新しい強さで考え直す。 */
  function onLevelChange(e) {
    if (!e.target.checked) return;
    setLevelUI(e.target.value);
    if (!settings) return;
    settings.level = e.target.value;
    if (!onGame()) return;
    save();
    updateLevelUI();
    updateStatus();
    if (thinking) {
      token++;
      Engine.cancel();
      thinking = false;
      busy = false;
      maybeCpu();
    } else if (isCpu(state.turn) || settings.opp !== "human") {
      setMessage(`CPU の強さを「${G.LEVELS[settings.level].name}」にしました。`);
    }
  }

  function updateLevelUI() {
    setLevelUI(settings.level);
    const off = settings.opp === "human";
    for (const el of document.querySelectorAll(".menu .segmented")) el.classList.toggle("off", off);
    for (const el of document.querySelectorAll(".menu [data-level-desc]")) el.textContent = off ? "2人対戦では使いません" : G.LEVELS[settings.level].short;
  }

  const isCpu = (p) =>
    settings.opp === "cpuLR" || (settings.opp === "cpuR" && p === "R") || (settings.opp === "cpuL" && p === "L");
  const levelName = () => G.LEVELS[settings.level].name;

  // ================================================================ 対局の流れ
  function newGame() {
    token++;
    Engine.cancel();
    busy = false;
    thinking = false;
    analyzing = false;
    resultHidden = false;
    state = G.createGame({ width: settings.w, height: settings.h, r: settings.r, mode: settings.mode, first: settings.first });
    history = [];
    logItems = [];
    last = [];
    cursorX = null;
    sel = { L: G.piecesFor(settings.mode, "L")[0], R: G.piecesFor(settings.mode, "R")[0] };
    $("fx").innerHTML = "";
    buildBoard();
    buildPieces();
    updateLevelUI();
    setMessage(`${settings.w}×${settings.h}・${G.MODES[settings.mode].name}・r=${settings.r} で開始。${NAME[settings.first]}が先手です。`);
    refresh();
    maybeCpu();
  }

  /** 消去前の盤面 before → 詰めたあとの盤面 after で、残ったマスが何段落ちるか [x, 新しい y, 段数] */
  function settleMoves(before, cleared, after) {
    const gone = new Set(cleared.map(([x, y]) => x + "," + y));
    const out = [];
    for (let x = 0; x < before.w; x++) {
      let k = 0;
      for (let y = 0; y < before.h; y++) {
        if (!before.owner[x][y] || gone.has(x + "," + y)) continue;
        if (y > k && after.owner[x][k]) out.push([x, k, y - k]);
        k++;
      }
    }
    return out;
  }

  const dropDuration = (rows) => Math.round(170 + 75 * Math.sqrt(rows));

  async function play(move) {
    if (busy || G.winner(state) || !G.isLegal(state, move)) return;
    const my = ++token;
    busy = true;
    const anim = !reduced();
    const mover = state.turn;
    const base = G.landingRow(state.cols, state.h, move.piece, move.x);
    history.push({ state, logLen: logItems.length, last });
    const res = G.applyMove(state, move);
    addLog(mover, move, res);
    updateStatus(true);
    showFloater(null);

    // 落下
    const fall = state.h - base;
    const firstBoard = res.clears.length ? res.clears[0].before : res.state;
    renderBoard(firstBoard, { drop: res.placed, fall, dur: dropDuration(fall), last: res.placed });
    await sleep(anim ? dropDuration(fall) * 0.74 : 60);
    if (my !== token) return;
    if (anim) dust(res.placed);
    await sleep(anim ? 140 : 60);

    // 連鎖の各段：消去 → 残りが落ちる
    for (let i = 0; i < res.clears.length; i++) {
      if (my !== token) return;
      const c = res.clears[i];
      const n = res.clears.length;
      setMessage(`<b>消去！</b>${n > 1 ? `（連鎖 ${i + 1}/${n}）` : ""} 残り ${c.before.r - 1} 回`);
      renderBoard(c.before, { clearing: c.cells });
      bumpBudget(c.before.r - 1);
      if (anim) burst(c.cells, c.before, i, n);
      await sleep(anim ? 480 : 420);
      if (my !== token) return;
      const next = i + 1 < n ? res.clears[i + 1].before : res.state;
      const moves = settleMoves(c.before, c.cells, next);
      const maxFall = moves.reduce((m, s) => Math.max(m, s[2]), 0);
      renderBoard(next, { settle: moves });
      await sleep(anim && maxFall ? dropDuration(maxFall) + 60 : 120);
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
    Engine.cancel();
    busy = false;
    thinking = false;
    resultHidden = false;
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
    $("fx").innerHTML = "";
    setMessage("1手戻しました。");
    refresh();
    maybeCpu();
  }

  const plain = (s) => ({ w: s.w, h: s.h, mode: s.mode, r: s.r, turn: s.turn, cols: s.cols.slice() });

  function describeHow(res) {
    if (res.level === "weak") return "よわい：直感で";
    if (res.level === "normal") {
      if (res.mistake) return "ふつう：うっかり";
      return res.exact ? "ふつう：勝ちを見つけました" : `ふつう：${res.depth}手先まで読みました`;
    }
    if (res.exact) return res.winning ? "つよい：完全読みで CPU 必勝" : "つよい：完全読みで CPU 不利（粘ります）";
    return `つよい：深さ ${res.depth} まで読みました`;
  }

  function maybeCpu() {
    if (G.winner(state) || !isCpu(state.turn)) return;
    const my = token;
    busy = true;
    thinking = true;
    updateStatus();
    refreshBoard();
    const level = settings.level;
    setMessage(`CPU（${NAME[state.turn]}・${G.LEVELS[level].name}）が考えています…`);
    const t0 = performance.now();
    const minDelay = settings.opp === "cpuLR" ? 600 : 420;
    Engine.request({ type: "move", state: plain(state), level, opts: Engine.moveOpts(level) })
      .then(async (res) => {
        if (my !== token || !res) return;
        const wait = minDelay - (performance.now() - t0);
        if (wait > 0) await sleep(wait);
        if (my !== token) return;
        thinking = false;
        updateStatus();
        if (!reduced()) {
          showFloater(res.move, true, state.turn, true);
          await sleep(320);
          if (my !== token) return;
        }
        busy = false;
        const how = describeHow(res);
        await play(res.move);
        if (!G.winner(state) && !isCpu(state.turn) && !busy) setMessage(`CPU は ${describe(res.move)}（${how}）`);
      })
      .catch((err) => {
        if (my !== token) return;
        thinking = false;
        busy = false;
        console.error(err);
        setMessage("CPU の思考でエラーが起きました：" + escapeHtml(err.message));
        updateStatus();
      });
  }

  function hint() {
    if (busy || analyzing) return;
    if (G.winner(state)) { setMessage("対局は終わっています。"); return; }
    const my = token;
    const snap = state;
    analyzing = true;
    updateStatus();
    setMessage("完全読みで形勢を調べています…");
    Engine.request({ type: "analyze", state: plain(snap), budget: 3000000 }).then((out) => {
      analyzing = false;
      updateStatus();
      if (my !== token || !out || state !== snap) return;
      if (out.result === null) { setMessage("この局面は大きすぎて読み切れませんでした。"); return; }
      const p = snap.turn, winnerName = out.result ? NAME[p] : NAME[G.other(p)];
      let msg = `完全読み：手番の${NAME[p]}が<b>${out.result ? "必勝" : "必敗"}</b>（${winnerName}の勝ち）。`;
      if (out.result) msg += ` 勝ち手：${out.good.map(describe).join("、")}`;
      setMessage(msg);
    }).catch((err) => {
      analyzing = false;
      updateStatus();
      setMessage("形勢判断でエラーが起きました：" + escapeHtml(err.message));
    });
  }

  // ================================================================ 盤面
  function cellSize() {
    const arena = $("arena");
    const W = arena.clientWidth, H = arena.clientHeight;
    const n = Math.max(settings.w, settings.h);
    const gap = n >= 7 || W < 420 ? 4 : 5;
    const pad = W < 420 ? 8 : 12;
    const byW = (W - 2 * pad - gap * (settings.w - 1) - 8) / settings.w;
    // 高さ方向は、盤の上に浮かぶブロックの領域（約 1.25 マス + 余白）も入れる
    const byH = (H - 2 * pad - gap * (settings.h - 1) - 30) / (settings.h + 1.25);
    return { size: Math.floor(Math.max(24, Math.min(120, byW, byH))), gap, pad };
  }

  function layoutBoard() {
    if (!settings) return;
    const { size, gap, pad } = cellSize();
    const root = document.documentElement.style;
    root.setProperty("--cell", size + "px");
    root.setProperty("--gap", gap + "px");
    root.setProperty("--pad", pad + "px");
    // 浮かぶブロックは盤のマスの約半分の大きさ。縦 3 マス分が入る高さを盤の上に空ける
    const fcell = Math.max(10, Math.round(size * 0.38));
    root.setProperty("--fcell", fcell + "px");
    root.setProperty("--spawn-h", Math.round(3 * fcell + 2 * gap * 0.6 + 20) + "px");
    $("board").style.gridTemplateColumns = `repeat(${settings.w}, var(--cell))`;
    refreshBoard();
  }

  function buildBoard() {
    const b = $("board");
    b.innerHTML = "";
    for (let y = settings.h - 1; y >= 0; y--) {
      for (let x = 0; x < settings.w; x++) {
        const c = document.createElement("div");
        c.className = "cell";
        c.dataset.x = x;
        c.dataset.y = y;
        c.setAttribute("role", "gridcell");
        b.appendChild(c);
      }
    }
    layoutBoard();
    const colOf = (e) => {
      const c = e.target.closest(".cell");
      return c ? +c.dataset.x : null;
    };
    b.onpointermove = (e) => {
      if (e.pointerType !== "mouse" || !acceptsInput()) return;
      const col = colOf(e);
      if (col === null) return;
      const x = leftFromColumn(col);
      if (x !== cursorX) { cursorX = x; refreshBoard(); }
    };
    b.onpointerup = (e) => {
      if (!acceptsInput()) return;
      const col = colOf(e);
      if (col === null) return;
      const x = leftFromColumn(col);
      // タッチ・ペンは1回目で位置を決め、同じ位置をもう1回で落とす
      if (e.pointerType !== "mouse" && x !== cursorX) { cursorX = x; refreshBoard(); return; }
      cursorX = x;
      const mv = currentMove();
      if (mv) play(mv);
    };
  }

  /** 人間が操作できる状態か（CPU の手番・アニメーション中・決着後は受け付けない） */
  const acceptsInput = () => !!state && onGame() && !menuOpen() && !busy && !G.winner(state) && !isCpu(state.turn);

  const pieceWidth = () => G.PIECES[sel[state.turn]].w;
  const clampX = (x) => Math.max(0, Math.min(settings.w - pieceWidth(), x));
  /** マウスの列を中心にブロックを置くときの左端 */
  const leftFromColumn = (col) => clampX(col - Math.floor((pieceWidth() - 1) / 2));

    function cellEl(x, y) {
    return $("board").children[(settings.h - 1 - y) * settings.w + x];
  }

  /** 今の位置で落とす着手。位置が未定なら中央に置く */
  function currentMove() {
    if (cursorX === null) cursorX = Math.floor((settings.w - pieceWidth()) / 2);
    cursorX = clampX(cursorX);
    return { piece: sel[state.turn], x: cursorX };
  }

  function renderBoard(st, opts = {}) {
    const anim = !reduced();
    for (let x = 0; x < st.w; x++) {
      for (let y = 0; y < st.h; y++) {
        const el = cellEl(x, y);
        const o = st.owner[x][y];
        el.className = "cell" + (o ? " " + o : "");
        el.style.removeProperty("--fall");
        el.style.removeProperty("--dur");
      }
    }
    for (const [x, y] of opts.last || []) cellEl(x, y).classList.add("last");
    if (anim) {
      for (const [x, y] of opts.drop || []) {
        const el = cellEl(x, y);
        el.style.setProperty("--fall", opts.fall);
        el.style.setProperty("--dur", opts.dur + "ms");
        void el.offsetWidth;
        el.classList.add("drop");
      }
      for (const [x, y, f] of opts.settle || []) {
        const el = cellEl(x, y);
        el.style.setProperty("--fall", f);
        el.style.setProperty("--dur", dropDuration(f) + "ms");
        void el.offsetWidth;
        el.classList.add("settle");
      }
    }
    for (const [x, y] of opts.clearing || []) cellEl(x, y).classList.add("clearing");
    if (opts.ghost) {
      for (const [x, y] of opts.ghost.cells) cellEl(x, y).classList.add("ghost", opts.ghost.owner);
    }
    if (opts.badCols) {
      for (const x of opts.badCols) for (let y = 0; y < st.h; y++) if (!st.owner[x][y]) cellEl(x, y).classList.add("ghost-bad");
    }
    for (const x of opts.hoverCols || []) for (let y = 0; y < st.h; y++) cellEl(x, y).classList.add("colhl");
  }

  let floaterKey = "";
  /** 盤の上に「次に置くブロック」を浮かせて表示する。mv = null で隠す */
  function showFloater(mv, ok, owner, cpu) {
    const f = $("floater");
    if (!mv) { f.classList.remove("show"); return; }
    const pc = G.PIECES[mv.piece];
    const key = mv.piece + owner;
    if (key !== floaterKey) {
      const box = $("floater-piece");
      box.innerHTML = "";
      box.style.gridTemplateColumns = `repeat(${pc.w}, var(--fcell))`;
      for (let k = 0; k < pc.w * pc.h; k++) box.appendChild(document.createElement("i"));
      floaterKey = key;
    }
    const wrap = $("board-wrap").getBoundingClientRect();
    const a = cellEl(mv.x, settings.h - 1).getBoundingClientRect();
    const b = cellEl(mv.x + pc.w - 1, settings.h - 1).getBoundingClientRect();
    f.style.width = (b.right - a.left) + "px";
    f.style.transform = `translateX(${a.left - wrap.left}px)`;
    f.classList.toggle("bad", !ok);
    f.classList.toggle("cpu", !!cpu);
    f.classList.remove("L", "R");
    f.classList.add(owner, "show");
  }

  function refreshBoard() {
    if (busy && !thinking) return;
    const opts = { last };
    const human = acceptsInput();
    $("board").classList.toggle("idle", !human);
    if (human) {
      // 今の位置で落としたときに止まる場所をゴーストで示す。置けない列は赤くする
      const mv = currentMove();
      const pw = G.PIECES[mv.piece].w;
      opts.hoverCols = Array.from({ length: pw }, (_, i) => mv.x + i);
      const cells = G.previewCells(state, mv);
      if (cells) opts.ghost = { cells, owner: state.turn };
      else opts.badCols = opts.hoverCols;
      renderBoard(state, opts);
      showFloater(mv, !!cells, state.turn);
    } else {
      renderBoard(state, opts);
      showFloater(null);
    }
  }

  // ================================================================ エフェクト
  function centerOf(x, y) {
    const fx = $("fx").getBoundingClientRect();
    const r = cellEl(x, y).getBoundingClientRect();
    return [r.left + r.width / 2 - fx.left, r.top + r.height / 2 - fx.top, r.width];
  }

  function spawn(cls, left, top, style) {
    const el = document.createElement("span");
    el.className = cls;
    el.style.left = left + "px";
    el.style.top = top + "px";
    for (const k in style) el.style.setProperty(k, style[k]);
    $("fx").appendChild(el);
    setTimeout(() => el.remove(), 1000);
    return el;
  }

  const colorOf = (o) => (o === "R" ? "var(--R-hi)" : o === "L" ? "var(--L-hi)" : "#fff");

  function burst(cells, board, i, n) {
    for (const [x, y] of cells) {
      const [cx, cy, size] = centerOf(x, y);
      spawn("ring", cx, cy, {});
      for (let k = 0; k < 7; k++) {
        const ang = Math.random() * Math.PI * 2, dist = size * (0.6 + Math.random() * 1.1);
        spawn("spark", cx, cy, {
          "--dx": Math.cos(ang) * dist + "px",
          "--dy": Math.sin(ang) * dist - size * 0.3 + "px",
          "--rot": Math.round(Math.random() * 720 - 360) + "deg",
          background: k % 3 === 0 ? "#fff6cf" : colorOf(board.owner[x][y]),
        });
      }
    }
    const pop = document.createElement("div");
    pop.className = "popup";
    pop.innerHTML = n > 1 ? `連鎖 ${i + 1}<small>CHAIN</small>` : `消去！<small>CLEAR</small>`;
    $("fx").appendChild(pop);
    setTimeout(() => pop.remove(), 950);
  }

  function dust(cells) {
    const minY = Math.min(...cells.map((c) => c[1]));
    for (const [x, y] of cells) {
      if (y !== minY) continue;
      const [cx, cy, size] = centerOf(x, y);
      for (const d of [-1, 1]) {
        spawn("dust", cx + d * size * 0.3, cy + size * 0.48, { "--dx": d * size * 0.45 + "px", "--dy": -size * 0.12 + "px", "--rot": "0deg" });
      }
    }
  }

  function bumpBudget(n) {
    const el = $("budget");
    el.textContent = n;
    el.classList.remove("bump");
    void el.offsetWidth;
    el.classList.add("bump");
  }

  function confetti(winner) {
    const box = $("confetti");
    box.innerHTML = "";
    if (reduced()) return;
    const colors = winner === "L" ? ["var(--L)", "var(--L-hi)", "#fff", "#ffd86b"] : ["var(--R)", "var(--R-hi)", "#fff", "#ffd86b"];
    for (let k = 0; k < 46; k++) {
      const i = document.createElement("i");
      i.style.left = Math.random() * 100 + "%";
      i.style.background = colors[k % colors.length];
      i.style.setProperty("--dx", Math.round(Math.random() * 120 - 60) + "px");
      i.style.setProperty("--rot", Math.round(Math.random() * 900 - 450) + "deg");
      i.style.setProperty("--d", (Math.random() * 0.5).toFixed(2) + "s");
      i.style.setProperty("--t", (1.4 + Math.random() * 1.2).toFixed(2) + "s");
      box.appendChild(i);
    }
  }

  // ================================================================ パネル
  function buildPieces() {
    for (const p of ["L", "R"]) {
      const box = $("pieces-" + p);
      box.innerHTML = "";
      G.piecesFor(settings.mode, p).forEach((id, i) => {
        const pc = G.PIECES[id];
        const btn = document.createElement("button");
        btn.className = "piece-btn";
        btn.dataset.piece = id;
        btn.title = `${pc.name}（キー ${KEYS[i]}）`;
        btn.setAttribute("aria-label", pc.name);
        const mini = document.createElement("div");
        mini.className = "mini";
        mini.style.gridTemplateColumns = `repeat(${pc.w}, auto)`;
        for (let k = 0; k < pc.w * pc.h; k++) mini.appendChild(document.createElement("i"));
        const label = document.createElement("span");
        label.className = "lbl";
        label.textContent = pc.name;
        const key = document.createElement("span");
        key.className = "key";
        key.textContent = KEYS[i];
        btn.append(mini, label, key);
        btn.onclick = () => { if (state.turn === p) { sel[p] = id; refresh(); } };
        box.appendChild(btn);
      });
    }
  }

  function whoLabel(p) {
    if (isCpu(p)) return `CPU・${levelName()}`;
    return settings.opp === "human" ? "人間" : "あなた";
  }

  function updateStatus(moving = false) {
    const over = G.winner(state);
    const t = $("turn");
    const turnColor = over && !moving ? over : state.turn;
    document.documentElement.style.setProperty("--turn", `var(--${turnColor})`);
    if (over && !moving) {
      t.innerHTML = `${NAME[over]}の勝ち`;
      t.className = "turn " + over;
    } else {
      const p = state.turn;
      const sub = isCpu(p)
        ? (thinking ? `<small>CPU 思考中</small><span class="dots"><i></i><i></i><i></i></span>` : "<small>CPU</small>")
        : `<small>${settings.opp === "human" ? "" : "あなた"}</small>`;
      t.innerHTML = `${NAME[p]}の番 ${sub}`;
      t.className = "turn " + p;
    }
    if (!moving) $("budget").textContent = state.r;
    for (const p of ["L", "R"]) {
      $("player-" + p).classList.toggle("active", !over && state.turn === p);
      $("who-" + p).textContent = whoLabel(p);
      for (const btn of $("pieces-" + p).children) {
        btn.classList.toggle("selected", sel[p] === btn.dataset.piece);
        btn.disabled = !!over || state.turn !== p || isCpu(p) || busy;
      }
    }
    $("btn-undo").disabled = !history.length;
    $("rb-undo").disabled = !history.length;
    $("btn-hint").disabled = busy || analyzing || !!over;
  }

  function refresh() {
    updateStatus();
    refreshBoard();
    renderLog();
    const over = G.winner(state);
    const ov = $("result");
    if (over && !resultHidden) {
      const wasHidden = ov.classList.contains("hidden");
      const loser = state.turn;
      const vsCpu = settings.opp === "cpuR" || settings.opp === "cpuL";
      let title = `${NAME[over]}の勝ち！`, kicker = "対局終了";
      if (vsCpu) {
        title = isCpu(over) ? "CPU の勝ち" : "あなたの勝ち！";
        kicker = `${NAME[over]}の勝ち・CPU（${levelName()}）${isCpu(over) ? "に負けました" : "に勝ちました"}`;
      } else if (settings.opp === "cpuLR") kicker = `CPU 同士（${levelName()}）`;
      $("result-kicker").textContent = kicker;
      $("result-title").textContent = title;
      $("result-sub").textContent = `${NAME[loser]}は置ける手がありません。`;
      $("rs-moves").textContent = logItems.length;
      $("rs-clears").textContent = logItems.reduce((s, it) => s + it.clears, 0);
      $("rs-r").textContent = state.r;
      ov.className = "result " + over;
      // 紙吹雪は人間が勝ったとき（と2人対戦・観戦）だけ
      if (wasHidden) {
        if (vsCpu && isCpu(over)) $("confetti").innerHTML = "";
        else confetti(over);
      }
    } else {
      ov.classList.add("hidden");
      $("confetti").innerHTML = "";
      if (over) setMessage(`${NAME[over]}の勝ちです。<button class="link" data-show-result>結果を見る</button>`);
    }
  }

  function setMessage(html) { $("message").innerHTML = html; }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  }

  function describe(mv) {
    const pc = G.PIECES[mv.piece];
    const cols = pc.w === 1 ? `${mv.x + 1}列` : `${mv.x + 1}〜${mv.x + pc.w}列`;
    return `${pc.name}を${cols}`;
  }

  function addLog(p, mv, res) {
    let html = `<span class="who-tag">${NAME[p]}</span> ${describe(mv)}`;
    const n = res.clears.length;
    if (n) html += ` <span class="clr">消去${n > 1 ? "×" + n : ""} r→${res.state.r}</span>`;
    logItems.push({ p, html, clears: n });
  }

  function renderLog() {
    const ol = $("log");
    ol.innerHTML = logItems.map((it, i) => `<li class="${it.p}"><span class="n">${i + 1}</span><span class="t">${it.html}</span></li>`).join("");
    ol.scrollTop = ol.scrollHeight;
    $("log-empty").hidden = logItems.length > 0;
  }

  // ================================================================ キーボード
  document.addEventListener("keydown", (e) => {
    const tgt = e.target instanceof Element ? e.target : null;
    if (tgt && tgt.matches("input, select, textarea")) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const k = e.key;
    if (!onGame()) {
      if (k === "Enter" && !(tgt && tgt.matches("button, a"))) { e.preventDefault(); startGame(); }
      return;
    }
    if (k === "Escape") { e.preventDefault(); if (menuOpen()) closeMenu(); else openMenu(); return; }
    if (menuOpen()) return;
    if (k === "Backspace") { undo(); e.preventDefault(); return; }
    const handled = ["ArrowLeft", "ArrowRight", "ArrowDown", "ArrowUp", "Enter", " ", "z", "Z", "x", "X", ...KEYS];
    if (!handled.includes(k)) return;
    if ((k === "Enter" || k === " ") && tgt && tgt.matches("button, a")) return;
    e.preventDefault();
    if (!acceptsInput()) return; // CPU の手番やアニメーション中は受け付けない
    const p = state.turn, list = G.piecesFor(settings.mode, p);
    const select = (id) => { sel[p] = id; currentMove(); refresh(); };
    const i = KEYS.indexOf(k);
    if (i >= 0) { if (i < list.length) select(list[i]); return; }
    if (k === "ArrowUp" || k === "x" || k === "X" || k === "z" || k === "Z") {
      const d = k === "z" || k === "Z" ? -1 : 1;
      select(list[(list.indexOf(sel[p]) + d + list.length) % list.length]);
    } else if (k === "ArrowLeft" || k === "ArrowRight") {
      const mv = currentMove();
      cursorX = clampX(mv.x + (k === "ArrowLeft" ? -1 : 1));
      refreshBoard();
    } else {
      play(currentMove());
    }
  });

  let resizeTimer = 0;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => { if (onGame()) layoutBoard(); }, 80);
  });

  Engine.spawn();
  Bgm.init();
  initSettingsUI();
  settings = readSettings();
  // 最初はスタート画面。ゲーム画面は「スタート」で作る

  // 動作確認用（コンソールから状態を見るため）
  window.BlockDropApp = { get state() { return state; }, get settings() { return settings; }, engine: Engine, bgm: Bgm, play, startGame, showStart };
})();
