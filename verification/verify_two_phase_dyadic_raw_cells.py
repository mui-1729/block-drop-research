"""Independent raw-cell oracle: fixed-point dyadic contexts for 4x4.
Executed with n=4: 1440 checks, mismatch 0.
The n=5 raw-cell attempt did not finish within the execution limit;
use verify_two_phase_dyadic_germs.py 5 for the completed direct check.
"""
from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from random import Random
import sys
n=int(sys.argv[1]) if len(sys.argv)>1 else 4
@lru_cache(None)
def kids(B,r,p):
 occ={(i,y) for i,m in enumerate(B) for y in range(n) if (m>>y)&1}
 out=[]
 for w,h in (((1,3),(2,2)) if p==0 else ((2,2),(3,1))):
  for i in range(n-w+1):
   b=1+max((y for x,y in occ if i<=x<i+w),default=-1)
   if b+h>n:continue
   E=occ|{(x,y) for x in range(i,i+w) for y in range(b,b+h)};j=r
   while j:
    gone=set()
    for x,y in E:
     for dx,dy in ((1,0),(0,1)):
      a={(x+k*dx,y+k*dy) for k in range(4)}
      if a<=E:gone|=a
    if not gone:break
    E-=gone
    E={(x,y) for x in range(n) for y in range(sum(xx==x for xx,yy in E))};j-=1
   C=tuple(sum(1<<y for x,y in E if x==i) for i in range(n))
   out.append((C,j))
 return tuple(out)
@lru_cache(None)
def V(B,r,p,q,e):
 vals=[V(C,j,1-p,q,e) for C,j in kids(B,r,p)]
 if q.denominator!=1:vals.append(V(B,r,1-p,q+F(1 if p else -1,q.denominator),e))
 elif (q>0 and p==0) or (q<0 and p==1):vals.append(V(B,r,1-p,q+(1 if p else -1),e))
 if e:vals.append(V(B,r,1-p,q,0))
 return (any if p==0 else all)(vals)
cs=[c for c in product(range(4),repeat=n) if not any(all(c[i:i+4]) for i in range(n-3))]
rng=Random(1729);sample=rng.sample(cs,20)
checks=0
for c in sample:
 B=tuple((1<<v)-1 for v in c);good=3 in c or 2 not in c
 for r in ((15,16,17) if n==4 else (6,7,8)):
  for q in ([F(-1,16),F(0),F(1,16),F(15,16),F(1),F(17,16)] if n==4 else [F(-1),F(-1,16),F(0),F(1,16),F(1)]):
   for p,e in product(range(2),repeat=2):
    expected=(q>1 or (q>0 and (not p or good or (q==1 and e)))) if n==4 else q>=0
    assert V(B,r,p,q,e)==expected,(n,c,r,q,p,e,expected)
    checks+=1
print(n,checks,'independent raw-cell exact dyadic checks, mismatch 0',V.cache_info(),flush=True)
