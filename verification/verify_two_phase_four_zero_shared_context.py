"""Reproduce the zero-value shared-budget counterexamples.

Two independent evaluators: raw cell masks with global compaction for shared
budgets, and short-game order on empty-height words for budget zero.
"""
from functools import lru_cache
from fractions import Fraction

def mask(s): return tuple((1<<int(x))-1 for x in s)
@lru_cache(None)
def moves(b,L):
    out={}
    for k,h,t in ([(1,3,'V')] if L else [(3,1,'H')])+[(2,2,'S')]:
        for i in range(len(b)-k+1):
            z=max(v.bit_length() for v in b[i:i+k])
            if z+h<=4:
                m=((1<<h)-1)<<z
                out[t+str(i+1)]=b[:i]+tuple(v|m for v in b[i:i+k])+b[i+k:]
    return out
@lru_cache(None)
def dels(b):
    d=[15 if v==15 else 0 for v in b]
    for i in range(len(b)-3):
        m=b[i]&b[i+1]&b[i+2]&b[i+3]
        for j in range(i,i+4):d[j]|=m
    return tuple(d)
@lru_cache(None)
def step(bs,r):
    while r:
        ds=tuple(dels(b) for b in bs)
        if not any(any(d) for d in ds):break
        bs=tuple(tuple((1<<(v&~m).bit_count())-1 for v,m in zip(b,d)) for b,d in zip(bs,ds))
        r-=1
    return bs,r
@lru_cache(None)
def W(bs,r,L):
    for j,b in enumerate(bs):
        for e in moves(b,L).values():
            f,s=step(bs[:j]+(e,)+bs[j+1:],r)
            if W(f,s,not L)==L:return L
    return not L
def outcome(bs,r):
    return {(False,False):'R',(True,True):'L',(True,False):'N',(False,True):'P'}[W(bs,r,True),W(bs,r,False)]

@lru_cache(None)
def ropts(x,L):
    a=[]
    for k,h in ([(1,3)] if L else [(3,1)])+[(2,2)]:
        for i in range(len(x)-k+1):
            t=min(x[i:i+k])
            if t>=h:a.append(x[:i]+(t-h,)*k+x[i+k:])
    return a
nodes=[];ids={}
def mk(l=(),r=()):
    k=(tuple(sorted(set(l))),tuple(sorted(set(r))))
    if k not in ids:ids[k]=len(nodes);nodes.append(k)
    return ids[k]
zero=mk();star=mk([zero],[zero])
@lru_cache(None)
def num(n):
    if not n:return zero
    if n.denominator==1:return mk([num(n-1)],[]) if n>0 else mk([],[num(n+1)])
    return mk([num(n-Fraction(1,n.denominator))],[num(n+Fraction(1,n.denominator))])
@lru_cache(None)
def le(a,b):
    return not any(le(b,x) for x in nodes[a][0]) and not any(le(x,a) for x in nodes[b][1])
@lru_cache(None)
def add(a,b):
    return mk([add(x,b) for x in nodes[a][0]]+[add(a,y) for y in nodes[b][0]],
              [add(x,b) for x in nodes[a][1]]+[add(a,y) for y in nodes[b][1]])
@lru_cache(None)
def G(x):
    return mk([G(y) for y in ropts(x,True)],[G(y) for y in ropts(x,False)])
def gv(s):return G(tuple(map(int,s)))
T=mk([num(Fraction(1))],[num(Fraction(-1))])
A,B,C=map(mask,('0203','0023','002'))
def play(bs,r,L,i,m):
    b=moves(bs[i],L)[m]
    return step(bs[:i]+(b,)+bs[i+1:],r)
def roofs(bs):return tuple(''.join(str(4-v.bit_length()) for v in b) for b in bs)

assert outcome((A,),1)==outcome((B,),1)=='P'
assert outcome((C,),1)=='N'
assert outcome((A,C),1)=='N' and outcome((B,C),1)=='R'
for z in ('4241','424'):
    assert le(gv(z),T) and le(T,gv(z))
assert le(add(T,T),zero) and le(zero,add(T,T))
for z in ('4311','3411','4222','442','4241','222','4421','431','341','2221','424'):
    assert le(gv(z),T),z
    for y in ropts(tuple(map(int,z)),True):
        assert all(not ropts(w,True) for w in ropts(y,True)),(z,y)
for X in (A,B):
    for L in (True,False):
        f,r=play((X,C),1,L,1,'S2')
        assert r==0 and roofs(f)==(('4241' if X==A else '4421'),'424')
        if X==A or not L:
            assert W(f,r,not L)==L
cert={
(0,'V1'):(0,'H1',('4311','442')),
(0,'V2'):(0,'H1',('3411','442')),
(0,'S1'):(0,'H2',('4222','442')),
(0,'S2'):(1,'S1',('4241','222')),
(1,'V1'):(1,'H1',('4421','431')),
(1,'V2'):(1,'H1',('4421','341')),
(1,'S1'):(0,'S2',('4241','222')),
(1,'S2'):(0,'S1',('2221','424')),
}
assert set(cert)=={(i,m) for i,b in enumerate((B,C)) for m in moves(b,True)}
for (i,m),(j,n,z) in cert.items():
    f,r=play((B,C),1,True,i,m)
    g,s=play(f,r,False,j,n)
    assert s==0 and roofs(g)==z,(i,m,roofs(g))
    assert le(add(gv(z[0]),gv(z[1])),zero)
    assert not W(g,s,True)
print('single A B C:',*[outcome((x,),1) for x in (A,B,C)])
print('shared AC BC:',outcome((A,C),1),outcome((B,C),1))
print('2 exact T, 11 bounds, 4 shared S2 transitions, 8 exhaustive left-first reply certificates; all passed')
print('winning recursion cache:',W.cache_info())

assert outcome((A,B),1)=='N' and outcome((B,B),1)=='R'
for L in (True,False):
    f,r=play((A,B),1,L,1,'S2')
    assert r==0 and roofs(f)==('4241','4241') and W(f,r,not L)==L
f,r=play((B,B),1,False,0,'S2')
assert r==0 and roofs(f)==('4241','4421') and not W(f,r,True)
cert2={'V1':(0,'H1',('4311','4421')),
       'V2':(0,'H1',('3411','4421')),
       'S1':(0,'H2',('4222','4421')),
       'S2':(1,'S1',('4241','2221'))}
assert set(cert2)==set(moves(B,True))
for m,(j,n,z) in cert2.items():
    f,r=play((B,B),1,True,0,m)
    g,s=play(f,r,False,j,n)
    assert s==0 and roofs(g)==z and not W(g,s,True)
    assert le(add(gv(z[0]),gv(z[1])),zero)
assert le(gv('4421'),T) and not le(T,gv('4421'))
print('pair outcomes:',outcome((A,B),1),outcome((B,B),1))
print('strict lower tail value B0 < T, all 7 strategy transitions passed')
print('combined winning recursion cache:',W.cache_info())
