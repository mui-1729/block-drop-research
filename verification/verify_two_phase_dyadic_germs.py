"""Verify all closed one-sided dyadic comparison coordinates.
Run: python verification/verify_two_phase_dyadic_germs.py 4
     python verification/verify_two_phase_dyadic_germs.py 5
"""
from functools import lru_cache
from itertools import product
from fractions import Fraction
import sys
n=int(sys.argv[1]) if len(sys.argv)>1 else 4
assert n in (4,5)
def compact(c):return tuple((1<<v)-1 for v in c)
def canon(B):return min(B,B[::-1])
@lru_cache(None)
def clear(B):
 d=[0]*n
 for i,v in enumerate(B):
  a=v&(v>>1)&(v>>2)&(v>>3);d[i]=a|(a<<1)|(a<<2)|(a<<3)
 for i in range(n-3):
  a=B[i]&B[i+1]&B[i+2]&B[i+3]
  for j in range(i,i+4):d[j]|=a
 if not any(d):return None
 return canon(compact(tuple((v&~z).bit_count() for v,z in zip(B,d))))
@lru_cache(None)
def edges(B,p):
 t=tuple(v.bit_length() for v in B);out=[]
 for k in ((1,2) if p==0 else (2,3)):
  for i in range(n-k+1):
   b=max(t[i:i+k]);l=4-k
   if b+l>n:continue
   E=canon(B[:i]+tuple(v|(((1<<l)-1)<<b) for v in B[i:i+k])+B[i+k:]);C=clear(E)
   if C is None:out.append((E,0,None))
   else:
    D=clear(C);out.append((C,1,None) if D is None else (D,2,C))
 return tuple(set(out))
@lru_cache(None)
def noedges(B,p):
 t=tuple(v.bit_length() for v in B);out=[]
 for k in ((1,2) if p==0 else (2,3)):
  for i in range(n-k+1):
   b=max(t[i:i+k]);l=4-k
   if b+l<=n:out.append(canon(B[:i]+tuple((1<<(b+l))-1 for v in B[i:i+k])+B[i+k:]))
 return tuple(set(out))
@lru_cache(None)
def W(B,r,p,k,e):
 def children():
  if r==0:
   for E in noedges(B,p):yield W(E,0,1-p,k,e)
  else:
   for E,d,C in edges(B,p):yield W(C if d==2 and r==1 else E,max(0,r-d),1-p,k,e)
  if (p==0 and k>0) or (p==1 and k<0):yield W(B,r,1-p,k+(1 if k<0 else -1),e)
  if e:yield W(B,r,1-p,k,0)
 return (any if p==0 else all)(children())
cs=[c for c in product(range(4),repeat=n) if c<=c[::-1] and clear(compact(c)) is None]
bs=[compact(c) for c in cs]
@lru_cache(None)
def germ(B,r,p,k,e,s):
 if not s:return W(B,r,p,k,e)
 def children():
  if r==0:
   for E in noedges(B,p):yield germ(E,0,1-p,k,e,s)
  else:
   for E,d,C in edges(B,p):yield germ(C if d==2 and r==1 else E,max(0,r-d),1-p,k,e,s)
  if (p==0 and k>0) or (p==1 and k<0):yield germ(B,r,1-p,k+(1 if k<0 else -1),e,s)
  if e:yield germ(B,r,1-p,k,0,s)
  yield germ(B,r,1-p,k,e,0 if (p==0)==(s==1) else s)
 return (any if p==0 else all)(children())
@lru_cache(None)
def opts(a,p):
 if a.denominator==1:
  return (a+(-1 if p==0 else 1),) if ((p==0 and a>0) or (p==1 and a<0)) else ()
 return (a+Fraction(-1 if p==0 else 1,a.denominator),)
@lru_cache(None)
def D(B,r,p,a,e):
 def children():
  if r==0:
   for E in noedges(B,p):yield D(E,0,1-p,a,e)
  else:
   for E,d,C in edges(B,p):yield D(C if d==2 and r==1 else E,max(0,r-d),1-p,a,e)
  for v in opts(a,p):yield D(B,r,1-p,v,e)
  if e:yield D(B,r,1-p,a,0)
 return (any if p==0 else all)(children())
a=15 if n==4 else 6
assert len(bs)==(91 if n==4 else 328)
def expected(c,k,e,s,p):
 good=3 in c or 2 not in c
 if n==5:return k==0 and s>=0
 if k==0 and s<=0:return False
 if k==1 and s>0:return True
 return p==0 or good or (k==1 and s==0 and e==1)
ks=range(0,2) if n==4 else range(-1,1)
coords=list(product(ks,(-1,0,1),(0,1),(0,1)))
layers=[]
for r in range(a+3):
 v=tuple(tuple(germ(B,r,p,k,e,s) for k,s,e,p in coords) for B in bs)
 layers.append(v)
 print(n,r,'types',len(set(v)),'different representatives',sum(x!=y for x,y in zip(v,layers[-2])) if r else None)
E=tuple(tuple(expected(c,k,e,s,p) for k,s,e,p in coords) for c in cs)
assert layers[a]==layers[a+1]==layers[a+2]==E
assert layers[a-1]!=E
print('germ coordinates',len(bs)*(a+3)*len(coords),'fixed point',a,'previous differences',sum(x!=y for x,y in zip(layers[a-1],E)))
if n==5:
 checks=0
 for r in (6,7,8):
  for B in bs:
   for q in (Fraction(-1,16),Fraction(0),Fraction(1,16)):
    for e,p in product(range(2),repeat=2):
     assert D(B,r,p,q,e)==(q>=0),(B,r,q,e,p)
     checks+=1
 print('direct dyadic checks',checks,'mismatch 0')
