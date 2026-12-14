# 横4列窓・行区間容量による無消去長上界（A）

2026-12-13。先行 [列容量上界](two-phase-column-capacity-epoch-bound.md) を強化する。任意安定生盤面、n=4,5、正残数。列マスク b_i、上端 t_i、追加セル数 a_i、先行容量 c_i を用いる。行は0始まり。

## 定理
任意の連続4列窓 J と行区間 I=[l,u) に対して、無消去手順の追加セル数は
```
sum_{i in J} max(0,a_i - o_i(I)) <= 3|I| - sum_{i in J} popcount(b_i & mask(I))
o_i(I) = n-t_i - max(0,u-max(l,t_i)).
```
を満たす。先行整数計画に全区間の不等式を追加した最大手数 U' は真の最大無消去長以上、旧容量上界 U 以下。

証明：新セルは初期上端以上にしか置けない。I外の利用可能セルは o_i 個なので I内の新セルは少なくとも max(0,a_i-o_i) 個。安定性により各行のJ内の占有数は3以下。初期占有数を引いて合計すれば不等式を得る。各手順の使用回数が新旧制約を満たすので上界成立。□

補助変数 y_{i,I}>=0, y_{i,I}>=a_i-o_i を導入し線形整数計画にできる。任意の行部分集合にも同じ証明が成立するが、今回は連続区間のみ検算した。途中の追加数は非減少なので最終制約を満たす使用回数の任意の交互順序は途中制約も満たす。したがって容量パッキングによる最大化と整数計画は同値。実際の着地順序や盤面生成は不要。

## 厳密改善例
4×4の列マスク (0,3,3,3)、右手番。旧U=2、新U'=1、真の長さ1。初期占有高さ(0,2,2,2)、容量(3,1,1,1)。旧制約で二手可能なのは右H2と左V1の組だけ（右Sは不能、H1ならV1容量不足）。この組は上2行 [2,4) に右Hの3セルと左Vの少なくとも1セルを要求するが、より強く区間 [2,3) だけではVの強制を得られない。全行区間 [0,4) では初期6+追加6=12で等号。区間 [0,2) は初期6セルで飽和し、V1は高さ3の追加に対し区間外が2セルしかないため少なくとも1セルを要求し矛盾。右H2単独は合法非消去なので真の長さ1。

## 独立実行検算
Pythonで全安定コンパクトと固定seed42の各3000マスク候補を生成、安定なものの両手番を検査（重複含む）。列マスクによる合法着地と縦横4連判定で真の最大長を計算。旧新とも一様上界を適用する前の純容量上界を比較した。

|n|条件|新上界が旧より小|旧が真値一致|新が真値一致|新=0|
|---|---:|---:|---:|---:|---:|
|4|4146|115|3438|3551|2912|
|5|3696|485|1872|2032|1694|

全7842条件で真値<=新<=旧。不一致0。5×5の改善例 (0,0,0,1,0) 右手番は真4、旧6、新5（一様コンパクト上界4を併用すると改善なし）。このため上表は既存の全上界併用に対する改善率ではない。

再現用の核心（b は列マスク、n=len(b)、l は左手番真）：
```python
from functools import lru_cache
def bound(b,l,strong):
    n=len(b)
    t=tuple(x.bit_length() for x in b)
    c=tuple(min(n-y,n-1-x.bit_count()) for x,y in zip(b,t))
    constraints=[]
    for i in range(n-3):
        for lo in range(n):
            for hi in range(lo+1,n+1):
                mask=((1<<(hi-lo))-1)<<lo
                cap=3*(hi-lo)-sum((x&mask).bit_count() for x in b[i:i+4])
                outside=tuple(n-y-max(0,hi-max(lo,y)) for y in t[i:i+4])
                constraints.append((i,cap,outside))
    @lru_cache(None)
    def f(d,l):
        if strong and any(sum(max(0,c[i+j]-d[i+j]-o)
            for j,o in enumerate(out))>cap for i,cap,out in constraints):
            return -100
        best=0
        for w,h in ([(1,3),(2,2)] if l else [(3,1),(2,2)]):
            for i in range(n-w+1):
                if w==1 and b[i]: continue
                if min(d[i:i+w])<h: continue
                e=d[:i]+tuple(x-h for x in d[i:i+w])+d[i+w:]
                best=max(best,1+f(e,not l))
        return best
    return f(c,l)
```
真値検算は先行稿と同じ合法落下再帰を使用。候補は itertools.product((0,1,3,7),repeat=n) と random.Random(42) の randrange(1<<n) を各列3000組。

## 範囲
main d492c10 の定理一覧、min=2、先行列容量稿、他4研究ブランチの差分を確認。新規ファイルのみ。これは局所評価深さの安全な上界であって勝敗値・Conway値ではない。正残数全域の簡潔な評価・合成は未完成。main統合なし。
