# 4×4 非不偏・全 231 到達可能盤面種の補助頂点ゼロ周期 6 標準形再帰と厳密 birthday 法則（B＋A）

2026-12-14 JST。4×4 非不偏ブロック落としゲーム（左 V/S、右 H/S、同時 4 連消去・列下詰め、有限共有予算 $r \ge 0$、通常プレイ）。先行の [4×4 空盤面の厳密標準形再帰](shared-clear-four-exact-root-recursion.md) と [正規化残差の完全順序](shared-clear-four-normalized-residual-order.md) は**空盤面**（およびその根族）の厳密標準形再帰を確定したが、残る非空盤面を含む $4\times 4$ 全盤面の標準形構造は未解決であった。

本稿は、$4\times 4$ コンパクト安定盤面から到達可能な**全 231 盤面種 $\mathcal{D}$**（鏡映商、うちコンパクト種 $C$ は 91 個）のすべてについて、**すべての有限残数 $r \ge 0$ の厳密 Conway 標準形と厳密標準形 birthday、および盤面探索不要の評価器**を完全確定する。

---

## 1. 主定理：全 231 種の補助頂点ゼロ周期 6 標準形再帰（B＋A）

$4\times 4$ 到達可能安定盤面種の集合 $\mathcal{D}$（$|\mathcal{D}| = 231$）には、定数ゲーム $0$（種 84：`[7,14,8,8]`）および $-1$（種 13：`[3,7,4,4]`）がすでに盤面種として含まれている。

**定理1（全 231 種の補助頂点ゼロ周期 6 標準形再帰・B＋A）.**
すべての盤面種 $i \in \mathcal{D}$ とすべての残数 $r \ge 32$ に対し、厳密 Conway 標準形 $G(i, r)$ は位相 $p = r \bmod 6 \in \{0,1,2,3,4,5\}$ のみに依存する固定テンプレート $\widehat{G}_p(i) = \bigl(\hat{L}_p(i) \mid \hat{R}_p(i)\bigr)$ で厳密に与えられる：
$$G(i, r) = \Bigl\{\, G(j, r - d) : (j, d) \in \hat{L}_{r \bmod 6}(i) \;\Big|\; G(j, r - d) : (j, d) \in \hat{R}_{r \bmod 6}(i) \,\Bigr\}.$$
さらに次がすべて成り立つ：
1. **補助頂点ゼロ・最大ラグ 2**：すべてのオプション $(j, d)$ は $j \in \mathcal{D},\; d \in \{0, 1, 2\}$ を満たし、盤面種以外の補助標準形頂点は一切現れない（`auxiliary nodes = 0`、`max template lag = 2`）。また各位相 $p$ において $d = 0$ 辺のグラフは厳密に非循環（DAG）である。
2. **定数 82 種**：全 231 種中ちょうど **82 種**はすべての $r \ge 29$ で値が不変（$G(i, r) = G(i, 29)$、最大標準形 birthday 2）であり、その標準形オプションもすべて定数種・ラグ 0 のみから成る（348 件確認）。
3. **周期 6 の新規頂点数**：$r \ge 32$ において各層 $r$ で新たに生成される標準形頂点数は位相 $r \bmod 6$ ごとにちょうど
   $$p_0: 81,\quad p_1: 84,\quad p_2: 82,\quad p_3: 84,\quad p_4: 84,\quad p_5: 88$$
   （6 残数 1 周期あたり合計 **503 頂点**、全 503 頂点が直接いずれかの盤面種の値に一致）。各層 $r$ における全 231 種の相異なる標準形値の個数は位相 $0 \dots 5$ で順に `94, 95, 94, 95, 95, 99` である。

### 証明の構造（非循環・厳密帰納）

1. **第 1 部（231 種比較表の 2 層周期 6 閉包）**：全 231 種の正負 4 閾値アフィン法則（$r \ge 23$、全傾き $\in \{0,2\}$、負 1,848 件・正 1,848 件）を記号検証し、残数差 $|d| \le K = 10$ の 3 値 Conway 比較表（$231 \times 231 \times 21$）を $B = 25$ から 2 層帰納で構築すると、$R_{\mathrm{cmp}} = 29 \to 35$（2 層・**2,241,162** 座標、境界呼出 186,047 回）で厳密に周期 6 閉包する。これによりすべての $r \ge 29$・$|r_a - r_b| \le 10$ の厳密比較オラクル `provedLe` と、82 種の全 $r \ge 29$ 定数性が確定する。
2. **第 2 部（$O(r)$ 可逆連鎖の回避と 4 閾値カット＋厳密帰納仮定による直接証明）**：
   - 素朴な反復可逆手置換は、例えば種 11（`[0,7,3,3]`）の右生手である種 6（`[0,0,7,7]`、$r-1$）が種 128（`[0,0,1,1]`、$r-2$）→種 6（$r-2$）→種 128（$r-3$）→$\dots \to 0$ と $O(r)$ 段の可逆連鎖を起こすため、固定ラグ $K$ 内では停止しない。
   - 本稿では代わりに、$(r, \operatorname{topo}_{r \bmod 6}(i))$ に関する整礎強帰納法でテンプレート値 $\widehat{G}(i, r) = G(i, r)$ を直接証明する。まず帰納仮定（全オプション $(j, r-d)$ がすでに $G(j, r-d)$ と等値）のもとで、テンプレート $\widehat{G}(i, r)$ の 4 閾値記号アフィン表現 $\operatorname{af}(\widehat{G}(i, r))$ を計算し、全 $6 \times 231 = 1,386$ 箇所すべてで $\operatorname{af}(\widehat{G}(i, r)) = \operatorname{af}(G(i, r))$ を確認した（`cutMatches = 1386/1386`）。
   - 次に Conway 不等式の定義そのものにより $\widehat{G}(i, r) \le G(i, r)$（`proveHLe`）および $G(i, r) \le \widehat{G}(i, r)$（`proveLeH`）を検証する。この際、厳密な 4 閾値カット不等式 `strictCut` により上記の $O(r)$ 可逆連鎖を 1 ステップ（例：$\widehat{G}(11, r) < G(128, r-2)$）で切断し（`cutShortcuts = 2,310`）、子オプションの参照には「$d > 0$ または定数種（$= r-1$ へ帰着）または $\operatorname{rank}(w) < \operatorname{rank}(i)$」のときのみテンプレートを用い（`tmplLookups = 3,719`）、それ以外は生着手 `es[w]` をそのまま用いる（`esFallbacks = 105`）。
   - 全 1,386 箇所すべてが **`maxDepthUsed = 2`、`maxLagUsed = 3 <= K = 10`**（`provedLeCalls = 28,062`）で非循環に閉じた。したがって $r \ge R_{\mathrm{cmp}} + \text{maxLagUsed} = 29 + 3 = 32$ に対し、すべての $r \ge 32$ で直接 $\widehat{G}(i, r) = G(i, r)$ が成立する。
   - 最後に、同じ `provedLe` により全 1,386 箇所のテンプレートが左右反鎖であり可逆手を持たないことを直接確認（`canonicalityChecks = 1386/1386`）。Conway 標準形の一意性より $\widehat{G}(i, r)$ が $G(i, r)$ の厳密標準形である。$\square$

---

## 2. 全 231 種の厳密標準形 birthday 法則（追い越しなし帰納・B＋A）

**定理2（全 231 種の厳密 6 ステップアフィン birthday 法則・B＋A）.**
すべての盤面種 $i \in \mathcal{D}$ とすべての $r \ge 32$（$p = r \bmod 6$、基準層 $r_{\mathrm{ref}}(p) \in \{32,\dots,37\}$、$q = (r - r_{\mathrm{ref}}(p))/6 \in \mathbb{Z}_{\ge 0}$）に対し、厳密標準形 birthday $b(i, r)$ は次式で厳密に与えられる：
$$b(i, r) = b_0(p, i) + q \cdot \Delta(p, i), \qquad \text{すなわち}\quad b(i, r + 6) = b(i, r) + \Delta(r \bmod 6, i).$$
全 231 種の内訳は次の通り：
- **位相非依存の 6 ステップ傾きを持つ 203 種**：
  - $\Delta = 0$（定数）：**82 種**
  - $\Delta = 6$（傾き $1$/残数）：**24 種**
  - $\Delta = 7$（傾き $7/6$/残数、空盤面を含む）：**45 種**
  - $\Delta = 12$（傾き $2$/残数、例：内 V `[0,0,7,0]`・右 H `[0,1,1,1]`）：**52 種**
- **位相依存の 6 ステップ傾きを持つ 28 種**：16 種類の厳密 6 位相パターン（各成分 $\in \{6, 7, 12\}$）。

**証明.** 定理 1 により $b(i, r) = \max_{(j, d) \in \hat{L}_p(i) \cup \hat{R}_p(i)} \bigl(b(j, r - d) + 1\bigr)$（空オプションの種 84 は $0$）。基準域 $r \in \{32,\dots,37\}$ において、全 1,386 組 $(p, i)$ について「すべてのオプション $(j, d)$ が $b_{\mathrm{child}} + 1 \le b_0(p, i)$ かつ $\Delta_{\mathrm{child}} \le \Delta(p, i)$ を満たし、少なくとも 1 つのオプションが双方の等号を同時に達成する」という**追い越しなし条件（no-overtaking invariant）**を検証した。したがって $q$ を増やしても傾きの大きい劣勢子が後から最大値を追い越すことは決して起きず、$q \ge 0$ に関する単純帰納法で全 $r \ge 32$ へ拡張される。$\square$

---

## 3. 盤面探索不要の全盤面・全残数評価器と独立検算

- **証明書検証スクリプト**：[verify_four_all_boards_canonical.js](../verification/verify_four_all_boards_canonical.js)（`node verification/verify_four_all_boards_canonical.js`、終了コード 0）。
  - 第 4 部として $r \le 31$ のシード DAG（2,710 頂点）＋周期 6 テンプレートのみから $r = 0 \dots 45$ の全 231 盤面種（計 **10,626** 組の `(board, r)`）を再構成し、直接標準形化と 100% 頂点同型・birthday 一致（不一致 **0**）を確認。
  - 出力ログ：[four-all-boards-canonical.txt](../results/four-all-boards-canonical.txt)、テンプレート JSON：[four-all-boards-canonical-template.json](../results/four-all-boards-canonical-template.json)（435,569 バイト、SHA-256 `463d5e1f39cb83b64369aa850ba7d9b1274976e8a3e4a6bfd41b614d5e1cc148`）。
- **全盤面・全残数評価器**：[four-all-boards.js](../evaluation/four-all-boards.js)（任意到達可能 $4\times 4$ 盤面・任意 BigInt $r \ge 0$ に対し、厳密標準形 birthday・4 閾値プロファイル・勝敗類・必勝手・標準形オプションを $O(1)$ で計算、および任意 $r$ の標準形 DAG 生成 `materialize`）。
  - `node evaluation/four-all-boards.js --self-test`：全 231 種 × 9 残数（**2,079** 件）の birthday・勝敗・必勝手整合性、空盤面 $r=0 \dots 40$ および $r = 10^{18}$ における [four-empty-all.js](../evaluation/four-empty-all.js) との完全一致（空盤面 $b = 1166666666666666687$、`[0,0,7,0]` $b = 2000000000000000006$、`[0,1,1,1]` $b = 2000000000000000005$）を全通過。
- **適用限界**：本稿は単独 $4\times 4$ 盤面の全到達可能安定状態を対象とする（Level B＋A）。$5\times 5$ の標準形再帰、3 成分以上の $G_r$ 一般独立和、および共有予算下の物理連結合成は未解決として残る。
