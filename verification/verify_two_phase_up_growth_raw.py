"""Independent cell-set oracle for the new up-growth sufficient thresholds.
Run: python verification/verify_two_phase_up_growth_raw.py 4
     python verification/verify_two_phase_up_growth_raw.py 5
"""
from functools import lru_cache
from itertools import product
from random import Random
import sys
n=int(sys.argv[1])
assert n in (4,5)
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
                        cells={(x+k*dx,y+k*dy) for k in range(4)}
                        if cells<=E:gone|=cells
                if not gone:break
                E-=gone
                E={(x,y) for x in range(n) for y in range(sum(xx==x for xx,yy in E))}
                j-=1
            C=tuple(sum(1<<y for x,y in E if x==i) for i in range(n))
            out.append((C,j))
    return tuple(out)
@lru_cache(None)
def V(B,r,p,m,e):
    vals=[V(C,j,1-p,m,e) for C,j in kids(B,r,p)]
    if m:vals.append(V(B,r,1-p,m-(1 if m>0 else -1),e^int((p==1)==(m>0))))
    if e:vals.append(V(B,r,1-p,m,0))
    return (any if p==0 else all)(vals)
cs=[c for c in product(range(4),repeat=n) if not any(all(c[i:i+4]) for i in range(n-3))]
sample=[(0,)*n]+Random(1729).sample(cs,7)
a=15 if n==4 else 6
checks=0
for m in (0,1,2):
    for r in (a+4*m,a+4*m+1):
        for c in sample:
            B=tuple((1<<v)-1 for v in c)
            for p,e in product(range(2),repeat=2):
                assert V(B,r,p,m if n==4 else -m,e)==(n==5),(n,c,r,p,e,m)
                checks+=1
    print(n,m,checks,V.cache_info(),flush=True)
print('independent comparisons',checks,flush=True)
