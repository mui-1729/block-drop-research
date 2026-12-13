"""Recompute finite up-nimber threshold layers and test mixed-group obstruction.
Run python verification/verify_two_phase_square_mixed_up_switch_obstruction.py 4
    python verification/verify_two_phase_square_mixed_up_switch_obstruction.py 5
All-future residual extension uses the preceding affine certificate.
"""
from functools import lru_cache
from itertools import product
from collections import Counter
import sys
n=int(sys.argv[1]);f=1 if n==4 else 0;u=1-f;INF=float('inf')
def can(B):return min(B,B[::-1])
def comp(c):return tuple((1<<v)-1 for v in c)
@lru_cache(None)
def clear(B):
    d=[0]*n
    for i,v in enumerate(B):
        z=v&(v>>1)&(v>>2)&(v>>3);d[i]=z|(z<<1)|(z<<2)|(z<<3)
    for i in range(n-3):
        z=B[i]&B[i+1]&B[i+2]&B[i+3]
        for j in range(i,i+4):d[j]|=z
    if not any(d):return None
    return can(comp(tuple((v&~z).bit_count() for v,z in zip(B,d))))
@lru_cache(None)
def edges(B,p,zero=False):
    t=tuple(v.bit_length() for v in B);out=[]
    for w in (p+1,p+2):
        for i in range(n-w+1):
            b=max(t[i:i+w]);h=4-w
            if b+h>n:continue
            E=can(B[:i]+tuple(v|(((1<<h)-1)<<b) for v in B[i:i+w])+B[i+w:])
            if zero:out.append((can(comp(tuple(v.bit_length() for v in E))),0,None));continue
            C=clear(E)
            if C is None:out.append((E,0,None));continue
            D=clear(C);out.append((C,1,None) if D is None else (D,2,C))
    return tuple(set(out))
def solve(A0,A1,B0,B1):
    if A0<0 or B1<0:X=A0
    elif B0<0:X=max(A0,min(B1+1,A1+2))
    else:X=max(A0,min(B1+1,max(A1+2,B0+3)))
    Z=min(B0,X+1);Y=max(A1,Z+1 if Z>=0 else -1);W=min(B1,X,Y+1)
    return X,Y,Z,W
S=[comp(c) for c in product(range(4),repeat=n) if c<=c[::-1] and clear(comp(c)) is None]
D=set(S);todo=list(S)
while todo:
    B=todo.pop()
    for p in range(2):
        for E,d,C in edges(B,p):
            if not d and E not in D:D.add(E);todo.append(E)
D=sorted(D,key=lambda B:(-sum(v.bit_count() for v in B),B))
assert (len(S),len(D))==((91,231) if n==4 else (328,2029))
def calc(B,get,zero=False):
    L=[get(*e) for e in edges(B,f,zero)];R=[get(*e) for e in edges(B,u,zero)]
    a,b=-1,INF;out=[]
    for j in range(4):
        A=[max([a]+[x[j][2+e] for x in L]) for e in (0,1)]
        Q=[min([b]+[x[j][e] for x in R]) for e in (0,1)]
        v=solve(*A,*Q);out.append(v);a=max(a,*v[2:]);b=min(b,*v[:2])
    return tuple(out)
@lru_cache(None)
def zero(B):
    B=can(comp(tuple(v.bit_length() for v in B)))
    return calc(B,lambda E,d,C:zero(E),True)
start,base,p,q=(15,23,2,2) if n==4 else (6,36,12,10)
L=[{B:zero(B) for B in D}]
for r in range(1,base+2*p):
    cur={}
    def get(E,d,C):
        if not d:return cur[E]
        if r<=d:return zero(C if d==2 and r==1 else E)
        return L[r-d][E]
    for B in D:cur[B]=calc(B,get)
    L.append(cur)
def isgood(B):
    t=tuple(v.bit_length() for v in B);return 3 in t or 2 not in t
S=[B for B in S if n==5 or isgood(B)]
def flat(v):
    return [t[e] for t in v for e in (0,1)],[t[e] for t in v for e in (2,3)]
def obstruction(v):
    F,U=flat(v)
    assert all(a>=b for a,b in zip(F,U))
    assert len(set(F[2:]))==len(set(U[2:]))==1 or v[2]==v[3]
    if F[-1]!=U[-1]+1:return 'tail'
    j=F[-1];assert j!=INF
    if any(a not in (j,j+1) for a in F) or any(b not in (j-2,j-1) for b in U):return 'range'
    A={k for k,a in enumerate(F) if a==j+1};B={k for k,b in enumerate(U) if b==j-2}
    if len(A)!=len(B):return 'count'
    if A and not any({k^d for k in A}==B for d in range(8)):return 'xor'
    return 'passes'
expected4=[19,30,34,38,41,42,43,42,43,42]
expected5=[226,231,231,206,198,213]*2
print(n,'S eligible',len(S),flush=True)
for r in range(start,base+p):
    ct=Counter(obstruction(L[r][B]) for B in S)
    ep=obstruction(L[r][(0,)*n]);v=L[r][(0,)*n]
    print('r',r,dict(ct),'empty',ep,v[0],v[1],flush=True)
    if n==4:assert ct['passes']==expected4[r-start]
    elif r>=base:
        assert ct['passes']==expected5[r-base]
        assert (ep!='passes')==(r%12 in (1,2,7,8))
for i in range(p):
    for B in S:
        a=L[base+i][B];b=L[base+i+p][B]
        assert all(y==x+q for v,w in zip(a,b) for x,y in zip(v,w)),(n,i,B,a,b)
        assert a[1]==a[2]==a[3] and a[1][0]==a[1][1] and a[1][2]==a[1][3]
print('all phase slopes agree',len(S)*p*16)
