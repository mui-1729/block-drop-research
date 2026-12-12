# 5×5任意安定盤面のエポック上界：初期占有数による改善

2026-12-12。前稿 [任意安定盤面の上界5](two-phase-five-arbitrary-stable-epoch-five.md) と main のコンパクト起点上界4を使用する。底bit0、通常交互手番、正残数。

## 解析定理

初期占有数 q>=5 なら無消去着手は高々4回。さらに、Sを含まない5手の無消去列は q>=4 では不可能。

証明：安定盤面の占有数は高々20。5手中のS数をsとすると q+15+s<=20。q>=6は直ちに排除、q=5ならs=0。従って後半の主張を示せばよい。

Sなしの5手は3V+2Hまたは2V+3H。非消去Vは空列に限られ、HがV列に触れるならVより後で着地行4、従って全Hの最後でなければならない（中央列が満列になるため）。3Vの場合は最初のHが3本のV列を避ける必要があり不可能。

2Vの場合、最初の2HはV列を避けた同一の連続3列に置かれる。初期占有はこの3列だけに存在する。最初のHの着地行をtとすると次のHはt+1。3回目のHが合法であるため t+1<=3、すなわちt<=2（全Hが中央列を共有する）。もし初期占有数が4以上なら3列のいずれかに2セル以上がある。その列の初期上端はt以下なのでt=2かつ底2セルが埋まる。最初の2Hが行2,3を埋めて縦4連を作る。矛盾。□

## より強い有限観察（解析証明未完成）

独立Python列マスク探索で q=0..5 の全安定入力と両手番について、5手の交互無消去列の存在を確認した。q>=6は占有数だけで排除できる。結果：

| q | 5手可能な入力・手番対数 |
|---|---:|
|0|0|
|1|6|
|2|0|
|3|0|
|4|0|
|5|0|

6対は、唯一の初期セルが底0始まり行2、列2/3/4のいずれかにあり、開始手番は任意の場合に限る。前稿の反例とその鏡映以外に中央セルの例もある。中央セル例は初期(0,0,4,0,0)、左先手S1,H1,V4,H1,V5、最終(27,27,28,7,7)。右先手ならS1,V4,H1,V5,H1で同じ最終盤面。各手合法で最終盤面に4連がないため、全途中盤面も安定。

q=2..4の排除と例外6対の必要性は有限検算による観察であり、解析定理とは区別する。次の課題はSを含む5手を幾何学的に分類してこの観察を証明すること。これが成立すれば任意安定入力のほぼ全域でコンパクト起点と同じ深さ4の境界評価が使える。

## 再現用独立検算

下記Pythonを実行した。探索は反例発見・照合のみで、上の解析定理には不要。

```python
from itertools import combinations
from functools import lru_cache
@lru_cache(None)
def stable(b):
    return not (any(x & (x>>1) & (x>>2) & (x>>3) for x in b)
        or any(b[i]&b[i+1]&b[i+2]&b[i+3] for i in range(2)))
@lru_cache(None)
def go(b,L,k):
    if not k: return True
    if sum(x.bit_count() for x in b)+3*k>20: return False
    for w,h in ([(1,3),(2,2)] if L else [(3,1),(2,2)]):
        for i in range(6-w):
            t=max(x.bit_length() for x in b[i:i+w])
            if t+h>5: continue
            c=list(b)
            for j in range(i,i+w): c[j]|=((1<<h)-1)<<t
            c=tuple(c)
            if stable(c) and go(c,not L,k-1): return True
    return False
for q in range(5,-1,-1):
    count=0
    for cells in combinations(range(25),q):
        b=[0]*5
        for x in cells: b[x//5]|=1<<(x%5)
        b=tuple(b)
        if stable(b):
            for L in [True,False]:
                if go(b,L,5):
                    count+=1
                    print(b,L)
    print(q,count)
    go.cache_clear()
    stable.cache_clear()
```

最新mainの高さ3降下ランクを確認した。今回の結果は任意穴付き入力の最初の消去までの深さに関するものであり、コンパクト境界の高残数勝敗・合成・厳密値の問題は未解決。既存ファイルは変更していない。
