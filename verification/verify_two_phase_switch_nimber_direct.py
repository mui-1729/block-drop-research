# Independent cell-set normal-play recurrence.
# python verify_two_phase_switch_nimber_direct.py 4 switch_samples_4all.tsv
# python verify_two_phase_switch_nimber_direct.py 5 switch_samples_5all.tsv
from functools import lru_cache
from fractions import Fraction as F
import sys
n=int(sys.argv[1]); fn=sys.argv[2]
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
            if not j:C=tuple((1<<v.bit_length())-1 for v in C)
            out.append((min(C,C[::-1]),j))
    return tuple(set(out))
@lru_cache(None)
def win(B,r,p,s,k,q):
    # Left-win bit for G+sT+*k-q. T={1|0}.
    vals=[win(C,j,1-p,s,k,q) for C,j in kids(B,r,p)]
    if s: vals.append(win(B,r,1-p,0,k,q-(1 if not p else 0)))
    vals.extend(win(B,r,1-p,s,j,q) for j in range(k))
    if q.denominator==1:
        if (not p and q<0) or (p and q>0): vals.append(win(B,r,1-p,s,k,q+(1 if not p else -1)))
    else: vals.append(win(B,r,1-p,s,k,q+F(1 if not p else -1,q.denominator)))
    return (any if not p else all)(vals)
ct=0
for line in open(fn):
    x,r,s,k,a,ai,b,bi=map(int,line.split())
    if r>2:continue
    B=tuple((x>>(n*i))&((1<<n)-1) for i in range(n)); a,b=F(a,65536),F(b,65536)
    for q in {a,b,a-F(1,8),a+F(1,8),b-F(1,8),b+F(1,8),F(0)}:
        assert win(B,r,0,s,k,q)==(not(q>a or(q==a and ai))), (B,r,s,k,q,'L')
        assert win(B,r,1,s,k,q)==(q<b or(q==b and bi)),(B,r,s,k,q,'R')
        ct+=2
    win.cache_clear();kids.cache_clear()
print('independent sample comparisons',n,ct,flush=True)
if n==4:
    B=(2,0,0,0)
    assert (win(B,1,0,1,0,F(1,2)),win(B,1,1,1,0,F(1,2)))==(False,True)
    print('4x4 B=(2,0,0,0), r=1, G=T-1/2',flush=True)
else:
    A=(7,7,0,0,0);B=(7,1,1,0,0)
    assert (win(A,0,0,1,0,F(0)),win(A,0,1,1,0,F(0)))==(False,True)
    assert (win(B,0,0,1,0,F(0)),win(B,0,1,1,0,F(0)))==(True,True)
    ct2=0
    for k in range(8):
        for q in [F(-2),F(-1),F(-1,2),F(0),F(1,2),F(1)]:
            for p in (0,1):
                assert win(A,0,p,0,k,q)==win(B,0,p,0,k,q)
                ct2+=1
    print('collision A/B identical',ct2,'numeric-nim conditions; switch distinguishes',flush=True)
