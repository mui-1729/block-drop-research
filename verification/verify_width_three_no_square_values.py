from functools import lru_cache
from fractions import Fraction

# Intern short game trees; equality is checked by Conway's order, not tree identity.
nodes=[]
ids={}
def game(L=(),R=()):
    key=(tuple(sorted(set(L))),tuple(sorted(set(R))))
    if key not in ids:
        ids[key]=len(nodes); nodes.append(key)
    return ids[key]
ZERO=game()
@lru_cache(None)
def ge(x,y):
    return not any(ge(y,r) for r in nodes[x][1]) and not any(ge(l,x) for l in nodes[y][0])
@lru_cache(None)
def number(v):
    v=Fraction(v)
    if v==0: return ZERO
    if v.denominator==1:
        return game((number(v-1),),()) if v>0 else game((),(number(v+1),))
    d=Fraction(1,v.denominator)
    return game((number(v-d),),(number(v+d),))
@lru_cache(None)
def board(x):
    L=[];R=[]
    for k in (1,2,3):
        for i in range(len(x)-k+1):
            z=min(x[i:i+k])-(4-k)
            if z<0: continue
            y=board(x[:i]+(z,)*k+x[i+k:])
            if k<=2:L.append(y)
            if k>=2:R.append(y)
    return game(L,R)
@lru_cache(None)
def tower(j,k):
    return game((number(k) if j==0 else tower(j-1,k),),(ZERO,))
def formula(x):
    t=sum(a//3 for a in x)
    exits=[a//3 for a in x if a%3==0]
    if not exits:return number(Fraction(-1,2**t))
    p=min(exits)
    return tower(p-1,t-p)
if __name__=='__main__':
    total=0
    samples=[(a,1,c) for a in range(1,61) for c in range(1,61)]
    samples += [(1,b,1) for b in range(2,61)]
    for s in samples:
        x=board(s); y=formula(s)
        assert ge(x,y) and ge(y,x),(s,x,y)
        total+=1
    order=0
    for j in range(15):
        for k in range(16):
            for l in range(16):
                assert ge(tower(j,k),tower(j,l))==(k>=l),(j,k,l)
                order+=1
    print(f'no-square width-three equality checks={total}, tower order checks={order}, mismatches=0; nodes={len(nodes)}')
