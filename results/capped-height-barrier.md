# 高さ障壁の抽象検証結果（2026-12-07）

実装: verification/capped_height_barrier.cpp
証明原理: proofs/capped-height-barrier.md

## 幅5の証明実行

    w=5 K=10 mode=capped abstract vectors=161051 certified turn-states=213547
    threshold: uncertified vectors
    0:89268 1:66313 2:37672 3:11654 4:3594 5:2154 6:190 7:0 8:0 9:0 10:0
    Barrier upper bound: 7
    largest-minimum uncertified vector: (6,6,6,6,6) flags=1

別実装（全状態と着手の有向グラフを用いた閉包違反の伝播）でも、同じ $w=5,K=10$ の全閾値の個数と保証手番状態数が一致した。

## 最小性の具体局面

    w=5 K=6 mode=exact abstract vectors=16807 certified turn-states=19446
    threshold: uncertified vectors
    0:11739 1:6819 2:2709 3:655 4:82 5:31 6:1
    No barrier certified at this cap.
    largest-minimum uncertified vector: (6,6,6,6,6) flags=1

flags=1 は左手番なら左勝利、右手番なら右勝利を意味する（exactモード）。別途再帰的なメモ化後退解析で、右の中央横長が唯一の必勝初手であることも確認した。

## 追加実行

| 幅 | 抽象上限K | 結果 |
|---|---:|---|
| 4 | 9 | 高さ障壁6を保証（具体最小性はこの表では未検証） |
| 5 | 9 | 全高値の領域を保証できない |
| 5 | 11 | 高さ障壁7を保証 |
| 5 | 12 | 高さ障壁7を保証 |
| 6 | 10 | 障壁の保証に失敗 |
| 6 | 12 | 障壁の保証に失敗 |
| 6 | 16 | 障壁の保証に失敗 |

幅6は具体的な $(16,16,16,16,16,16)$ の exact 判定でも flags=2（左手番は右勝ち、右手番は左勝ち）であった。よって幅6で障壁が存在するなら17以上である。ただし、障壁の不存在は証明されていない。cappedモードの失敗だけで不存在は結論できない。
