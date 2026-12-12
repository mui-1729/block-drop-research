"""Check the finite certificates for up-growth; optional threshold discovery.
Run: python verification/verify_two_phase_up_growth.py 4
     python verification/verify_two_phase_up_growth.py 5
Add --scan for the larger finite exploratory grid.
"""
from functools import lru_cache
from itertools import product
import sys
n=int(sys.argv[1])
assert n in (4,5)
a=15 if n==4 else 6
sigma=1 if n==4 else -1
win=n==5
def canon(B):return min(B,B[::-1])
def compact(c):return tuple((1<<v)-1 for v in c)
@lru_cache(None)
def clear(B):
    d=[0]*n
    for i,v in enumerate(B):
        z=v&(v>>1)&(v>>2)&(v>>3)
        d[i]=z|(z<<1)|(z<<2)|(z<<3)
    for i in range(n-3):
        z=B[i]&B[i+1]&B[i+2]&B[i+3]
        for j in range(i,i+4):d[j]|=z
    if not any(d):return None
    return canon(compact(tuple((v&~z).bit_count() for v,z in zip(B,d))))
@lru_cache(None)
def edges(B,p,zero):
    t=tuple(v.bit_length() for v in B);out=[]
    for k in ((1,2) if p==0 else (2,3)):
        for i in range(n-k+1):
            b=max(t[i:i+k]);h=4-k
            if b+h>n:continue
            E=canon(B[:i]+tuple(v|(((1<<h)-1)<<b) for v in B[i:i+k])+B[i+k:])
            if zero:
                out.append((canon(compact(tuple(v.bit_length() for v in E))),0,None))
                continue
            C=clear(E)
            if C is None:out.append((E,0,None))
            else:
                D=clear(C)
                out.append((C,1,None) if D is None else (D,2,C))
    return tuple(set(out))
def flip(p,e):return e^int((p==1)==(sigma>0))
@lru_cache(None)
def W(B,r,p,m,e):
    def children():
        for E,d,C in edges(B,p,r==0):
            yield W(C if d==2 and r==1 else E,max(0,r-d),1-p,m,e)
        if m:yield W(B,r,1-p,m-1,flip(p,e))
        if e:yield W(B,r,1-p,m,0)
    return (any if p==0 else all)(children())
S=[compact(c) for c in product(range(4),repeat=n)
   if c<=c[::-1] and clear(compact(c)) is None]
D=set(S);todo=list(S)
while todo:
    B=todo.pop()
    for p in (0,1):
        for E,d,C in edges(B,p,False):
            if not d and E not in D:D.add(E);todo.append(E)
assert (len(S),len(D))==((91,231) if n==4 else (328,2029))
co=[(B,p,e) for B in S for p,e in product(range(2),repeat=2)]
raw=[(B,p,e) for B in sorted(D) for p,e in product(range(2),repeat=2)]
assert all(W(B,r,p,0,e)==win for r in range(a,a+3) for B,p,e in co)
@lru_cache(None)
def J(B,p,e,m):
    def children():
        for E,d,C in edges(B,p,False):
            yield win if d else J(E,1-p,e,m)
        if m:yield J(B,1-p,flip(p,e),m-1)
        if e:yield J(B,1-p,0,m)
    return (any if p==0 else all)(children())
layers=[tuple(J(B,p,e,m) for B,p,e in raw) for m in range(4)]
assert layers[2]==layers[3]
counts=list(map(sum,layers))
assert counts==([54,80,108,108] if n==4 else [7184,6908,6468,6468])
Jinf=dict(zip(raw,layers[2]))
def T(X,Y):
    @lru_cache(None)
    def f(B,p,e):
        def children():
            for E,d,C in edges(B,p,False):
                yield (X if d==1 else Y)[E,1-p,e] if d else f(E,1-p,e)
            yield Jinf[B,1-p,flip(p,e)]
            if e:yield f(B,1-p,0)
        return (any if p==0 else all)(children())
    return {key:f(*key) for key in co}
X=Y=dict.fromkeys(co,not win)
bad=[]
for _ in range(5):
    Z=T(X,Y);bad.append(sum(v!=win for v in Z.values()))
    Y,X=X,Z
assert bad==([172,18,0,0,0] if n==4 else [640,320,0,0,0])
print('S,D',len(S),len(D),'J true counts',counts,'boost bad',bad)
if '--scan' in sys.argv:
    R=40 if n==4 else 35
    good=[[all(W(B,r,p,m,e)==win for B,p,e in co) for m in range(25)]
          for r in range(R+1)]
    # Compute all coordinates, even when all() above short-circuits.
    for r in range(R+1):
        for m in range(25):
            for B,p,e in co:W(B,r,p,m,e)
    thresholds=[next((r for r in range(R+1)
                 if all(good[t][m] for t in range(r,R+1))),None)
                for m in range(25)]
    expected=[max(15,12+m) for m in range(25)] if n==4 else [6,6,7,8,9,11,12,13,14,15,17,18,19,20,21,23,24,25,26,27,29,30,31,32,33]
    assert thresholds==expected
    print('finite scan coordinates',(R+1)*25*len(co),'thresholds',thresholds)
