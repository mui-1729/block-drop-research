"""Exact comparisons for the internal singleton H,S intermediate node.
Uses a bitmask short-game DAG and Conway's recursive order, no canonization.
"""
from functools import lru_cache

nodes=[]; ids={}
def game(L=(),R=()):
    key=(tuple(sorted(set(L))),tuple(sorted(set(R))))
    if key not in ids:
        ids[key]=len(nodes);nodes.append(key)
    return ids[key]
zero=game()

@lru_cache(None)
def le(a,b):
    return not any(le(b,l) for l in nodes[a][0]) and not any(le(r,a) for r in nodes[b][1])

@lru_cache(None)
def event(b):
    n=len(b);d=[0]*n
    for i,x in enumerate(b):
        v=x&(x>>1)&(x>>2)&(x>>3);d[i]=v|v<<1|v<<2|v<<3
    for i in range(n-3):
        v=b[i]&b[i+1]&b[i+2]&b[i+3]
        for j in range(i,i+4):d[j]|=v
    return tuple((1<<((x&~y).bit_count()))-1 for x,y in zip(b,d)) if any(d) else None

def moves(b,t):
    n=len(b)
    for w in ((1,2) if t==0 else (2,3)):
        h=4-w
        for i in range(n-w+1):
            a=max(x.bit_length() for x in b[i:i+w])
            if a+h>n:continue
            y=list(b)
            for j in range(i,i+w):y[j]|=((1<<h)-1)<<a
            yield tuple(y)

@lru_cache(None)
def z(x):
    n=len(x);a=[[],[]]
    for t,ws in enumerate(((1,2),(2,3))):
        for w in ws:
            for i in range(n-w+1):
                h=min(x[i:i+w])-(4-w)
                if h>=0:a[t].append(z(x[:i]+(h,)*w+x[i+w:]))
    return game(*a)

@lru_cache(None)
def g(b,r):
    if not r:return z(tuple(len(b)-i.bit_length() for i in b))
    a=[[],[]]
    for t in (0,1):
        for y in moves(b,t):
            s=r
            while s and (v:=event(y)) is not None:y=v;s-=1
            a[t].append(g(y,s))
    return game(*a)

if __name__=='__main__':
    B=(14,14,3,0)
    for r in range(1,16):
        Y=g((1,1,0,0),r-1);J=g(B,r);K=game([Y],[Y]);
        assert le(K,J)
        equal=le(J,K)
        assert equal==(r<=11),(r,equal)
        print(r,'equal' if equal else 'strict J>K',flush=True)
    print('Conway comparisons:',le.cache_info())
