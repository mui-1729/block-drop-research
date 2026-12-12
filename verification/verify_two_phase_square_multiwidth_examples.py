"""Independent cell-set exact comparisons for the multiwidth square examples."""
from functools import lru_cache
from fractions import Fraction as F

@lru_cache(None)
def kids(B,r,p):
    n=len(B); occ={(i,y) for i,m in enumerate(B) for y in range(n) if (m>>y)&1}; out=[]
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
def win(B,r,A,q,k,p):
    vals=[win(C,j,A,q,k,1-p) for C,j in kids(B,r,p)]
    vals.extend(win(B,r,A[:i]+A[i+1:],q+(a if not p else -a),k^(0 if not p else d),1-p) for i,(a,d) in enumerate(A))
    vals.extend(win(B,r,A,q,j,1-p) for j in range(k))
    if q.denominator==1:
        if (not p and q>0) or (p and q<0):vals.append(win(B,r,A,q+(-1 if not p else 1),k,1-p))
    else:vals.append(win(B,r,A,q+F(-1 if not p else 1,q.denominator),k,1-p))
    return (any if not p else all)(vals)

def exact(B,r,q,p,k):
    A=tuple((F(1,4)*(2**(i//2)),i%2) for i in range(6) if p>>i&1)
    for a,d in A:k^=d
    B=min(B,B[::-1]);assert (win(B,r,A,-q,k,0),win(B,r,A,-q,k,1))==(False,True),(B,r,q,p,k)
    print('exact',B,r,q,p,k,'cache',win.cache_info().currsize,flush=True)
    win.cache_clear();kids.cache_clear()

if __name__=='__main__':
    examples=[((1,0,7,7),0,F(-3,4),1,0),((1,1,7,15),0,F(0),16,0),((4,4,7,1),2,F(-1,4),2,1),((1,0,6,7),1,F(-1,4),1,0),((1,1,31,3,3),0,F(1),12,0),((1,0,1,0,1),0,F(1,4),2,0),((24,28,28,7,0),1,F(1,2),8,1),((0,7,4,7,1),1,F(1,4),2,0),((0,7,28,29,3),2,F(1,4),2,0),((0,4,7,29,27),3,F(1,4),1,0)]
    for B,r,q,p,k in examples:exact(B,r,q,p,k)
    exact((3,3,3,3,3),0,F(1),0,1)
    exact((0,1,1,0,0),0,F(0),0,0)
