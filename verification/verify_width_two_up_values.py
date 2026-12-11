"""Sanity checks of analytic 2x4 / 2x9 formulas and ordinary independent sums."""
from functools import lru_cache
nodes=[]; ids={}
def game(L=(),R=()):
    k=tuple(sorted(set(L))),tuple(sorted(set(R)))
    if k not in ids: ids[k]=len(nodes); nodes.append(k)
    return ids[k]
z=game();one=game([z]);star=game([z],[z]);up=game([z],[star]);D=game([one],[star]);C=[game([one],[one])]
@lru_cache(None)
def le(a,b):
    if a==b:return True
    return not any(le(b,x) for x in nodes[a][0]) and not any(le(x,a) for x in nodes[b][1])
def eq(a,b):return le(a,b) and le(b,a)
@lru_cache(None)
def add(a,b):
    if a>b:return add(b,a)
    if a==z:return b
    return game([add(x,b) for x in nodes[a][0]]+[add(a,x) for x in nodes[b][0]], [add(x,b) for x in nodes[a][1]]+[add(a,x) for x in nodes[b][1]])
@lru_cache(None)
def neg(a):return game([neg(x) for x in nodes[a][1]],[neg(x) for x in nodes[a][0]])
@lru_cache(None)
def mul(n,a):
    if n<0:return neg(mul(-n,a))
    return z if n==0 else add(a,mul(n-1,a))
for j in range(1,45):C.append(game([one],[C[-1]]))
# Explicit cell arrays, no mask transition.
def packed(a,b,h):return tuple(tuple([1]*k+[0]*(h-k)) for k in (a,b))
def settle(cols,r):
    h=len(cols[0])
    while r:
        rm=[set(),set()]
        for i,c in enumerate(cols):
            for y in range(h-3):
                if all(c[y:y+4]):rm[i].update(range(y,y+4))
        if not any(rm):break
        heights=[sum(v for y,v in enumerate(c) if y not in rm[i]) for i,c in enumerate(cols)]
        cols=packed(*heights,h);r-=1
    return cols,r
@lru_cache(None)
def raw(cols,r):
    if cols[0]>cols[1]:return raw(cols[::-1],r)
    h=len(cols[0]);t=[max([i+1 for i,v in enumerate(c) if v]+[0]) for c in cols]
    L=[];R=[]
    for i,k,d in [(0,1,3),(1,1,3),(0,2,2)]:
        y=max(t[i:i+k]);
        if y+d>h:continue
        c=[list(a) for a in cols]
        for j in range(i,i+k):c[j][y:y+d]=[1]*d
        p,q=settle(tuple(map(tuple,c)),r);v=raw(p,q)
        L.append(v)
        if k==2:R.append(v)
    return game(L,R)
checks=0
for j,c in enumerate(C):
    assert eq(c,add(one,add(mul(j,up),star if j%2==0 else z)));checks+=1
for r in range(21):
    assert eq(raw(packed(0,0,4),r),D if r==0 else C[0]);checks+=1
    assert eq(raw(packed(0,2,4),r),add(mul(r,up),star if r%2==0 else z));checks+=1
    assert eq(raw(packed(0,0,9),r),D if r==0 else C[2*r-2]);checks+=1
    if r>=2:
        assert eq(raw(packed(2,2,9),r),C[2*r-3]);assert eq(raw(packed(3,3,9),r),C[2*r-3]);checks+=2
        for a,b in [(0,2),(0,3)]:
            v=raw(packed(a,b,9),r);assert le(v,C[2*r-2]) and not le(C[2*r-2],v) and le(v,C[2*r-1]);checks+=3
# k+m up+e star sign / outcome, using ordinary sums only
for k in range(-3,4):
    for m in range(-8,9):
        for e in (0,1):
            v=add(mul(k,one),add(mul(m,up),star if e else z))
            got=(le(z,v),le(v,z))
            want=(True,False) if k>0 or (k==0 and (m>=2 or m==1 and not e)) else (False,True) if k<0 or (k==0 and (m<=-2 or m==-1 and not e)) else (True,True) if m==0 and not e else (False,False)
            assert got==want,(k,m,e,got,want);checks+=1
print(f'PASS: {checks} equality/order conditions; r=0..20, C_0..C_44; {len(nodes)} raw forms')
