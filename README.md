# 消去ありブロック落としゲームの組合せゲーム理論

2人が重力に従ってブロックを配置し、共有の有限消去予算のもとで縦横4連以上を消す通常プレイの有限ゲームを研究する。不偏版と非不偏版を区別する。

**研究の主目標：SG数に相当する、局面の数学的評価・合成・必勝手決定の理論を構築すること。** 空盤面の勝敗分類を増やすだけでなく、任意局面を少数の数学的量で表し、全ゲーム木や巨大な戦略表を参照せず評価できる条件を証明する。

**実際に遊ぶ：** [game/](game/README.md) の `game/index.html` をブラウザで開くと、2人対戦や CPU 対戦ができます。

## まず読む文書

| 文書 | 役割 |
|---|---|
| [RULES.md](RULES.md) | ゲームの正式な定義（駒・消去・勝敗記号） |
| [THEOREMS.md](THEOREMS.md) | 現在の全定理・証明水準（A / B / B+A）・正本証明への入口 |
| [THEORY.md](THEORY.md) | 共通数理モデル、SG数、Conwayゲーム値、合成と消去の理論 |
| [OPEN-PROBLEMS.md](OPEN-PROBLEMS.md) | 解決済み／未解決の整理と今後の研究ロードマップ |
| [INDEX.md](INDEX.md) | 全研究ファイル・評価器・検証スクリプトの分類索引 |
| [REFERENCES.md](REFERENCES.md) | 既存研究・参考文献 |
| [PROVENANCE.md](PROVENANCE.md) | 原資料・再現性 |

---

## 現在の正方形空盤面の主結果（全有限整数 $r \ge 0$）

| サイズ | 非不偏（左 V/S・右 H/S） | 水準 | 非不偏 正本 | 不偏（両者 V/S/H） | 水準 | 不偏 正本 |
|---|---|---|---|---|---|---|
| **3×3** | 全 $r$ で **L** | **A** | [直接証明](proofs/square-board-3x3-4x4.md) | 全 $r$ で **N**、厳密 SG = **3**（周期 1） | **A** | [SG値分類](proofs/impartial-square-sg-values-345.md) |
| **4×4** | `0〜3`: **L**、`4〜7`: **P**、`8以上`: **R** | **B** | [明示戦略](proofs/square-four-all-clears-direct-strategy.md) | P/N 最小周期 **33**（$r \ge 14$）、厳密 SG 最小周期 **66**（$r \ge 42$） | **B+A** | [SG値分類](proofs/impartial-square-sg-values-345.md) |
| **5×5** | `0`: **R**、`1以上`: **L** | **A** | [完全無表・純解析証明](proofs/shared-clear-five-empty-pure-level-a.md) | P/N 最小周期 **930**（$r \ge 337$）、厳密 SG 最小周期 **930**（$r \ge 877$） | **B+A** | [SG値分類](proofs/impartial-square-sg-values-345.md)・[周期930証明](proofs/impartial-five-by-five-period-930.md) |
| **6×6** | `0`: **N**、`1以上`: **R** | **B** | [明示戦略](proofs/square-six-all-clears-direct-strategy.md) | 全 $r$ 未確定 | 未解決 | — |
| **7×7** | 全 $r$ で **L** | **B** | [明示戦略](proofs/seven-all-clears-direct-strategy.md) | 全 $r$ 未確定 | 未解決 | — |

L/R は左/右が両開始手番で必勝、N は先手必勝、P は後手必勝。**3×3（不偏・非不偏）** と **5×5 非不偏（空盤面）** は表なしの純解析証明（水準 A）を達成済み。4×4・6×6・7×7 非不偏および 4×4・5×5 不偏は有限戦略証明書または 2 層有限状態帰納（水準 B / B+A）を含む。

---

## 主要到達点（2026-12-15 時点）

- **非不偏 5×5 の完全無表・水準 A 証明と全盤面必勝理論**：
  - 空 5×5 全 $r \ge 0$ および不変族 $\mathcal{F}^* = B_{\mathrm{clean}} \cup \mathcal{E}_2$（29 生 / 18 鏡映）をハードコード表ゼロ（AST 0 辞書）で純解析証明（[水準A空盤面](proofs/shared-clear-five-empty-pure-level-a.md)）。
  - 全 619 コンパクト盤面の純解析強帰納を **$r \ge 6$** まで引き下げ（[2波質量上界・改良定理A](proofs/shared-clear-five-empty-level-a.md)）、全 $2^{25}$ 任意安定盤面の吸収消去ゲーム $T_{\mathrm{abs}}$（任意 $r \ge 8$／到達可能 3,993 盤面 $r \ge 7$）の普遍 3 プライ閉形式 $(L_2, R_3)$ を水準 A で証明（[純解析閉形式](proofs/shared-clear-five-analytic-formulas.md)）。
  - 全到達可能 2,029 鏡映盤面の完全必勝理論と低残数 $r=1\sim 5$ 構造理論を確立し（[全盤面必勝理論](proofs/shared-clear-five-all-boards-winning-theory.md)・[低残数構造](proofs/shared-clear-five-low-budget-one-to-five-structure.md)）、[$O(1)$ 全盤面評価器](evaluation/five-all-boards-win.py)を整備。
- **非不偏 4×4 の全 231 到達可能盤面種・厳密 Conway 標準形再帰（B+A）**：
  - 空盤面の[厳密再帰式](proofs/shared-clear-four-exact-root-recursion.md)および[正規化残差の完全順序・全シフト対 $O(1)$ 比較](proofs/shared-clear-four-normalized-residual-order.md)（[空盤面評価器](evaluation/four-empty-all.js)）に加え、[全 231 盤面種の補助頂点ゼロ周期 6 標準形再帰・厳密 birthday 法則](proofs/shared-clear-four-all-boards-canonical-recursion.md)（$r \ge 32$、6 周期 503 頂点）を証明し、[全盤面評価器](evaluation/four-all-boards.js)を整備。
- **不偏 3×3・4×4・5×5 の厳密 SG 値と最小周期（A / B+A）**：
  - 3×3 は常に $\mathrm{SG}=3$（A）、4×4 は P/N 周期 33 から **SG 最小周期 66 へ倍化**（$r \ge 42$、最大 SG 7）、5×5 は **SG 最小周期 930 を維持しつつ過渡域が $r=337 \to 877$ へ延長**（最大 SG 9）を証明し（[SG値分類](proofs/impartial-square-sg-values-345.md)）、[$O(1)$ SG 評価器](evaluation/impartial-square-sg.py)を整備。
- **一般幅・共有消去予算の評価代数・商・隔離区画階層（A / A+B）**：
  - [境界消去評価代数](proofs/shared-clear-boundary-algebra.md)・[初回消去の幅ランク](proofs/shared-clear-absorbing-width-rank.md)・[相互作用グラフ和](proofs/shared-clear-interaction-graph-absorption-sum.md)・[生形式 birthday $nr + \lfloor n^2/3 \rfloor$](proofs/square-raw-birthday-456.md)および[最大平均消去サイクル](proofs/raw-birthday-maxplus.md)を証明。
  - さらに多幅 $A/\uparrow/Z/\text{nimber}$ 群の[完全 $O(1)$ 順序代数](proofs/two-phase-multiwidth-A-up-Z-complete-order.md)と永久隔離区画の[任意予算階層連鎖木合同](proofs/two-phase-arbitrary-budget-compartment-hierarchy.md)を統合済み。

---

## すぐ実行できる評価器・主要検算コマンド

```bash
# 非不偏 5×5：完全無表・水準 A 証明の独立検算（AST 0辞書監査つき）
python -B verification/verify_five_empty_pure_level_a.py

# 非不偏 5×5：全到達可能盤面 O(1) 評価器の自己検算（63,888 件＋r=10^100）
python -B evaluation/five-all-boards-win.py --self-test

# 非不偏 4×4：全 231 盤面種・厳密 Conway 値 O(1) 評価器の自己検算
node evaluation/four-all-boards.js --self-test

# 不偏 3×3・4×4・5×5：厳密 SG 値 O(1) 評価器の自己検算
python -B evaluation/impartial-square-sg.py --self-test
```

---

## リポジトリ構成

- `proofs/`：証明と証明書。既存の URL・相互参照を維持。
- `evaluation/`：盤面探索不要の $O(1)$ 評価器・比較器（5 本）。
- `verification/`：独立検証実装・機械可読証明書。
- `results/`：データ・実行ログ・圧縮参照表。
- `research-notes/`：予想・研究履歴・監査。

新しい成果はまず定理と証明を適切なファイルに記載し、定理一覧・必要なら理論と未解決問題を更新する。README へ逐次長文を追記しない。履歴と現状を混同しない。

## 証明の水準

- **A**：表なしの解析的証明（一般式・不変量・帰納法）。
- **B**：明示有限戦略または有限状態帰納証明書（独立検算を含み得る）。
- **C**：計算による発見・検算・予想（それだけでは一般定理ではない）。

B は正しい閉包条件が成立すれば数学的証明であるが、A や効率的な評価公式とは異なる。これらと第三者査読の有無を別々に記録する。

整理前の長い履歴は [旧READMEの固定版](https://github.com/mui-1729/block-drop-research/blob/94d8e5b49a7200304b385ace50b54981a642a2b8/README.md) と [旧未解決問題の固定版](https://github.com/mui-1729/block-drop-research/blob/94d8e5b49a7200304b385ace50b54981a642a2b8/OPEN-PROBLEMS.md) に残す。既存の証明・データ・コードは削除しない。
