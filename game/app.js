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
  let inflight = null;   // アニメーション中の着手（途中でスタート画面に戻ったら確定させる）
  let cutinActive = false;

  // ================================================================ CPU エンジン
  // Web Worker で考える。http(s) では cpu-worker.js、file:// では logic.js から組み立てた Blob URL の Worker を使い、
  // どちらも使えなければメインスレッドで同じ処理を動かす。
  // CPU の手（Engine）とヒント（HintEngine）は別々の Worker で動かし、互いに待たせない。
  function makeEngine(statusId) {
    const cache = new Map();
    let worker = null, reason = "", seq = 0;
    const pending = new Map(); // id -> { msg, resolve, reject }

    // Worker の作り方は2通り：
    //  "file" … cpu-worker.js を読む（http(s) で配信しているとき）
    //  "blob" … logic.js の factory のソースから Blob URL の Worker を組み立てる
    //           （file:// では cpu-worker.js を Worker として読めないため）
    let kind = "";
    function blobWorkerUrl() {
      const src = [
        '"use strict";',
        "self.BlockDrop = (" + G.factory.toString() + ")();",
        "const cache = new Map();",
        "self.onmessage = (e) => {",
        "  const { id, msg } = e.data;",
        "  try { self.postMessage({ id, ok: true, res: self.BlockDrop.handleCpuRequest(msg, cache) }); }",
        "  catch (err) { self.postMessage({ id, ok: false, error: String((err && err.stack) || err) }); }",
        "};",
      ].join("\n");
      return URL.createObjectURL(new Blob([src], { type: "text/javascript" }));
    }

    function spawn(prefer) {
      worker = null;
      kind = "";
      if (typeof Worker === "undefined") { reason = "このブラウザは Web Worker 非対応"; return status(); }
      const order = prefer ? [prefer] : (location.protocol === "file:" ? ["blob"] : ["file", "blob"]);
      for (const k of order) {
        try {
          const w = k === "file" ? new Worker("cpu-worker.js") : new Worker(blobWorkerUrl());
          w.onmessage = (e) => {
            const p = pending.get(e.data.id);
            if (!p) return;
            pending.delete(e.data.id);
            if (e.data.ok) p.resolve(e.data.res); else p.reject(new Error(e.data.error));
          };
          w.onerror = (e) => {
            if (e && e.preventDefault) e.preventDefault();
            if (worker !== w) return;
            // cpu-worker.js が読めなければ Blob 版を試し、それも駄目ならメインスレッドへ
            if (k === "file") retry("blob"); else fallback("Worker を起動できなかったため");
          };
          worker = w;
          kind = k;
          reason = "";
          break;
        } catch (err) {
          reason = "Worker を作れなかったため";
        }
      }
      status();
    }

    /** 今の Worker を捨てて別の作り方で作り直し、待っている要求を送り直す */
    function retry(k) {
      if (worker) worker.terminate();
      spawn(k);
      if (!worker) return fallback(reason || "Worker を作れなかったため");
      for (const [id, p] of pending) worker.postMessage({ id, msg: p.msg });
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
      const el = statusId && $(statusId);
      if (!el) return;
      el.textContent = worker
        ? `CPU は Web Worker で思考中（画面は固まりません${kind === "blob" ? "・Blob 版" : ""}）`
        : `CPU はメインスレッドで思考（${reason}）`;
      el.classList.toggle("main", !worker);
    }

    /** ヒントの解析予算。メインスレッドでは画面が固まらないよう小さくする */
    function hintOpts() {
      return worker ? { nodeBudget: 400000, timeMs: 400 } : { nodeBudget: 60000, timeMs: 120 };
    }

    return { spawn, request, cancel, moveOpts, hintOpts, get usingWorker() { return !!worker; } };
  }
  const Engine = makeEngine("engine-status");
  const HintEngine = makeEngine(null);

  // ================================================================ BGM
  // game/audio/ の mp3 をループ再生する。ブラウザの自動再生制限があるので、最初のクリックかキー操作のあとで鳴らす。
  // ファイルが見つからない曲は選択肢を無効にして案内を出す。
  const Bgm = (() => {
    const TRACKS = { 1: "audio/puzzle_bgm.mp3", 2: "audio/puzzle_bgm_2.mp3", 3: "audio/puzzle_bgm_3.mp3" };
    const AUDIO_KEY = "blockdrop.audio.v1";
    const avail = {};          // 曲番号 -> true（読める）/ false（ファイルなし）/ undefined（確認中）
    let choice = "off", volume = 50, unlocked = false, audio = null, onChange = null;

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
        input.addEventListener("change", (e) => { if (!e.target.checked) return; choice = e.target.value; save(); unlocked = true; apply(); if (onChange) onChange(); });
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

    return { init, set onChange(fn) { onChange = fn; }, get choice() { return choice; }, get state() { return { choice, volume, unlocked, avail: { ...avail }, playing: !!audio && !audio.paused }; } };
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
    // 見本の枠の実際の大きさ（狭い画面では小さくなる）から、内側の余白 6px×2 を引いて升目を決める
    const box = (pv.clientWidth || 150) - 12, gap = 2;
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
    $("btn-resume").onclick = resumeGame;
    const startEl = $("start");
    for (const ev of ["click", "change", "input"]) startEl.addEventListener(ev, () => requestAnimationFrame(updatePending));
    $("btn-hintmode").onclick = () => setHintMode(!hintOn);
    $("opt-hint").addEventListener("change", (e) => setHintMode(e.target.checked));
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

  function readSettings(peek = false) {
    let r = parseInt($("opt-r").value, 10);
    if (!Number.isFinite(r) || r < 0) r = 0;
    if (r > 99) r = 99;
    if (!peek) $("opt-r").value = r;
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

  // ================================================================ 設定の表示（プレイ中の確認・未適用の変更）
  const OPP_NAME = { human: "2人対戦", cpuR: "CPU が右", cpuL: "CPU が左", cpuLR: "CPU 同士" };
  const BGM_NAME = (c) => (c === "off" ? "オフ" : "BGM " + c);

  /** 設定の各項目を「ラベル・値」の並びにする（ゲーム画面の設定バーとスタート画面の両方で使う） */
  function configItems(s) {
    return [
      ["size", "盤面", `${s.w}×${s.h}`],
      ["r", "消去予算", `r=${s.r}`],
      ["mode", "ルール", G.MODES[s.mode].name],
      ["opp", "対戦", OPP_NAME[s.opp]],
      ["first", "先手", NAME[s.first]],
      ["level", "CPU", s.opp === "human" ? "なし" : G.LEVELS[s.level].name],
      ["bgm", "BGM", BGM_NAME(Bgm.choice)],
    ];
  }
  const chipsHtml = (items) => items.map(([k, label, v]) =>
    `<span class="cfg" data-k="${k}"><small>${label}</small>${escapeHtml(v)}</span>`).join("");

  /** ゲーム画面：盤の下に今のゲームの設定を常に表示する */
  function updateConfigBar() {
    if (!settings) return;
    const items = configItems(settings);
    items.push(["hint", "ヒント", hintOn ? "オン" : "オフ"]);
    $("config-bar").innerHTML = chipsHtml(items);
    $("config-bar").setAttribute("aria-label", "このゲームの設定：" + items.map(([, l, v]) => `${l} ${v}`).join("、"));
  }

  const gameExists = () => !!state;
  const PENDING_FIELDS = {
    size: (a, b) => a.w === b.w && a.h === b.h,
    r: (a, b) => a.r === b.r,
    mode: (a, b) => a.mode === b.mode,
    opp: (a, b) => a.opp === b.opp,
    first: (a, b) => a.first === b.first,
    level: (a, b) => a.level === b.level,
  };

  /** スタート画面：対局中のゲームがあれば、その設定と「未適用」の変更を区別して見せる */
  function updatePending() {
    const bar = $("resume-bar");
    const active = gameExists() && settings;
    bar.hidden = !active;
    $("btn-start").textContent = active ? "新しく始める" : "スタート";
    document.body.classList.toggle("has-game", !!active);
    const changed = [];
    if (active) {
      const cur = readSettings(true);
      const nowItems = Object.fromEntries(configItems(cur).map(([k, l, v]) => [k, [l, v]]));
      const oldItems = Object.fromEntries(configItems(settings).map(([k, l, v]) => [k, [l, v]]));
      for (const k of Object.keys(PENDING_FIELDS)) {
        if (!PENDING_FIELDS[k](cur, settings)) changed.push(`${oldItems[k][0]} ${oldItems[k][1]} → <b>${nowItems[k][1]}</b>`);
        for (const el of document.querySelectorAll(`[data-pending="${k}"]`)) el.hidden = PENDING_FIELDS[k](cur, settings);
      }
      $("resume-current").innerHTML = chipsHtml(configItems(settings).filter(([k]) => k !== "bgm"));
    } else {
      for (const el of document.querySelectorAll("[data-pending]")) el.hidden = true;
    }
    const note = $("pending-note");
    note.innerHTML = changed.length
      ? `<span class="pending-badge">未適用</span> ${changed.join("、")}<br><small>「新しく始める」を押すと反映されます。「ゲームに戻る」と変更は取り消されます。</small>`
      : "変更はありません。BGM と音量はすぐ反映されます。";
    note.classList.toggle("has-changes", changed.length > 0);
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
    hideCutin();
    // アニメーションの途中なら、その着手を確定させておく（「ゲームに戻る」で続きから遊べるように）
    if (inflight) { state = inflight.state; last = []; inflight = null; }
    busy = false;
    thinking = false;
    closeMenu();
    applyToUI(settings);
    updateSizeUI();
    updatePending();
    $("game").hidden = true;
    $("start").hidden = false;
    document.body.classList.replace("on-game", "on-start");
    window.scrollTo(0, 0);
    $("btn-start").focus();
  }

  /** スタート画面から、設定を変えずに今のゲームへ戻る（未適用の変更は捨てる） */
  function resumeGame() {
    if (!gameExists()) return;
    applyToUI(settings);
    updateSizeUI();
    $("start").hidden = true;
    $("game").hidden = false;
    document.body.classList.replace("on-start", "on-game");
    updateLevelUI();
    layoutBoard();
    setMessage("ゲームに戻りました。");
    refresh();
    maybeCpu();
  }

  const menuOpen = () => !$("menu").hidden;
  function openMenu() {
    $("menu-game").textContent = `${settings.w}×${settings.h}・${G.MODES[settings.mode].name}・r=${settings.r}・${OPP_NAME[settings.opp]}・先手 ${NAME[settings.first]}`;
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
    if (!settings || !onGame()) { if (!onGame()) updatePending(); return; }   // スタート画面では「新しく始める」まで未適用
    settings.level = e.target.value;
    save();
    updateConfigBar();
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
    hideCutin();
    inflight = null;
    updateConfigBar();
    buildBoard();
    buildPieces();
    updateLevelUI();
    setMessage(`${NAME[settings.first]}の先手で始めます。`);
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
    inflight = res;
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
      setMessage(`<b>消去</b>${n > 1 ? `（連鎖 ${i + 1}/${n}）` : ""} 残り ${c.before.r - 1} 回`);
      renderBoard(c.before, { clearing: c.cells });
      bumpBudget(c.before.r - 1);
      if (anim) burst(c.cells, c.before, i, n, !isCpu(mover));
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
    inflight = null;
    last = res.clears.length ? [] : res.placed;
    // 消去のカットイン：人間が消したときは画面を横切る演出（その間は入力を受け付けない）。CPU は控えめな表示だけ
    if (res.clears.length) {
      const info = { lines: res.clears.reduce((a, c) => a + c.lines, 0), chain: res.clears.length, player: mover, rAfter: res.state.r };
      if (isCpu(mover)) showCpuToast(info);
      else {
        await showCutin(info);
        if (my !== token) return;
      }
    }
    busy = false;
    if (res.clears.length) {
      const lines = res.clears.reduce((s, c) => s + c.lines, 0);
      const chain = res.clears.length > 1 ? `（${res.clears.length}連鎖）` : "";
      setMessage(`${NAME[mover]}が${lines}ライン消しました${chain}。残り消去 ${res.state.r} 回。`);
    } else setMessage("&nbsp;");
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
    hideCutin();
    inflight = null;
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
    if (res.level === "weak") return "読まずに打ちました。";
    if (res.level === "normal") {
      if (res.mistake) return "読み落としがあります。";
      return res.exact ? "勝ち筋を見つけています。" : `${res.depth}手先まで読みました。`;
    }
    if (res.exact) return res.winning ? "完全読みで CPU の必勝です。" : "完全読みで CPU の負けです。いちばん長く粘る手を選びました。";
    return `${res.depth}手先まで読みました（読み切れず）。`;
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
          showFloater(res.move, true, state.turn, true, null);
          await sleep(320);
          if (my !== token) return;
        }
        busy = false;
        const how = describeHow(res);
        await play(res.move);
        if (!G.winner(state) && !isCpu(state.turn) && !busy) setMessage(`CPU：${describe(res.move)}。${how}`);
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
  // マスの最小の大きさ。背の低い画面（スマホの横向きなど）でも盤が上下にはみ出さないよう小さめにする
  const MIN_CELL = 16;
  // 盤の上に浮かぶ「次のブロック」の大きさ。マスの k 倍（最小 min px）で、縦 3 マス分 + extra px の高さを空ける。
  // 背の低い画面（高さ 520px 以下）では、盤を大きくするため見本を小さくする。
  const shortScreen = window.matchMedia ? window.matchMedia("(max-height: 520px)") : null;
  function spawnSpec() {
    return shortScreen && shortScreen.matches ? { k: 0.28, min: 7, extra: 12 } : { k: 0.38, min: 10, extra: 20 };
  }
  function cellSize() {
    const arena = $("arena");
    const W = arena.clientWidth, H = arena.clientHeight;
    const n = Math.max(settings.w, settings.h);
    const gap = n >= 7 || W < 420 ? 4 : 5;
    const pad = W < 420 ? 8 : 12;
    const byW = (W - 2 * pad - gap * (settings.w - 1) - 8) / settings.w;
    // 高さ方向は、盤の上に浮かぶブロックの領域（3 × k マス + 余白）と盤の下（ヒント表・設定バー）も入れる
    const sp = spawnSpec();
    const under = $("under-board") ? $("under-board").offsetHeight + 6 : 0;
    const byH = (H - 2 * pad - gap * (settings.h - 1) - sp.extra - gap * 1.2 - 10 - under) / (settings.h + 3 * sp.k);
    return { size: Math.floor(Math.max(MIN_CELL, Math.min(120, byW, byH))), gap, pad };
  }

  function layoutBoard() {
    if (!settings) return;
    if (state) renderHint();   // 盤の下の高さを先に決める
    const { size, gap, pad } = cellSize();
    applyCellSize(size, gap, pad);
    // 盤の下（ヒント・設定バー）は幅によって折り返すので、はみ出したら少しずつ小さくする
    const arena = $("arena"), wrap = $("board-wrap");
    const fits = () => wrap.offsetHeight <= arena.clientHeight && wrap.offsetWidth <= arena.clientWidth;
    let cur = size;
    for (let i = 0; i < 6 && cur > MIN_CELL && !fits(); i++) {
      const over = wrap.offsetHeight - arena.clientHeight;
      cur = Math.max(MIN_CELL, cur - Math.max(1, Math.ceil(over / (settings.h + 1)) ));
      applyCellSize(cur, gap, pad);
    }
    // 見積もりが控えめすぎたときは、収まる範囲で少しずつ大きくする
    if (cur === size) {
      for (let i = 0; i < 8 && cur < 120; i++) {
        applyCellSize(cur + 1, gap, pad);
        if (!fits()) { applyCellSize(cur, gap, pad); break; }
        cur++;
      }
    }
    refreshBoard();
  }

  function applyCellSize(size, gap, pad) {
    const root = document.documentElement.style;
    root.setProperty("--cell", size + "px");
    root.setProperty("--gap", gap + "px");
    root.setProperty("--pad", pad + "px");
    const sp = spawnSpec();
    const fcell = Math.max(sp.min, Math.round(size * sp.k));
    root.setProperty("--fcell", fcell + "px");
    root.setProperty("--spawn-h", Math.round(3 * fcell + 2 * gap * 0.6 + sp.extra) + "px");
    $("board").style.gridTemplateColumns = `repeat(${settings.w}, var(--cell))`;
    $("hint-rail").style.setProperty("--w", settings.w);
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
    // ヒント表のマス：1回目でその種類・位置を選び、同じマスをもう一度押すと落とす
    $("hint-rail").onclick = (e) => {
      const b = e.target.closest(".hm");
      if (!b || !acceptsInput() || b.classList.contains("none") || b.classList.contains("wait")) return;
      const mv = { piece: b.dataset.piece, x: +b.dataset.x };
      if (sel[state.turn] === mv.piece && cursorX === mv.x) { play(mv); return; }
      sel[state.turn] = mv.piece;
      cursorX = mv.x;
      refresh();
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
        if (el.dataset.mark) delete el.dataset.mark;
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
      for (const [x, y] of opts.ghost.cells) {
        const el = cellEl(x, y);
        el.classList.add("ghost", opts.ghost.owner);
        if (opts.ghost.ev) el.classList.add("ev-" + opts.ghost.ev);
      }
      // ヒントモード：ゴーストのいちばん上のマスに、その手の評価の印を出す
      if (opts.ghost.ev) {
        const top = opts.ghost.cells.reduce((a, b) => (b[1] > a[1] || (b[1] === a[1] && b[0] < a[0]) ? b : a));
        cellEl(top[0], top[1]).dataset.mark = EV[opts.ghost.ev].mark;
      }
    }
    if (opts.badCols) {
      for (const x of opts.badCols) for (let y = 0; y < st.h; y++) if (!st.owner[x][y]) cellEl(x, y).classList.add("ghost-bad");
    }
    for (const x of opts.hoverCols || []) for (let y = 0; y < st.h; y++) cellEl(x, y).classList.add("colhl");
  }

  let floaterKey = "";
  /** 盤の上に「次に置くブロック」を浮かせて表示する。mv = null で隠す。
   *  横には「置けません」と、ヒントモードでのその手の評価だけを札で出す。 */
  function showFloater(mv, ok, owner, cpu, ev) {
    const f = $("floater");
    if (!mv) { f.classList.remove("show"); return; }
    let badge = "";
    if (!ok) badge = `<em class="ev ev-bad">置けません</em>`;
    else if (ev) badge = `<em class="ev ev-${ev}">${EV[ev].mark} ${EV[ev].name}</em>`;
    // 誰の番か・どのブロックかは上の段に出ているので、ここでは「置けない」と評価だけを出す
    $("floater-tag").innerHTML = badge;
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
    // 札は盤の中央から遠い側に出す（ブロックと重ならないように）
    f.classList.toggle("tag-left", mv.x + pc.w / 2 > settings.w / 2);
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
      const ev = moveEval(mv);
      if (cells) opts.ghost = { cells, owner: state.turn, ev };
      else opts.badCols = opts.hoverCols;
      renderBoard(state, opts);
      showFloater(mv, !!cells, state.turn, false, ev);
    } else {
      renderBoard(state, opts);
      showFloater(null);
    }
    renderHint();
  }

  // ================================================================ ヒントモード（必勝法の表示）
  // 自分の手番のとき、各列・各ブロックの手を「勝ち・負け・不明」に分けて盤の下に出す。
  // 計算は別の Web Worker（HintEngine）で logic.js の analyzeHint を動かす。結果は局面ごとにキャッシュする。
  const HINT_KEY = "blockdrop.hint.v1";
  const EV = {
    win: { mark: "○", name: "勝ち", desc: "この手を打てば必勝" },
    lose: { mark: "×", name: "負け", desc: "相手が正しく打てば負け" },
    unknown: { mark: "?", name: "不明", desc: "読みの上限に達して読み切れていない" },
  };
  const CLS_DESC = {
    N: "手番の人が勝つ", P: "手番でない人が勝つ", L: "どちらの手番でも左の勝ち", R: "どちらの手番でも右の勝ち",
  };
  let hintOn = false;
  let hintInflight = null;
  let hintError = "";
  const hintCache = new Map();   // 局面のキー → analyzeHint の結果
  const hintKey = (s) => `${s.w}x${s.h}:${s.mode}:${s.r}:${s.turn}:${s.cols.join(",")}`;

  function loadHintSetting() {
    try { hintOn = !!(JSON.parse(localStorage.getItem(HINT_KEY) || "null") || {}).on; } catch (e) { hintOn = false; }
  }
  function setHintMode(on) {
    hintOn = !!on;
    try { localStorage.setItem(HINT_KEY, JSON.stringify({ on: hintOn })); } catch (e) { /* 無視 */ }
    syncHintUI();
    if (onGame()) { layoutBoard(); updateConfigBar(); }
  }
  function syncHintUI() {
    const b = $("btn-hintmode");
    b.classList.toggle("on", hintOn);
    b.setAttribute("aria-pressed", String(hintOn));
    $("opt-hint").checked = hintOn;
    document.body.classList.toggle("hint-on", hintOn);
  }

  /** ヒントを出す場面か：ヒントオン・人間の手番・対局中 */
  const hintWanted = () => hintOn && !!state && !!settings && onGame() && !G.winner(state) && !isCpu(state.turn);
  const currentHint = () => (hintWanted() && !busy ? hintCache.get(hintKey(state)) || null : null);
  function moveEval(mv) {
    const h = currentHint();
    if (!h) return null;
    const m = h.moves.find((x) => x.piece === mv.piece && x.x === mv.x);
    return m ? m.eval : null;
  }

  function requestHint() {
    if (!hintWanted() || hintInflight) return;
    const key = hintKey(state);
    if (hintCache.has(key)) return;
    hintInflight = key;
    hintError = "";
    HintEngine.request({ type: "hint", state: plain(state), opts: HintEngine.hintOpts() }).then((res) => {
      hintInflight = null;
      if (res) {
        hintCache.set(key, res);
        if (hintCache.size > 400) hintCache.delete(hintCache.keys().next().value);
      }
      if (onGame()) refreshBoard();
      requestHint();   // 計算中に局面が変わっていたら、今の局面を計算する
    }).catch((err) => {
      hintInflight = null;
      hintError = err.message;
      console.error(err);
      renderHint();
    });
  }

  const pointerCol = (m) => m.x + Math.floor((G.PIECES[m.piece].w - 1) / 2);

  /** 盤の下のヒント表（行 = ブロックの種類、列 = 盤の列）と、局面の分類・最善手の1行 */
  function renderHint() {
    const rail = $("hint-rail"), info = $("hint-info");
    if (!hintOn || !settings || !state) { rail.innerHTML = ""; info.innerHTML = ""; return; }
    requestHint();
    const rows = Math.max(G.piecesFor(settings.mode, "L").length, G.piecesFor(settings.mode, "R").length);
    rail.style.setProperty("--rows", rows);
    if (!hintWanted()) {
      rail.innerHTML = "";
      rail.classList.add("idle");
      const over = G.winner(state);
      info.innerHTML = `<span class="hint-tag">ヒント</span> ${over ? "対局は終わりました。" : settings.opp === "cpuLR" ? "CPU 同士の対局では出しません。" : isCpu(state.turn) ? "CPU の番です。あなたの番になると出します。" : ""}`;
      return;
    }
    const h = currentHint();
    const p = state.turn, list = G.piecesFor(settings.mode, p);
    const mv = cursorX === null ? null : { piece: sel[p], x: cursorX };
    rail.classList.toggle("idle", !h);
    let html = "";
    list.forEach((id, row) => {
      const pc = G.PIECES[id];
      const selRow = sel[p] === id;
      html += `<div class="hr-label${selRow ? " sel" : ""}" style="grid-row:${row + 1}" title="${pc.name}"><span class="mini-ico ${p}" style="grid-template-columns:repeat(${pc.w},auto)">${"<i></i>".repeat(pc.w * pc.h)}</span></div>`;
      for (let col = 0; col < settings.w; col++) {
        const x = col - Math.floor((pc.w - 1) / 2);
        const m = h && h.moves.find((q) => q.piece === id && q.x === x);
        let cls = "hm", mark = "", title = "";
        if (!h) { cls += " wait"; }
        else if (!m) { cls += " none"; title = "置けない"; }
        else {
          cls += " ev-" + m.eval; mark = EV[m.eval].mark;
          title = `${describe(m)}：${EV[m.eval].name}（${EV[m.eval].desc}）`;
          if (m.eval === "unknown" && m.depth) title += `・深さ ${m.depth} の評価 ${m.score > 0 ? "+" : ""}${m.score}`;
          if (h.best && h.best.piece === m.piece && h.best.x === m.x) cls += " best";
          if (mv && m.piece === mv.piece && m.x === mv.x) cls += " cur";
        }
        if (selRow) cls += " sel";
        html += `<button type="button" class="${cls}" style="grid-row:${row + 1};grid-column:${col + 2}" data-piece="${id}" data-x="${x}" title="${title}" aria-label="${title || "計算中"}" tabindex="-1">${mark}</button>`;
      }
    });
    rail.innerHTML = html;

    if (!h) {
      info.innerHTML = `<span class="hint-tag">ヒント</span> ${hintError ? "計算でエラー：" + escapeHtml(hintError) : `<span class="dots"><i></i><i></i><i></i></span> 読んでいます（${HintEngine.usingWorker ? "Web Worker" : "メインスレッド・予算小"}）`}`;
      return;
    }
    const parts = [];
    if (settings.mode === "impartial") {
      if (h.sg !== null) parts.push(`局面 <b class="cls">SG = ${h.sg}</b>（${h.sg > 0 ? "N：手番が勝ち" : "P：手番が負け"}）`);
      else if (h.cls) parts.push(`局面 <b class="cls">${h.cls}</b>（SG 値は読み切れず）`);
      else parts.push(`局面 <b class="cls unk">読み切れず</b>`);
    } else if (h.cls) {
      parts.push(`局面 <b class="cls">${h.cls}</b> <small>（${CLS_DESC[h.cls]}）</small>`);
    } else if (h.win !== null) {
      parts.push(`手番の${NAME[p]}が<b>${h.win ? "必勝" : "必敗"}</b>（分類は読み切れず）`);
    } else {
      parts.push(`局面 <b class="cls unk">読み切れず</b>`);
    }
    if (h.best) {
      const bm = describe(h.best);
      if (h.best.kind === "win") parts.push(`最善手 <b class="best-mv ev-win">${bm}</b>`);
      else if (h.best.kind === "lost") parts.push(`どの手も負け。粘る手 <b class="best-mv">${bm}</b>`);
      else parts.push(`最善手（推定・深さ ${h.depth} まで） <b class="best-mv ev-unknown">${bm}</b>`);
    }
    const cnt = (e) => h.moves.filter((m) => m.eval === e).length;
    parts.push(`<span class="counts"><i class="ev-win">○${cnt("win")}</i><i class="ev-lose">×${cnt("lose")}</i>${cnt("unknown") ? `<i class="ev-unknown">?${cnt("unknown")}</i>` : ""}</span>`);
    const honest = h.complete ? "" : ` <small class="honest">「?」は読み切れていない手です（深さ制限つきの評価）。</small>`;
    info.innerHTML = `<span class="hint-tag">ヒント</span> ` + parts.join("<span class=\"sep\">/</span>") + honest;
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

  function burst(cells, board, i, n, quiet) {
    for (const [x, y] of cells) {
      const [cx, cy, size] = centerOf(x, y);
      spawn("ring", cx, cy, {});
      for (let k = 0; k < 7; k++) {
        const ang = Math.random() * Math.PI * 2, dist = size * (0.6 + Math.random() * 1.1);
        spawn("spark", cx, cy, {
          "--dx": Math.cos(ang) * dist + "px",
          "--dy": Math.sin(ang) * dist - size * 0.3 + "px",
          "--rot": Math.round(Math.random() * 720 - 360) + "deg",
          background: k % 3 === 0 ? "#f8f6f1" : colorOf(board.owner[x][y]),
        });
      }
    }
    if (quiet) return;   // 人間の消去はカットインで見せるので、盤の上の小さな表示は出さない
    const pop = document.createElement("div");
    pop.className = "popup";
    pop.innerHTML = n > 1 ? `連鎖 ${i + 1}` : "消去";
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

  // ---------------------------------------------------------------- 消去のカットイン
  // 帯が画面を斜めに横切り、「nライン消去！」「連鎖×n」を大きく出す。4つの小さなマスが1列にそろう印は
  // このゲームの「4つ並ぶと消える」を表す。消した本数・連鎖が多いほど段階（t1〜t3）が上がって派手になる。
  function cutinTier(lines, chain) {
    if (chain >= 3 || lines >= 4 || (chain >= 2 && lines >= 3)) return 3;
    if (chain >= 2 || lines >= 2) return 2;
    return 1;
  }

  let cutinTimer = 0, cutinDone = null;
  let cutinSlow = 1, cutinFreeze = null;   // 動作確認用（スクリーンショットのためにコンソールから遅くする・止める）
  function showCutin({ lines, chain, player, rAfter }) {
    const el = $("cutin");
    const tier = cutinTier(lines, chain);
    const simple = reduced();
    const dur = Math.round((simple ? 900 : [0, 1050, 1300, 1500][tier]) * cutinSlow);
    const who = settings.opp === "human" ? `${NAME[player]}のプレイヤー` : "あなた";
    const tiles = (k) => Array.from({ length: k }, (_, j) => `<i style="--j:${j}"></i>`).join("");
    el.className = `cutin ${player} t${tier}${simple ? " simple" : ""}`;
    el.style.setProperty("--dur", dur + "ms");
    // 動作確認用：cutinFreeze に 0〜1 を入れると、その時点のコマで止める（スクリーンショット用）
    if (cutinFreeze !== null) { el.classList.add("freeze"); el.style.setProperty("--freeze", cutinFreeze); } else el.style.removeProperty("--freeze");
    el.innerHTML = `
      <div class="ci-flash"></div>
      ${tier >= 2 && !simple ? `<div class="ci-band ci-back"></div>` : ""}
      ${tier >= 3 && !simple ? `<div class="ci-band ci-back2"></div>` : ""}
      <div class="ci-band ci-main-band">
        <div class="ci-inner">
          <span class="ci-mark" aria-hidden="true">${tiles(4)}</span>
          <span class="ci-text">
            <span class="ci-kicker">${who}</span>
            <b class="ci-main">${lines}ライン消去</b>
            ${chain > 1 ? `<span class="ci-chain">連鎖<span class="x">×</span>${chain}</span>` : ""}
            <span class="ci-sub">残り消去 ${rAfter} 回</span>
          </span>
        </div>
      </div>
      ${simple ? "" : `<div class="ci-bits" aria-hidden="true">${tiles(6 + tier * 6)}</div>`}`;
    if (!simple) {
      for (const b of el.querySelectorAll(".ci-bits i")) {
        b.style.setProperty("--x", (Math.random() * 100).toFixed(1) + "%");
        b.style.setProperty("--y", (35 + Math.random() * 30).toFixed(1) + "%");
        b.style.setProperty("--dx", Math.round((Math.random() - 0.3) * 260) + "px");
        b.style.setProperty("--dy", Math.round((Math.random() - 0.5) * 180) + "px");
        b.style.setProperty("--d", (Math.random() * 0.25).toFixed(2) + "s");
      }
    }
    el.setAttribute("aria-label", `${lines}ライン消去${chain > 1 ? `、連鎖${chain}` : ""}`);
    el.hidden = false;
    cutinActive = true;
    const wrap = $("board-wrap");
    wrap.classList.remove("quake1", "quake2", "quake3");
    if (!simple && tier >= 2) { void wrap.offsetWidth; wrap.classList.add("quake" + tier); }
    return new Promise((resolve) => {
      cutinDone = resolve;
      cutinTimer = setTimeout(hideCutin, dur);
    });
  }
  function hideCutin() {
    clearTimeout(cutinTimer);
    const el = $("cutin");
    el.hidden = true;
    el.innerHTML = "";
    $("board-wrap").classList.remove("quake1", "quake2", "quake3");
    cutinActive = false;
    if (cutinDone) { const d = cutinDone; cutinDone = null; d(); }
  }

  /** CPU が消したときは控えめに：盤の上に小さな札を出すだけ（入力は止めない） */
  let toastTimer = 0;
  function showCpuToast({ lines, chain, player }) {
    const t = $("cpu-toast");
    t.className = `cpu-toast ${player}`;
    t.textContent = `CPU（${NAME[player]}）が ${lines}ライン消去${chain > 1 ? `・連鎖×${chain}` : ""}`;
    t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { t.hidden = true; }, 1600);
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
    const colors = winner === "L" ? ["var(--L)", "var(--L-lo)", "var(--ink)", "var(--surface)"] : ["var(--R)", "var(--R-lo)", "var(--ink)", "var(--surface)"];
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
      let title = `${NAME[over]}の勝ち`, kicker = "対局終了";
      if (vsCpu) {
        title = isCpu(over) ? "CPU の勝ち" : "あなたの勝ち";
        kicker = `対 CPU（${levelName()}）・${NAME[over]}の勝ち`;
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

  /** 棋譜の1行：誰が（左右と、あなた／CPU）、どのブロックを、どの列に置いたか。消去が起きた手は目立たせる */
  function addLog(p, mv, res) {
    const pc = G.PIECES[mv.piece];
    const cols = pc.w === 1 ? `${mv.x + 1}列` : `${mv.x + 1}〜${mv.x + pc.w}列`;
    const icon = `<span class="mini-ico ${p}" style="grid-template-columns:repeat(${pc.w},auto)" aria-hidden="true">${"<i></i>".repeat(pc.w * pc.h)}</span>`;
    let html = `<span class="who-tag">${NAME[p]}<small>${escapeHtml(whoLabel(p))}</small></span>${icon}<span class="mv">${pc.name}<span class="arrow">→</span><b>${cols}</b></span>`;
    const n = res.clears.length;
    const lines = res.clears.reduce((a, c) => a + c.lines, 0);
    if (n) html += `<span class="clr">${lines}ライン消去${n > 1 ? `・連鎖×${n}` : ""}<span class="rr">r ${res.clears[0].before.r}→${res.state.r}</span></span>`;
    logItems.push({ p, html, clears: n });
  }

  function renderLog() {
    const ol = $("log");
    ol.innerHTML = logItems.map((it, i) => `<li class="${it.p}${it.clears ? " clear" : ""}"><span class="n">${i + 1}</span><span class="t">${it.html}</span></li>`).join("");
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
    if (cutinActive) { e.preventDefault(); return; }   // カットイン中は入力を受け付けない
    if ((k === "h" || k === "H") && !menuOpen()) { e.preventDefault(); setHintMode(!hintOn); return; }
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
    resizeTimer = setTimeout(() => { if (onGame()) layoutBoard(); else updateSizeUI(); }, 80);
  });

  // 盤の置き場所（arena）は、上の段（プレイヤー表示）や下のメッセージが折り返すと、
  // ウィンドウの大きさが変わらなくても縮む。そのとき盤が下にはみ出してメッセージや
  // 設定表示に重ならないよう、arena の大きさが変わるか盤のまとまりがはみ出したら計算し直す。
  // 背が低く横に広い画面では、ヒントの1行（盤の下だと横にはみ出す）を右の列に移す。
  // 条件は style.css の同じ @media と合わせる。
  const sideLayout = window.matchMedia ? window.matchMedia("(max-height: 520px) and (min-width: 600px)") : null;
  function placeHintInfo() {
    const info = $("hint-info");
    if (sideLayout && sideLayout.matches) {
      if (info.parentElement !== $("game")) $("game").appendChild(info);
    } else if (info.parentElement !== $("under-board")) {
      $("under-board").insertBefore(info, $("config-bar"));
    }
  }
  if (sideLayout) {
    placeHintInfo();
    const onChange = () => { placeHintInfo(); if (onGame()) layoutBoard(); };
    if (sideLayout.addEventListener) sideLayout.addEventListener("change", onChange);
    else if (sideLayout.addListener) sideLayout.addListener(onChange);
  }

  if (typeof ResizeObserver !== "undefined") {
    let lastArena = "", fitQueued = false;
    const fit = () => {
      fitQueued = false;
      if (!onGame() || !settings) return;
      const arena = $("arena"), wrap = $("board-wrap");
      const size = `${arena.clientWidth}x${arena.clientHeight}`;
      if (size !== lastArena || wrap.offsetHeight > arena.clientHeight + 1) {
        lastArena = size;
        layoutBoard();
      }
    };
    const ro = new ResizeObserver(() => {
      if (!fitQueued) { fitQueued = true; requestAnimationFrame(fit); }
    });
    ro.observe($("arena"));
    ro.observe($("board-wrap"));
  }

  Engine.spawn();
  HintEngine.spawn();
  Bgm.init();
  Bgm.onChange = () => { updateConfigBar(); updatePending(); };
  loadHintSetting();
  initSettingsUI();
  syncHintUI();
  updatePending();
  settings = readSettings();
  // 最初はスタート画面。ゲーム画面は「スタート」で作る

  // 動作確認用（コンソールから状態を見るため）
  window.BlockDropApp = {
    get state() { return state; }, get settings() { return settings; }, engine: Engine, hintEngine: HintEngine, bgm: Bgm,
    play, startGame, showStart, resumeGame, setHintMode, get hint() { return currentHint(); }, showCutin,
    set cutinSlow(v) { cutinSlow = v; }, set cutinFreeze(v) { cutinFreeze = v; }, get cutinActive() { return cutinActive; },
  };
})();
