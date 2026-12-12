# 5×5高二イベント出口の全左必勝手：局所述語への縮約（A）

2026-12-13。左V/S、右H/S、通常プレイ。先行 [任意安定5×5の二イベント出口405形](two-phase-five-arbitrary-two-event-image.md) のうち高さ3を含む226形を対象とする。二イベントの直後に残数0となった場合の全合法左手の勝敗を、一般5列公式をさらに簡約して決める。右手番は既証min=2により全て右勝ち。

## 1. 定義と主定理

占有高さをh、空き高さをx=(a,b,c,d,e)=5-hとする。対象集合は x_i∈{2,3,4,5}, min x=2, 5が2個以上, 内部3列に5が存在。V_i は第i列の高さを3減らし、S_i は第i,i+1列を min(x_i,x_(i+1))-2 に揃える。添字1始まり。以下の左手の条件はすべて必要十分であり、表にない合法手は負け手。鏡映も適用する。

### Vの条件

- V2、b=3：a=2 かつ min(c,d,e)=4。
- V2、b=4：a=2 かつ min(c,d,e)>=4 かつ (d,e)≠(5,5)。
- V3、c=3：左右の幅2ラベルが下記の許容対に属する。
- V3、c=4：左右の各対が{2,5}であり max(a,e)>=3。
- V4はV2の鏡映。V1,V5および高さ5への全Vは負け。

幅2ラベルは [5元合成](width-two-evaluation-monoid.md) の特殊化。m=min(u,v), M=max(u,v) とし m=2,M<5 なら s、m=2,M=5 またはm=3なら F、m=4なら B、m=5なら 0。順序を無視した許容対は

    (0,0), (0,B), (s,s), (s,F), (F,F), (F,B), (B,B).

### Sの条件

k=min(x_i,x_(i+1)) とする。
- S1, k=2：残る(c,d,e)に対し (c=e=3,d>=3) または min(c,d,e)=4。
- S2, k=2：a>=3 または min(d,e)>=4。
- S2, k=3：a=3 かつ {d,e}={2,5}。
- S3,S4はそれぞれS2,S1の鏡映。
- 他の合法Sは負け。

従って左手番勝利は上記述語を満たす手が一つ以上あることと同値。局面表も後続再帰も不要。右手番右勝ちの具体手は既証min=2戦略に従う。

## 2. 解析証明

使用する先行定理は [5列全域](two-phase-five-zero-clear-complete.md) と [分断公式](two-phase-zero-clear-four-and-split-five.md)。元の高さ2はVでは消えない。Sでk>=3なら元の高さ2は足跡外に残る。

Vで高さ5を減らしても連結min=2であり、q=偽。Vで高さ3を減らすと0仕切り。端Vなら幅4のmin=2なので偽。V2なら孤立aと幅3(c,d,e)。a>=3なら残る幅3のmin=2なので予備V公式でも偽。a=2なら予備Vなしであり、幅3右手番勝ちは両端3またはmin=4。元局面で5が2個以上なので、この幅3内に5が2個以上ある。両端3は不能、min=4だけが残る。V3なら左右の幅2の独立和なので5元演算を適用すると許容対がちょうど上記7対になる。

Vで高さ4を減らすと唯一の1が生じる。端Vでは残りに2があり端1公式が偽。V2では内側1公式により min(c,d,e)>=4 かつ (d,e)≠(5,5) が必要十分であり、元の2は必ずa。V3では中央1公式を用いる。左右のP述語のためどちらの対も(5,5)ではない。元の5が2個以上なので各対には5がちょうど1個。元の2も残る。片方の対の最小が2とすると、反対の対の最小が4ならA_0が偽、3なら反対側のA_1が最小2の対に適用され偽。よって両対の最小が2でなければならない。逆に両対が{2,5}なら両Kは真であり、残るH条件はmax(a,e)>=3のみ。鏡映で全Vを覆った。

Sでk>=4なら連結min=2が残り偽。k=2なら零対が生じる。端Sの残りは幅3単独なので記載の幅3公式そのもの。内側Sの残りは孤立列と幅2。孤立高さ>=3ならAが吸収する。孤立高さ2なら値0、残る幅2がBまたは0の場合だけq=真、すなわちmin>=4。

k=3なら対(1,1)が生じる。端Sは内側1公式の高3列に元の2が残り偽。内側S2は(a,1,1,d,e)。中央1公式のP(a,1)によりa>=3、P(d,e)により(d,e)≠(5,5)。元の2はd,eのどちらかに残るからmin(d,e)=2であり、残るKはA_0(1,a)なのでa=3が必要十分。元局面の5が2個以上という条件のため、Sの対象対に高々1個、aには0個であるから(d,e)のもう一方は5でなければならない。逆にa=3かつ{d,e}={2,5}なら全P,K,H条件が真。以上で全合法左手を覆う。□

## 3. 境界転送への帰結

r=2の合法着手が二イベントを起こし高い出口を作る場合、着手者が左なら右手番で右勝ちなのでその手を除去できる（既証）。着手者が右なら上記局所述語を満たす左手が存在しない場合に限り右必勝の境界選択である。この方向の必勝手判定を追加した。高い出口の評価には一般5列評価器を呼び出す必要がない。r>2で正予算が残るときや一イベント出口への拡張は主張しない。勝敗の同値であって任意Conway文脈での値の同値ではない。

## 4. 実行検算

独立の合法高さ手再帰で対象226形・両手番452条件、全合法左手1726条件を照合した。右開始左勝ち0、左開始左勝ち181、左開始右勝ち45。左の合法手分類の不一致0。左勝ち181形のうち172形はk=2のSで勝てる。残る9形は他の述語が必要。この個数は実行検算によるものであり、証明の根拠ではない。

再現用Python（検算のみ）：

```python
from itertools import product
from functools import lru_cache

def moves(x,L):
    if L:
        for i,v in enumerate(x):
            if v>=3:
                yield ('V',i),x[:i]+(v-3,)+x[i+1:]
    for k,h,name in [(2,2,'S')]+([] if L else [(3,1,'H')]):
        for i in range(6-k):
            m=min(x[i:i+k])
            if m>=h:
                yield (name,i),x[:i]+(m-h,)*k+x[i+k:]

@lru_cache(None)
def W(x,L):
    if L:
        return any(W(y,False) for _,y in moves(x,True))
    return all(W(y,True) for _,y in moves(x,False))

def lab(a,b):
    m,M=sorted((a,b))
    if m==2: return 's' if M<5 else 'F'
    if m==3: return 'F'
    if m==4: return 'B'
    if m==5: return '0'
    raise ValueError()

def rule(x,move):
    name,i=move
    a,b,c,d,e=x
    if name=='V':
        if x[i]==3:
            if i==2:
                u,v=lab(a,b),lab(d,e)
                return tuple(sorted((u,v))) in {
                    ('s','s'),('B','F'),('F','F'),('0','B'),
                    ('0','0'),('B','B'),('F','s')}
            if i==1: return a==2 and min(c,d,e)==4
            if i==3: return e==2 and min(a,b,c)==4
            return False
        if x[i]==4 and i==1:
            return a==2 and min(c,d,e)>=4 and (d,e)!=(5,5)
        if x[i]==4 and i==3:
            return e==2 and min(a,b,c)>=4 and (a,b)!=(5,5)
        if x[i]==4 and i==2:
            return (sorted((a,b))==[2,5] and
                    sorted((d,e))==[2,5] and max(a,e)>=3)
        return False
    m=min(x[i:i+2])
    if m==2:
        if i in (0,3):
            u,v,w=x[2:] if i==0 else x[:3]
            return (u==w==3 and v>=3) or min(u,v,w)==4
        z,u,v=(a,d,e) if i==1 else (e,a,b)
        return z>=3 or min(u,v)>=4
    if m==3 and i in (1,2):
        z,u,v=(a,d,e) if i==1 else (e,b,a)
        return z==3 and sorted((u,v))==[2,5]
    return False

xs=[x for x in product(range(2,6),repeat=5)
    if min(x)==2 and x.count(5)>=2 and 5 in x[1:4]]
n=0
for x in xs:
    assert not W(x,False)
    assert W(x,True)==any(rule(x,m) for m,y in moves(x,True))
    for m,y in moves(x,True):
        assert rule(x,m)==W(y,False),(x,m,y)
        n+=1
print(len(xs),sum(W(x,True) for x in xs),n)
# 226 181 1726
```

## 5. 研究範囲

指定min=2稿、全r=0稿、任意二イベント像、直接像、高予算稿、任意エポック長稿、分断エポック稿、最新main定理一覧、および他4研究ブランチの差分を確認。既存ファイルは変更しない。本稿は先行の一般評価式から特殊境界の局所最適手を簡約した解析的帰結であり、正残数全域の境界閉形式を完成させたものではない。一般合成の厳密Conway値も未完成。main統合条件は未達成。