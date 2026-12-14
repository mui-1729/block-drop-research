# 5×5低占有高さの四条件評価と高二イベント出口のr=1即消去左手完全分類（A）

2026-12-13 JST。左V/S、右H/S、通常プレイ。占有高さ z=(z_1,...,z_5) と空き高さ x=5-z を区別する。先行 [r=0全域](two-phase-five-zero-clear-complete.md)、[高二イベント出口のr=0全左必勝手](two-phase-five-high-two-event-terminal-moves.md)、[任意二イベント出口405形](two-phase-five-arbitrary-two-event-image.md)、[コンパクト一手算術](two-phase-compact-direct-two-event-image.md) を使用する。

## 1. 低占有高さ全243形の四条件公式（A）

z_i∈{0,1,2} とし、安定性を仮定しない（r=0なので横4連が残ってよい）。A={i:z_i=2}, B={i:z_i>0}。Q(z)を右手番で左が勝つこととする。

Aが空なら Q(z) iff B非空。Aが非空なら Q(z) iff 以下の4含意が全て成立。

    A∩{1,2}≠∅ => 4∈A or (3∈A and 5∉A).
    A∩{4,5}≠∅ => 2∈A or (3∈A and 1∉A).
    A∩{2,3}≠∅ => 1∈A or B∩{4,5}≠∅.
    A∩{3,4}≠∅ => 5∈A or B∩{1,2}≠∅.

証明。A空の場合は既証min>=4公式により、全空き高さ5だけが右手番右勝ち。A非空なら空き高さmin=3。全7右手は合法。先行 [min=3の端S・内側S局所補題](two-phase-five-minimum-three.md) の空き高さを5-zへ置換する。

端S1が高さ2の占有列を覆うとき、その結果の空き高さ対は(1,1)。先行端Sのk=1条件が第1含意そのもの。S4の反転が第2含意。内側S2が高さ2占有列を覆うときはk=1条件が第3含意、S3の反転が第4含意。従って4含意は必要。

十分性：高さ2を覆わない内側Sはk=2または3で常に左勝ち。高さ2を覆わない端S1では、k=3なら常に左勝ち。k=2なら先行式は 3∈A または {4,5}⊆A または A∩{4,5}=∅。A非空かつA∩{1,2}=∅のもとでは最後の条件は3∈Aを含意。3∉Aと仮定するとA⊆{4,5}で非空となり、第2含意の右辺が偽なので矛盾。よってS1も左勝ち。S4も反転同様。

全Hについて、min=3の唯一の失敗は空き高さ(3,5,5,5,3)のH2、すなわち z=(2,0,0,0,2)。このzは第1含意を破るので除外済み。以上4含意が全7右手への左勝利を保証する。□

帰結：|A|=1なら A={3} かつ Bが左右両側に存在することが必要十分。|A|=2なら、A={1,3},{2,4},{3,5}は無条件に真、A={2,3}なら右側B非空、A={3,4}なら左側B非空、他は偽。4含意から直接得られる。これは固定列位置の集合式であり、局面別表や勝敗再帰を必要としない。

## 2. 高二イベント出口でr=1の全即消去左手（A）

入力は先行405形定理の高226形、すなわち各z_i∈{0,1,2,3}, max z=3, 零2個以上, 内部零あり。次の左手による最初の消去で残数0となる。消去を起こさない左手の評価は対象外。

### 2.1 高さ3を覆うS

高さ3と隣の高さvを覆う合法Sは、行3,4に置かれ、縦消去が必ず発生する。初期のどの列も高さ3以下なので行3,4の横消去は不能。最初の詰め後、高さ3側は0。v=3なら隣も0、v<3なら隣はv+2。残数1なので次の消去は行わない。

- v=3：Sが必勝手 iff Σz_i=7（対象対の外に唯一の高さ1がある）。外には高々1本の正列しかない。残った高さ0のみなら空盤面右勝ち、1なら第1節、2なら第1節の|A|=1条件が偽、3なら既証min=2で右勝ち。
- v=1：新規高さ3が残り、min=2で必ず右勝ち。
- v=0：高さ3が他に残ればmin=2で右勝ち。残らなければ新規高さ2を持つ低占有高さ語になり、第1節の4含意が必要十分。
- v=2：隣に高さ4が残る。高さ4となった列をjとする。必勝 iff j∈{1,2}で列4または5に元の高さ1がある、または j∈{4,5}で列1または2に元の高さ1がある。j=3なら必ず右勝ち。

最後の証明：高さ3と2の対象対のほかに正列は高々1本。高さ4となったjの空き高さが1、他はすべて2..5で高々1個だけが5未満。jが中央なら中央1公式の両側Pのうち少なくとも片側が(5,5)で失敗。jが端または内側なら既証min=1公式は反対の3/4列の空き高さが4以上かつ遠端対が(5,5)でないことを要求。これが記載条件に一致する。Sの対象対の他方は既に0（空き5）なので条件を満たす正列は必ず対象対外。□

### 2.2 Vの全即消去手

非空列への合法Vは高さ1/2の列へのVに限る。初期正列は高々3本で、Vは正列集合を増やさないので横消去不能。縦消去後も元の高さ3が残るのでmin=2により全て負け手。

空列へのVは縦消去を生じない。横消去 iff 初期に正列がちょうど3本あり、その3本とV列が連続4列をなす。V追加はコンパクト高さ3を作る。その4窓の最小正高さmを全4列から引き、残り列0は不変。元の高さ3からm>=1を引くので全占有高さは2以下。この出口が第1節の条件を満たすことと必勝手であることは同値。□

### 2.3 高さ3を覆わないSの全即消去手

対象隣接対I、t=max_{i∈I} z_i≤2 とする。各4窓JでIと交わる場合

    k_J=max(0,min(2,min_{j∈J\I} z_j−t)),
    p_i=max({k_J:i∈J}∪{0}),
    Z={i∈I:z_i=t and t=2}.

交わらないJのk_J=0。先行コンパクト一手算術により消去 iff Z非空またはmax p_i>0。消去後

    y_i=0 (i∈Z), それ以外 y_i=z_i+2[i∈I]−p_i.

t<=1なら最大追加占有高さ3。t=2の高さ2支持列は全消去、非支持列は元高さ0/1なので追加後高々3。従って全y_i<=3。max y=3なら既証min=2で必ず右勝ち。それ以外は第1節4含意で必要十分判定できる。予算切れのため追加横4連が残っても、第1節が安定性を仮定しないので適用できる。□

以上で高226形におけるr=1の**全即消去左手**を分類した。r=1で左が勝っても非消去初手しか必勝にならない形は存在するので、左手番全勝敗の公式とは区別する。

## 3. 独立実行検算

別Python列ビットマスク実装で、同期縦横4連削除・詰め・合法落下を実装。終端勝敗は実際の合法手再帰で計算した。以下は実行結果であり証明の根拠ではない。

- 先行高226形のr=0全左合法手1726件を再検算、不一致0。左手番勝181、右手番左勝0。172形で最小空き高さ2を覆うSが必勝。
- 第1節：3^5=243形、全件一致。正列3本以下の131形も別の集合個数別式で照合。
- 第2節：全226形の即消去V424手、即消去S748手、合計1172手。公式と独立再帰で不一致0。V必勝80（全て空列へのV。非空列へのV310手は全敗）、S必勝162（高さ3を覆う448手のうち68手が必勝）。少なくとも1つの即消去必勝手がある入力144形。
- r=1の通常左手番勝181ではなく179形。そのうち35形は非消去初手しか勝てない。右手番左勝58形。r=0とr=1の値を混同しない。

参考：高226形の両手番勝敗の独立探索集計（新しい解析証明ではない）。

| r | L | N | P | R |
|---|---:|---:|---:|---:|
|0|0|181|0|45|
|1|49|130|9|38|
|2|83|114|6|23|
|3|137|81|5|3|
|4|197|28|1|0|
|5|222|4|0|0|
|6|226|0|0|0|

r=5の右必勝は占有高さ(3,3,0,0,3),(3,2,0,0,3)とそれぞれの反転の4形。これは解析的分類の候補であって、本稿で証明したわけではない。

## 4. 再現用独立検算コード

```python
from itertools import product
from functools import lru_cache
from collections import Counter

@lru_cache(None)
def clear(b):
    d=[0]*5
    for i,v in enumerate(b):
        for j in range(2):
            m=15<<j
            if v&m==m: d[i]|=m
    for i in range(2):
        m=b[i]&b[i+1]&b[i+2]&b[i+3]
        for j in range(i,i+4): d[j]|=m
    if not any(d): return None
    return tuple((1<<(v&~m).bit_count())-1 for v,m in zip(b,d))

@lru_cache(None)
def raw(b,L):
    t=tuple(v.bit_length() for v in b)
    a=[]
    for k,h,name in ([(1,3,'V')] if L else [(3,1,'H')])+[(2,2,'S')]:
        for i in range(6-k):
            z=max(t[i:i+k])
            if z+h>5: continue
            m=((1<<h)-1)<<z
            a.append(((name,i),b[:i]+tuple(v|m for v in b[i:i+k])+b[i+k:]))
    return a

@lru_cache(None)
def W(b,r,L):
    for _,e in raw(b,L):
        j=r
        while j:
            c=clear(e)
            if c is None: break
            e=c; j-=1
        if W(e,j,not L)==L: return L
    return not L

def masks(z): return tuple((1<<v)-1 for v in z)

def lowq(z):
    A={i for i,v in enumerate(z,1) if v==2}
    B={i for i,v in enumerate(z,1) if v>0}
    if not A: return bool(B)
    return ((not A&{1,2} or (4 in A or (3 in A and 5 not in A))) and
            (not A&{4,5} or (2 in A or (3 in A and 1 not in A))) and
            (not A&{2,3} or (1 in A or bool(B&{4,5}))) and
            (not A&{3,4} or (5 in A or bool(B&{1,2}))))

def highS(z,i):
    a,b=z[i:i+2]
    if a==b: return sum(z)==7
    j=i+int(a==3); v=z[j]
    if v==1: return False
    if v==0:
        y=list(z)
        y[i:i+2]=[0 if a==3 else 2,0 if b==3 else 2]
        return max(y)<=2 and lowq(y)
    if v==2:
        far={3,4} if j in (0,1) else {0,1} if j in (3,4) else set()
        return any(z[k]==1 for k in far)
    raise ValueError

def first(z,name,i):
    k,h={'V':(1,3),'S':(2,2)}[name]
    I=set(range(i,i+k)); t=max(z[j] for j in I)
    p=[0]*5
    for u in range(2):
        J=set(range(u,u+4))
        if I&J:
            q=max(0,min(h,min(z[j] for j in J-I)-t))
            for j in J: p[j]=max(p[j],q)
    Z={j for j in I if z[j]==t and t+h>=4}
    if not Z and not any(p): return None
    return tuple(0 if j in Z else v+h*(j in I)-p[j]
                 for j,v in enumerate(z))

for z in product(range(3),repeat=5):
    assert lowq(z)==W(masks(z),0,False)

xs=[z for z in product(range(4),repeat=5)
    if max(z)==3 and z.count(0)>=2 and 0 in z[1:4]]
counts=Counter(); wins=set()
for z in xs:
    b=masks(z)
    for (name,i),e in raw(b,True):
        c=clear(e); y=first(z,name,i)
        assert y==(None if c is None else tuple(v.bit_count() for v in c))
        if y is None: continue
        counts[name]+=1
        if name=='S' and max(z[i:i+2])==3:
            flag=highS(z,i)
        elif max(y)==3: flag=False
        else:
            assert max(y)<=2
            flag=lowq(y)
        assert flag==W(c,0,False)
        counts[name+'_win']+=flag
        if flag: wins.add(z)
print(len(xs),counts,len(wins))
for r in range(7):
    print(r,Counter((W(masks(z),r,True),W(masks(z),r,False))
                    for z in xs))
```

## 5. 監査・限界

最新main d1ce37fの定理一覧と先行高列降下・低コンパクト切替、研究ブランチのr=0全域、任意二イベント像、高二イベント出口、短エポック、交互安全、片側整数転送を確認。先行調査で他4研究ブランチの関連差分も確認済み。本稿は既存ファイルを変更せず追加する。新しい定理は低占有高さの集合式およびr=1の即消去左手の完全分類。高226形のr=1の全必勝手・正残数全域・共有予算合成・厳密Conway値の完全公式は未完成。main統合条件は未達成。
