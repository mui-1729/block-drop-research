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
