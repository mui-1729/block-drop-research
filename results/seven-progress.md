# 7×7進行制約付き必勝証明の実行ログ

g++ -std=c++17 -O3、assert有効。

    no-clear optimum L-first=2 R-first=3
    no-clear plies with <=3 squares: L=11 R=12
    candidate boards=1977
    tail limit 11 dry allowance 0 count=5473
    r=1 root=0 second=1
    r=2 root=0 second=1
    r=3 root=1 second=1
    r=4 root=1 second=0
    r=5 root=0 second=0
    tail limit 11 dry allowance 1 count=12486
    r=1 root=1 second=1
    r=2 root=1 second=1
    r=3 root=1 second=1
    r=4 root=1 second=1
    r=5 root=1 second=1
    candidate boards=1977
    tail limit 12 dry allowance 0 count=7426
    r=1 root=0 second=1
    r=2 root=1 second=1
    r=3 root=1 second=1
    r=4 root=1 second=1
    r=5 root=1 second=1
    tail limit 12 dry allowance 1 count=14905
    r=1 root=1 second=1
    r=2 root=1 second=1
    r=3 root=1 second=1
    r=4 root=1 second=1
    r=5 root=1 second=1

r=5 は5以上のクラス。root は右先手の空盤面、second は左先手の第2列Vの直後。count は許容空往復0〜dを含む状態数。
