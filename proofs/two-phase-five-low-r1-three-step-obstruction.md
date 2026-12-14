# 5×5低コンパクト残数1：三手切断の反例と安全長分布（C）

2026-12-13。先行高440形の三手評価を低179形に拡張する際の障害を独立Python列マスク計算で調査した。最新main d492c10 と研究ブランチの高境界公式・任意安定エポック定理を確認。以下は候補発見・反例検算であり、全低境界の解析証明ではない。

## 切断の定義
T_d(B,t) は最初の消去で通常r=0評価に移り、それ以前は交互OR/ANDを取る。ただし深さdの最後の手では非消去手を候補から除外する。空OR偽、空AND真。これは通常ゲームの合法手を削るため一般には正しくない。

全179安定コンパクト低高さ語についてT_3と通常r=1を比較。左先手は179件一致、右先手は4件不一致。反転を除く反例は占有高さ (0,0,0,0,2), (0,1,2,0,2)。いずれもT_3は左勝ち、通常ゲームは右勝ち。後者は最大非消去長3であり、長さ4の例外だけを修正しても不十分。三手目の非消去手を除外すること自体が問題である。

最大非消去長0,1,2,3,4の分布は左先手(26,17,51,63,22)、右先手(0,1,76,94,8)。四手非消去列の駒種は左始動 SHVH 16, SHVS 12, SHSH 2, SHSS 2、右始動 SVHS 12, SSHS 4。これらは実測であり構造定理の候補。

## 再現コード（実行済み）
```python
from itertools import product
from functools import lru_cache
from collections import Counter
@lru_cache(None)
def moves(b,L):
    out=[]
    for k,h in ([(1,3)] if L else [(3,1)])+[(2,2)]:
        for i in range(6-k):
            t=max(v.bit_length() for v in b[i:i+k])
            if t+h<=5:
                m=((1<<h)-1)<<t
                out.append(b[:i]+tuple(v|m for v in b[i:i+k])+b[i+k:])
    return out
@lru_cache(None)
def clear(b):
    d=[0]*5
    for i,v in enumerate(b):
        for m in (15,30):
            if v&m==m:d[i]|=m
    for i in range(2):
        m=b[i]&b[i+1]&b[i+2]&b[i+3]
        for j in range(i,i+4):d[j]|=m
    return tuple((1<<(v&~m).bit_count())-1 for v,m in zip(b,d)) if any(d) else None
@lru_cache(None)
def W(b,r,L):
    vals=[]
    for e in moves(b,L):
        c=clear(e) if r else None
        vals.append(W(c if c is not None else e,r-int(c is not None),not L))
    return any(vals) if L else all(vals)
@lru_cache(None)
def T(b,L,d):
    vals=[]
    for e in moves(b,L):
        c=clear(e)
        if c is not None:vals.append(W(c,0,not L))
        elif d>1:vals.append(T(e,not L,d-1))
    return any(vals) if L else all(vals)
@lru_cache(None)
def depth(b,L):
    return max([0]+[1+depth(e,not L) for e in moves(b,L) if clear(e) is None])
for L in (True,False):
    counts=Counter();bad=[]
    for z in product(range(3),repeat=5):
        if not all(0 in z[i:i+4] for i in range(2)):continue
        b=tuple((1<<v)-1 for v in z)
        counts[depth(b,L)]+=1
        if T(b,L,3)!=W(b,1,L):bad.append(z)
    print(L,counts,bad)
```

次は右始動の三手非消去を局所構造で分類し、切断の偽陽性を解析的に排除する。全残数・合成は未完成。既存ファイルを変更しない。
