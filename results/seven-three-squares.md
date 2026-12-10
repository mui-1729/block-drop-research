# 実行結果：7×7、正方形3個上限

C++17、最適化 -O3、assert有効で実行して正常終了。

    no-clear optimum L-first=2 R-first=3
    candidate boards=1977
    closed board/budget pairs=7479
    second-column opening at r=0 needs 2 squares; center=15 (15=loss)
    budget 1: 1664 pairs; empty=1 second=1
    budget 2: 1294 pairs; empty=1 second=1
    budget 3: 1432 pairs; empty=1 second=1
    budget 4: 1561 pairs; empty=1 second=1
    budget 5+: 1528 pairs; empty=1 second=1

証明の対象・計算手順は proofs/seven-three-squares.md を参照。

追加の有限戦略証明書：[空盤面・右先手の下界 $F_R\ge3$](../proofs/empty-board-right-first-lower-bound-3.md)、[空盤面・左先手の下界 $F_L\ge2$](../proofs/empty-board-left-first-lower-bound-2.md)。左先手の上界 $F_L\le2$ は初手V(2)で第2列V後の $F_R=2$ に帰着するため、$F_L=2$ は上下界とも有限戦略で証明済み。右先手の $F_R\le3$ は現状、全 $8^7$ 状態の後退解析に依存する。

