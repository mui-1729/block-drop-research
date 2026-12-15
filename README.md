# 消去ありブロック落としゲームの組合せゲーム理論

2人が重力に従ってブロックを配置し、共有の有限消去予算のもとで縦横4連以上を消す通常プレイの有限ゲームを研究する。不偏版と非不偏版を区別する。

**研究の主目標：SG数に相当する、局面の数学的評価・合成・必勝手決定の理論を構築すること。** 空盤面の勝敗分類を増やすだけでなく、任意局面を少数の数学的量で表し、全ゲーム木や巨大な戦略表を参照せず評価できる条件を証明する。

## まず読む文書

| 文書 | 役割 |
|---|---|
| [RULES.md](RULES.md) | ゲームの正式な定義 |
| [THEOREMS.md](THEOREMS.md) | 現在の定理・証明水準・証明への入口 |
| [THEORY.md](THEORY.md) | 共通数理モデル、SG数、Conwayゲーム値、合成と消去の問題 |
| [OPEN-PROBLEMS.md](OPEN-PROBLEMS.md) | 今後の研究ロードマップと未解決問題 |
| [INDEX.md](INDEX.md) | 全研究ファイルの分類索引 |
| [REFERENCES.md](REFERENCES.md) | 既存研究・参考文献 |
| [PROVENANCE.md](PROVENANCE.md) | 原資料・再現性 |

正残数の評価理論では、[共有消去残数の境界付き評価代数](proofs/shared-clear-boundary-algebra.md)を証明済み（消去遷移の合成・限定資源和の公式）。さらに[初回消去の幅ランク](proofs/shared-clear-absorbing-width-rank.md)と[相互作用グラフによる条件付き合成](proofs/shared-clear-interaction-graph-absorption-sum.md)を証明。任意局面の完全な勝敗評価代数は引き続き研究中。

## 現在の空盤面の主結果

非不偏版（左V/S、右H/S）、全ての有限整数 r>=0：

| 盤面 | 勝敗 | 証明 |
|---|---|---|
| 3×3 | 常にL | [直接証明](proofs/square-board-3x3-4x4.md) |
| 4×4 | r=0〜3：L、4〜7：P、8以上：R | [明示戦略](proofs/square-four-all-clears-direct-strategy.md) |
| 5×5 | r=0：R、1以上：L | [純解析証明（水準A）](proofs/shared-clear-five-empty-pure-level-a.md) |
| 6×6 | r=0：N、1以上：R | [明示戦略](proofs/square-six-all-clears-direct-strategy.md) |
| 7×7 | 常にL | [明示戦略](proofs/seven-all-clears-direct-strategy.md) |

L/Rは左/右が両開始手番で必勝、Nは先手必勝、Pは後手必勝。3×3と5×5は表なしの純解析証明（水準A）を達成済み。4, 6, 7の証明は有限戦略証明書を含み、数学的帰納法と計算機による閉包照合を組み合わせている。全局面のゲーム値の公式を得たことは意味しない。

不偏版の3×3〜5×5の勝敗・厳密SG値（3×3は常に3、4×4はSG最小周期66へ倍化、5×5は最小周期930・開始r=877；[証明](proofs/impartial-square-sg-values-345.md)・[O(1)評価器](evaluation/impartial-square-sg.py)）および長方形・局所幅の結果は [THEOREMS.md](THEOREMS.md) を参照。

生ゲーム形式birthday（左右任意順のフォロワー経路の最大長）は、4〜7正方形の空盤面で全残数の厳密式 nr+floor(n²/3) を証明済み。任意固定サイズで[最大平均消去サイクルと最終アフィン周期](proofs/raw-birthday-maxplus.md)が成立する。標準形birthday・厳密Conway値とは区別する。

**4×4の厳密標準形再帰・正規化残差・全231盤面種評価（2026-12-14）**：空盤面の[厳密再帰式](proofs/shared-clear-four-exact-root-recursion.md)および[正規化残差の完全順序・全シフト対O(1)比較](proofs/shared-clear-four-normalized-residual-order.md)（[空盤面評価・比較器](evaluation/four-empty-all.js)）に加え、[全231到達可能盤面種の補助頂点ゼロ周期6標準形再帰・厳密birthday法則](proofs/shared-clear-four-all-boards-canonical-recursion.md)（r>=32、6周期503頂点、追い越しなしアフィンbirthday）を証明し、[全盤面・全残数評価器](evaluation/four-all-boards.js)を整備。5×5以上・一般共有予算合成は別課題。

**非不偏 5×5 全盤面の完全必勝理論（2026-12-14）**：全 619 コンパクト盤面の表不要 1 手消去応手「改良定理 A」による鋭い必勝閾値（低コンパクト $r=5$・全コンパクト $r=6$・$r \ge 7$ 無表純解析帰納）、吸収消去固定点の鋭い分離（到達可能 3,993 生盤面 $r=7$ 対 全任意安定ビットマスク $r=8$）、高残数 $R$ 罠 36 類の閉形式分類、単調化閾値 $r=5$ を[完全必勝理論](proofs/shared-clear-five-all-boards-winning-theory.md)で証明し、[$O(1)$ 全盤面評価器](evaluation/five-all-boards-win.py)を整備。

## リポジトリ構成

- proofs/：証明と証明書。既存のURL・相互参照を維持。
- verification/：検証実装・機械可読証明書。
- results/：データ・実行記録。
- research-notes/：予想・研究履歴・監査。

新しい成果はまず定理と証明を適切なファイルに記載し、定理一覧・必要なら理論と未解決問題を更新する。READMEへ逐次長文を追記しない。履歴と現状を混同しない。

## 証明の水準

A：表なしの解析的証明（一般式・不変量・帰納法）。
B：明示有限戦略または有限状態帰納証明書（独立検算を含み得る）。
C：計算による発見・検算・予想（それだけでは一般定理ではない）。

Bは正しい閉包条件が成立すれば数学的証明であるが、Aや効率的な評価公式とは異なる。これらと第三者査読の有無を別々に記録する。

整理前の長い履歴は [旧READMEの固定版](https://github.com/mui-1729/block-drop-research/blob/94d8e5b49a7200304b385ace50b54981a642a2b8/README.md) と [旧未解決問題の固定版](https://github.com/mui-1729/block-drop-research/blob/94d8e5b49a7200304b385ace50b54981a642a2b8/OPEN-PROBLEMS.md) に残す。既存の証明・データ・コードは削除しない。
