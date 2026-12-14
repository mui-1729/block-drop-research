"""Independent subset check of the one-shot two-placement theorem."""
from itertools import product
from random import Random
from collections import Counter

def footprints(t,h):
    out=[]
    for d,v in ((1,3),(2,2),(3,1)):
        for i in range(len(t)-d+1):
            b=max(t[i:i+d]);m=b+v
            if m<=h:out.append((i,d,v,b,m))
    return out

def intersect(a,b):return a[0]<b[0]+b[1] and b[0]<a[0]+a[1]
def put(B,a):
    i,d,v,b,m=a
    return B[:i]+tuple(x|(((1<<v)-1)<<b) for x in B[i:i+d])+B[i+d:]
def stable(B):
    return (not any(x&(x>>1)&(x>>2)&(x>>3) for x in B)
            and not any(B[i]&B[i+1]&B[i+2]&B[i+3] for i in range(len(B)-3)))
def one(t,h,fs):
    for i,d,v,b,m in fs:
        tt=t[:i]+(m,)*d+t[i+d:]
        for c in fs:
            if intersect((i,d),c) and max(tt[c[0]:c[0]+c[1]])+c[2]<=h:return False
    return True
def cluster(fs):
    for a in fs:
        for b in fs:
            if not intersect(a,b):continue
            if any(intersect(b,c) and not intersect(a,c) for c in fs):return False
    return True
def safe(B,fs):
    def dfs(C,j,used):
        if not stable(C):return False
        for k in range(j,len(fs)):
            a=fs[k];mask=((1<<a[1])-1)<<a[0]
            if mask&used:continue
            if not dfs(put(C,a),k+1,used|mask):return False
        return True
    return dfs(B,0,0)
def check(boards,h):
    d=Counter()
    for B in boards:
        if not stable(B):continue
        d['stable']+=1
        t=tuple(x.bit_length() for x in B);fs=footprints(t,h)
        if not one(t,h,fs):continue
        d['A']+=1;cl=cluster(fs);sf=safe(B,fs)
        d['nonclique']+=not cl;d['safe']+=sf
        onebad=any(not stable(put(B,a)) for a in fs)
        pairbad=any(not intersect(a,b) and not stable(put(put(B,a),b))
                    for a in fs for b in fs) if not onebad else False
        assert sf==(not (onebad or pairbad)),(B,h,fs,sf)
        if not sf:d['unsafe single' if onebad else 'unsafe pair']+=1
        assert cl or not sf,(B,h,fs)
        if not cl:
            if onebad:d['single witness']+=1
            else:
                assert pairbad
                d['pair witness']+=1
    return d
if __name__=='__main__':
    a=check(product(range(16),repeat=4),4)
    assert a=={'stable':41503,'A':36555,'safe':21164,'nonclique':1166,
               'unsafe single':15219,'unsafe pair':172,'single witness':1166}
    print('4x4 exhaustive',a,flush=True)
    rng=Random(1729)
    for w,h,count in [(5,5,100000),(7,4,30000),(8,5,30000),(8,6,30000),(10,7,30000)]:
        print(w,h,check((tuple(rng.randrange(1<<h) for _ in range(w)) for _ in range(count)),h),flush=True)
