# 5×5高二イベント出口 r=1 の全左手評価：三手非消去の二型と即消去応手への縮約（A）

2026-12-13 JST。左V/S、右H/S、通常プレイ。入力は [任意二イベント出口405形](two-phase-five-arbitrary-two-event-image.md) の高226形、すなわちコンパクト占有高さ z∈{0,1,2,3}^5、max z=3、零2個以上、内部零あり。前稿 [r=1即消去左手](two-phase-five-low-occupancy-four-conditions-and-r1-direct-left.md) は1172件の即消去左手を分類した。本稿は残る554件を表なしで分類する。添字1始まり、行は底0。

## 1. 公式

生盤面Bの合法手後の未消去盤面を E とする。C(E) は4連がある場合に限り定義される第1イベント後のコンパクト盤面。P0,Q0は [r=0全域解析式](two-phase-five-zero-clear-complete.md) の左手番・右手番左勝ち評価（上端空き高さを使用）。次を定義する。

    I(B) = OR_{左合法手 E で C(E) 定義} Q0(C(E))
    J(B) = AND_{右合法手 E}
              ( P0(C(E))  if C(E) 定義
                I(E)      otherwise )

空ORは偽、空ANDは真。任意の高226形からの非消去左初手B'について、その初手が必勝手であることと J(B')=真が同値。よって全合法左初手に対し、即消去ならQ0(C(E))、非消去ならJ(E)を使えばよい。後者は右の一手と左の即消去応手候補までの局所計算で終わり、正残数の再帰は不要。これにより高226形のr=1左手番勝敗と全必勝手を決定する。

## 2. 非消去手列の構造定理

最初の左手が非消去Vの場合、右非消去応手はSのみであり、その後の左手は全て消去手（合法手が存在しない場合もある）。最初の左手が非消去Sの場合、右非消去応手はHのみ。さらに第三手の左手も非消去となるのは、鏡映を除き以下の二型のみ。

    A: z=(0,0,a,b,3), (a,b)=(0,0),(0,1),(0,2),(1,0)
       S1,H1,S3
    B: z=(a,0,0,0,3), a=0,1
       S3,H1,S1

この2型の計12手列（反転含む）は全て実現可能。

### 2.1 初手V

コンパクト入力の非消去Vは空列に置くしかない。その後もコンパクトで高さ3が2本以上。Hが高さ3を覆えば支持列の縦4連、覆わなければ残る連続3列を使うしかなく、高さ3の列の少なくとも一方が足跡に隣接するため横4連。従って右の非消去手は高さ3を避け、最大支持高さt<=1のSに限る。

2本以上の高さ3とSの2列を除くと高々1列しか残らない。左の非消去Vは空列へのVに限り、そのような列があればSの行t,t+1と既存高さ3の2列を合わせた全5列の横4連を作る。左Sが前Sと交差すれば、前Sの上端t+2に重なり縦4連、または前S外のコンパクト高さ3が支持して縦消去。交差しないSは高さ3の列を含むので縦消去。よって第三手は非消去にならない。

### 2.2 初手S

コンパクト入力の非消去Sの支持高さtは0/1。元の高さ3の列は足跡外に残る。右Sが前Sと交差すれば同じ支持上端に積む縦4連、または外部コンパクト高さ3で縦消去。交差しない右Sは高さ3を覆うなら縦消去、覆わないなら支持高さ0/1の二つのS行帯が交差し、4列のSと残る高さ3の列を合わせ横5連。従って非消去右手はHのみ。

Hは前Sと交差する（交差しなければ補集合の3列に高さ3が入る）。着地行hは2または3。h=3の場合、Hが前Sの充実支持列に触れると縦消去となるので、前Sはt=1でHはその非支持列だけを覆う。Hの足跡3列以外は前Sの充実支持列と元の高さ3の列であり、いずれもコンパクト高さ3。Hの列は上端4。従って左Vはどこにも置けず、SはHを避けた2列に限られ、もし合法なら縦消去。

残るh=2の場合、t=0で最初のSは空の対に置いた。Hは高さ3を覆わず、隣接した外部高さ3があれば横4連になるので端のH（鏡映によりH1）で、元の高さ3は反対端の第5列のみ。第4列は元高さ<=2。第三手の非消去Vは空列に限られるが、空列が残るなら第4列だけであり、そこへのVはH1の行2と第5列を結び横5連。第三手の非消去Sは第5列、ならびに前SとHの共通列（充実高さ3）を避けなければならない。H列に元の高さ2がある場合も充実高さ3なので避ける。

- 前SがS1なら第三SはS3に限る。z1=z2=0、z3<=1、z4<=2。初手の安定性からz3,z4は同時に正でない。従って型A。
- 前SがS2なら使用可能な列は1,4だけで非隣接。
- 前SがS3なら第三SはS1に限る。z3=z4=0、z1,z2<=1。初手の安定性からz2=0（第2〜5列の底横4連を避ける）。従って型B。

型Aの最終マスクは (7,7,(2^a−1)|28,(2^b−1)|24,7)、型Bは ((2^a−1)|28,28,7,3,7)。ここで | はビット和。指定のa,bでは縦横4連がなく、各手の着地も合法なので十分性が成立する。以上で二型の必要十分性を証明した。□

## 3. 例外を消去応手だけに縮約する証明

J(B')真なら右の任意の初手が即消去で左勝ち、または左に即消去必勝応手があるので十分。必要性については、右が非消去だった場合に左の非消去応手が存在するのは第2節の2型のみ。

型Aでa=0の場合、右はH1ではなくS1を置ける。先の空対Sを同じSで重ねて縦4連消去し、他に消去は生じず元のコンパクト z=(0,0,0,b,3) に戻す。r=0の左手番でこれは右勝ち（[高二イベント出口全左手公式](two-phase-five-high-two-event-terminal-moves.md) に空き高さ(5,5,5,5−b,2)を代入。どの必勝手条件も満たさない）。したがって最初の左S1は負け手であり、第三手に非消去応手を考慮する必要がない。

型Aでa=1,b=0の場合、S1,H1後の列マスクは(7,7,5,0,7)。左V4は行0と行2を全列消去し、コンパクト高さ(1,1,0,1,1)を作る。これはr=0の空き高さ最小4かつ全5でないのでQ0真。従って既にIが真であり、第三手の非消去応手は勝敗判定に不要。

型Bでa=0の場合、右は先のS3をS3で重ねて消去し元のz=(0,0,0,0,3)に戻せる。上記と同様にP0偽。型Bでa=1の場合、右S1は行1,2に置かれ、行1の全5列が横消去され、詰め後高さ(2,1,1,1,2)になる。空き高さ(3,4,4,4,3)の左手番は [r=0全域稿](two-phase-five-zero-clear-complete.md) 第3節の中央H後述語 (u,4,4,4,v) によりP0偽。したがってどちらも最初の左S3は負け手である。

すべての第三手非消去例外について、即消去応手が既に勝つか、別の右手で最初の左手が負けることを証明した。これ以外では全左応手が消去手なのでIが必要十分。よってJ(B')は必要十分。□

## 4. 検算と数値

独立Python列マスク合法手生成・同期縦横消去・詰め・通常勝敗再帰を実行。前稿の即消去分類1172件も再実行し不一致0。今回の非消去左初手554件にJを適用し不一致0。

    非消去V 398手 (勝62、負336)
    非消去S 156手 (勝36、負120)
    二手非消去 L V,R S:64
    二手非消去 L S,R H:40
    三手非消去 12列、上記二型と完全一致
    四手非消去 0
    高226形の左手番勝179、即消去必勝手なしで勝35

ここで計算は独立検算であり、証明は第2,3節の幾何・局所応手による。JのQ0,P0は検算時だけ独立再帰で計算した。実使用では既存のr=0解析式を適用する。右初手非消去についても探索したところ、即消去左必勝応手のみでは16件を取りこぼす（全て右H初手）。右手番全域の簡約は別途必要。

## 5. 再現コード（検算専用）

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
def moves(b,L):
    t=tuple(v.bit_length() for v in b); out=[]
    for k,h,n in ([(1,3,'V')] if L else [(3,1,'H')])+[(2,2,'S')]:
        for i in range(6-k):
            z=max(t[i:i+k])
            if z+h<=5:
                m=((1<<h)-1)<<z
                out.append((n+str(i+1),b[:i]+tuple(v|m for v in b[i:i+k])+b[i+k:]))
    return out

@lru_cache(None)
def W(b,r,L):
    for _,e in moves(b,L):
        j=r
        while j:
            c=clear(e)
            if c is None: break
            e=c;j-=1
        if W(e,j,not L)==L: return L
    return not L

def I(b):
    return any(W(c,0,False) for _,e in moves(b,True)
               if (c:=clear(e)) is not None)
def J(b):
    return all(W(c,0,True) if (c:=clear(e)) is not None else I(e)
               for _,e in moves(b,False))

xs=[z for z in product(range(4),repeat=5)
    if max(z)==3 and z.count(0)>=2 and 0 in z[1:4]]
counts=Counter(); pairs=Counter(); triples=set(); only=0; rights=Counter()
for z in xs:
    b=tuple((1<<v)-1 for v in z)
    direct=I(b); safe=False
    for n,e in moves(b,True):
        if clear(e) is not None: continue
        assert J(e)==W(e,1,False),(z,n)
        counts[n[0],J(e)]+=1
        safe|=J(e)
        for m,f in moves(e,False):
            if clear(f) is not None: continue
            pairs[n[0],m[0]]+=1
            for k,g in moves(f,True):
                if clear(g) is not None: continue
                triples.add((z,n,m,k))
                assert not any(clear(h) is None for _,h in moves(g,False))
    assert (direct or safe)==W(b,1,True)
    only+=safe and not direct
    for n,e in moves(b,False):
        if clear(e) is None: rights[n[0],I(e),W(e,1,True)]+=1
expected=set()
for a,b in [(0,0),(0,1),(0,2),(1,0)]:
    expected.add(((0,0,a,b,3),'S1','H1','S3'))
for a in [0,1]:
    expected.add(((a,0,0,0,3),'S3','H1','S1'))
expected|={(z[::-1], 'S'+str(5-int(n[1])), 'H'+str(4-int(m[1])),
           'S'+str(5-int(k[1]))) for z,n,m,k in list(expected)}
assert triples==expected
assert only==35
print(counts,pairs,len(triples),only,rights)
```

## 6. 範囲・監査

最新main 4bd90aa の定理一覧（低コンパクト帰還・境界商等）、研究ブランチのr=0全域・高二イベント出口・r=1即消去左手稿、他4研究ブランチの差分を確認。既存ファイルの上書きなし。高226形のr=1左手番の全勝敗・必勝手評価を完成したが、同族の右手番、他のコンパクト境界、全正残数の評価・厳密Conway値・共有資源の合成は未完成。main統合条件未達成。
