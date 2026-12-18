/*
 * CPU の思考を画面と別のスレッドで動かす Web Worker。
 * 中身は logic.js の handleCpuRequest をそのまま呼ぶだけ（メインスレッドでの代替実行と同じ処理）。
 */
/* global importScripts, BlockDrop */
"use strict";
importScripts("logic.js");

const cache = new Map();

self.onmessage = (e) => {
  const { id, msg } = e.data;
  try {
    const res = BlockDrop.handleCpuRequest(msg, cache);
    self.postMessage({ id, ok: true, res });
  } catch (err) {
    self.postMessage({ id, ok: false, error: String((err && err.stack) || err) });
  }
};
