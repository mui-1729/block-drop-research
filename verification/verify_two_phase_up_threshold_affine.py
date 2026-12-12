"""Verify the four-integer up threshold calculus and affine transfer.
Run: python verification/verify_two_phase_up_threshold_affine.py 4
     python verification/verify_two_phase_up_threshold_affine.py 5
"""
from functools import lru_cache
from itertools import product
from collections import Counter
from dataclasses import dataclass
import sys

n=int(sys.argv[1])
assert n in (4,5)
f=1 if n==4 else 0
u=1-f
INF=float('inf')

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
def edges(B,p,zero=False):
    t=tuple(v.bit_length() for v in B)
    out=[]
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

def inc(t):return t+1 if t>=0 else -1

def solve(A0,A1,B0,B1):
    if A0<0 or B1<0:X=A0
    elif B0<0:X=max(A0,min(B1+1,A1+2))
    else:X=max(A0,min(B1+1,max(A1+2,B0+3)))
    Z=min(B0,X+1)
    Y=max(A1,inc(Z))
    W=min(B1,X,Y+1)
    assert X==max(A0,inc(W))
    assert Y==max(A1,Z,inc(Z))
    return X,Y,Z,W

S=[compact(c) for c in product(range(4),repeat=n)
   if c<=c[::-1] and clear(compact(c)) is None]
D=set(S);todo=list(S)
while todo:
    B=todo.pop()
    for p in (0,1):
        for E,d,C in edges(B,p):
            if not d and E not in D:D.add(E);todo.append(E)
D=sorted(D,key=lambda B:(-sum(v.bit_count() for v in B),B))
assert (len(S),len(D))==((91,231) if n==4 else (328,2029))

def pack(B,get,zero=False,affine=False):
    a,b=(Aff(-1),Aff(INF)) if affine else (-1,INF)
    A=[max((get(E,d,C)[2+e] for E,d,C in edges(B,f,zero)),default=a) for e in (0,1)]
    Q=[min((get(E,d,C)[e] for E,d,C in edges(B,u,zero)),default=b) for e in (0,1)]
    ans=solve(*A,*Q)
    return tuple(x if isinstance(x,Aff) else Aff(x) for x in ans) if affine else ans

@lru_cache(None)
def zero(B):
    B=canon(compact(tuple(v.bit_length() for v in B)))
    return pack(B,lambda E,d,C:zero(E),True)

@lru_cache(None)
def direct(B,r,p,m,e):
    vals=[direct(C if d==2 and r==1 else E,max(0,r-d),1-p,m,e)
          for E,d,C in edges(B,p,r==0)]
    if m:vals.append(direct(B,r,1-p,m-1,e^int(p==f)))
    if e:vals.append(direct(B,r,1-p,m,0))
    return (any if p==f else all)(vals)

def layer(r,layers):
    cur={}
    def get(E,d,C):
        if not d:return cur[E]
        if r<=d:return zero(C if d==2 and r==1 else E)
        return layers[r-d][E]
    for B in D:cur[B]=pack(B,get)
    return cur

@dataclass(frozen=True)
class Aff:
    # A value a+b*k for every integer k>=0; infinity is constant.
    a:int|float
    b:int=0
    def __add__(self,k):return Aff(self.a+k,self.b)
    def __radd__(self,k):return self+k
    def __lt__(self,other):
        if not isinstance(other,Aff):other=Aff(other)
        if self.a==INF:return False
        if other.a==INF:return True
        if self.a<=other.a and self.b<=other.b:
            return self.a<other.a or self.b<other.b
        if self.a>=other.a and self.b>=other.b:return False
        raise ValueError(('crossing affine expressions',self,other))
    def __le__(self,other):return self==other or self<other
    def __ge__(self,other):return not self<other
    def __gt__(self,other):return not self<=other
    def __eq__(self,other):
        if not isinstance(other,Aff):other=Aff(other)
        return self.a==other.a and (self.a==INF or self.b==other.b)

base,p,q=(23,2,2) if n==4 else (36,12,10)
R=base+2*p-1
layers=[{B:zero(B) for B in D}]
for r in range(1,R+1):layers.append(layer(r,layers))

checks=0
for r in range(11):
    for B in S:
        for turn,e,m in product(range(2),range(2),range(6)):
            assert (layers[r][B][(0 if turn==f else 2)+e]>=m)==direct(B,r,turn,m,e)
            checks+=1
print(n,'direct comparisons',checks,'mismatch 0',flush=True)

def template(i):
    return {B:tuple(Aff(x,0 if x==INF else y-x)
                   for x,y in zip(layers[base+i][B],layers[base+i+p][B])) for B in D}
T={i:template(i) for i in range(-2,p)}
assert all(v.b in (0,q) for L in T.values() for ts in L.values() for v in ts)
for i in range(p):
    cur={}
    def get(E,d,C):return (T[i-d] if d else cur)[E]
    for B in D:cur[B]=pack(B,get,affine=True)
    assert cur==T[i],i
for i in (-2,-1):
    assert {B:tuple(Aff(v.a+v.b,v.b) for v in ts) for B,ts in T[i].items()}==T[i+p]

def expected(r):
    if n==4:return -1 if r<15 else r-12
    return -1 if r<6 else r-5-(r-4)//6

for r,L in enumerate(layers):
    assert min(t for B in S for t in L[B])==expected(r)
    if n==4 and r>=15:assert L[(0,)*n]==(r-8,r-8,r-9,r-9)
for i in range(p):
    vals=[v for B in S for v in T[i][B]]
    assert all(v.b==q or v.a==INF for v in vals)
    assert min(vals)==Aff(expected(base+i),q)
    if n==4:assert T[i][(0,)*n]==tuple(Aff(base+i-z,q) for z in (8,8,9,9))
    print('phase',base+i,'minimum',min(vals),'S slopes',Counter(v.b for v in vals),
          'D slopes',Counter(v.b for ts in T[i].values() for v in ts))
print(n,'symbolic transfer coordinates',len(D)*4*p,'certificate verified',flush=True)
