# 7×7必勝戦略圧縮：実行結果

C++17、最適化 -O3、assert有効で実行。正常終了。

    candidate boards=1977
    winning closure classes=14905
    reachable canonical state triples=2134
    reachable canonical board shapes=703
    right moves needing a Left response=20389
    right moves ending the clear budget=3085
    reachable states with no dry allowance=2
    budget class 1 states=546
    budget class 2 states=443
    budget class 3 states=385
    budget class 4 states=380
    budget class 5 states=380

集計値が同じでも勝ち応手が異なる反例（列番号0始まり）：

    heights=(0,1,1,0,0,0,0), r=1, dry=1, Right start=0, width=3, winning V columns=0,1
    heights=(0,1,0,0,1,0,0), r=1, dry=1, Right start=0, width=3, winning V columns=2,4

全assertを通過。正準化後の到達状態・盤面形状・全応手・反例を検証した。

注意：この圧縮方針は既存の必勝閉包を応手選択に使う。閉包判定を不要にした人間向けの短い戦略ではない。
