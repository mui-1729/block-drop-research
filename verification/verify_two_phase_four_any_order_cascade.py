"""Arbitrary-order first-cascade geometry and exact zero-cut verification.
Python 3.10+. Cell-set transitions; independent r=0 roof recursion.
"""
from functools import lru_cache
from itertools import product
from collections import Counter

N=4

def cells(c):
    return frozenset((i,j) for i,h in enumerate(c) for j in range(h))

def height(B):
    return tuple(sum(i==k for i,j in B) for k in range(N))

def roof(B):
    return tuple(max((j+1 for i,j in B if i==k),default=0) for k in range(N))

@lru_cache(None)
def event(B):
    dead=set()
    for k in range(N):
        row={(i,k) for i in range(N)};col={(k,j) for j in range(N)}
        if row<=B:dead|=row
        if col<=B:dead|=col
    return cells(height(B-dead)) if dead else None

@lru_cache(None)
def moves(B,t):
    res=[];hs=roof(B)
    for w in ((1,2) if t==0 else (2,3)):
        d=4-w
        for i in range(N-w+1):
            b=max(hs[i:i+w])
            if b+d<=N:
                res.append(('VSH'[w-1]+str(i+1), B|frozenset((k,j) for k in range(i,i+w) for j in range(b,b+d))))
    return tuple(res)

@lru_cache(None)
def paths(B):
    out=set()
    for m,Y in set(moves(B,0)+moves(B,1)):
        A=event(Y)
        if A is None:
            out.update(((m,)+p,x,Z) for p,x,Z in paths(Y))
        elif (X:=event(A)) is not None:
            out.add(((m,),height(X),B))
    return frozenset(out)

def origin(c):
    if sum(c)==1:return 'I'
    if sorted(c)==[0,0,1,2] and any(sorted(c[i:i+2])==[0,1] for i in range(3)):return 'II'
    if any(sorted(c[i:i+2])==[0,1] and sorted(c[:i]+c[i+2:]) in ([2,2],[2,3]) for i in range(3)):return 'III'
    return ''

@lru_cache(None)
def zwin(x,t):
    a=[]
    for w in ((1,2) if t==0 else (2,3)):
        for i in range(N-w+1):
            h=min(x[i:i+w])-(4-w)
            if h>=0:a.append(zwin(x[:i]+(h,)*w+x[i+w:],1-t))
    return (any if t==0 else all)(a)

@lru_cache(None)
def win(B,r,t):
    if r==0:return zwin(tuple(N-h for h in roof(B)),t)
    a=[]
    for _,Y in moves(B,t):
        k=r
        while k and (X:=event(Y)) is not None:
            Y=X;k-=1
        a.append(win(Y,k,1-t))
    return (any if t==0 else all)(a)

def main():
    counts=Counter();sequences=Counter();image=set();extra=[];cuts=set()
    for c in product(range(4),repeat=4):
        if min(c):continue
        P=paths(cells(c));k=origin(c);counts[k]+=1
        assert bool(P)==bool(k),(c,k,P)
        for p,x,B in P:
            pattern=''.join(m[0] for m in p);sequences[pattern]+=1;image.add(x)
            assert pattern in ('S','SS','SV','VS','HSV'),(c,p)
            if pattern=='HSV':
                assert sum(c)==1 and x==tuple(1-v for v in c)
                assert any(m==p[-1] for m,_ in moves(B,0))
                if c[0] or c[3]:
                    assert len(moves(B,0))==1 and not moves(B,1)
                    cuts.add(B)
                else:
                    assert len(moves(B,0))==2 and len(moves(B,1))==1
                    assert moves(B,1)[0] in moves(B,0)
                    _,Y=moves(B,1)[0]
                    assert height(event(Y)) in ((1,1,0,0),(0,0,1,1)) and event(event(Y)) is None
                extra.append((c,p,x))
            else:assert 1<=sum(x)<=2 and max(x)==1
    assert counts=={'':143,'I':4,'II':10,'III':18}
    assert sequences=={'S':18,'SS':8,'SV':12,'VS':12,'HSV':4}
    assert len(image)==14 and len(cuts)==2
    print('175 roots:',dict(counts),'paths:',dict(sequences),'image',len(image),'reflection',len({min(x,x[::-1]) for x in image}))
    print('extra paths:',sorted(extra))
    for c in ((0,1,1,1),(1,0,1,1)):
        for r in range(15):assert not win(cells(c),r,1),(c,r)
    for B in cuts:
        for r in range(1,18):
            assert not win(B,r,0) and win(B,r,1),(B,r)
    print('triple Q: 30 low-layer conditions; zero cut: 68 hand-turn conditions; all passed')
    print('cache:',win.cache_info())

if __name__=='__main__':main()
