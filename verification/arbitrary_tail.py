from functools import cache
from itertools import product
from random import Random
from shared_numeric import combine,solve,S
import sys

def engine(n):
    def canon(w):return min(w,w[::-1])
    @cache
    def cut(w):
        ds=[0]*n
        for i,c in enumerate(w):
            for j in range(n-3):
                if c&(15<<j)==15<<j:ds[i]|=15<<j
        for i in range(n-3):
            x=w[i]&w[i+1]&w[i+2]&w[i+3]
            for j in range(i,i+4):ds[j]|=x
        if not any(ds):return None
        return canon(tuple((1<<(c&~d).bit_count())-1 for c,d in zip(w,ds)))
    @cache
    def moves(w,p):
        out=set();top=[x.bit_length() for x in w]
        for k,d in (((1,3),(2,2)) if p==0 else ((3,1),(2,2))):
            for i in range(n-k+1):
                z=max(top[i:i+k])
                if z+d>n:continue
                a=list(w)
                for j in range(i,i+k):a[j]|=((1<<d)-1)<<z
                a=canon(tuple(a));b=cut(a)
                if b is None:out.add((0,a,a))
                else:
                    c=cut(b);out.add((1,b,b) if c is None else (2,b,c))
        return tuple(out)
    def leaf(w,m):
        return (0,True,0,False) if n==5 else (-S,bool(m),0,True) if n==4 and max(w)==3 else (0,False,0,True)
    @cache
    def reduced(w,m):
        prior=[reduced(w,j) for j in range(m)]
        return combine(*([leaf(c,m) if d else reduced(c,m) for d,b,c in moves(w,p)]+prior for p in (0,1)))
    return canon,cut,moves,leaf,reduced

def main(n):
    canon,cut,moves,leaf,reduced=engine(n)
    rng=Random(1729+n)
    if n==4:
        roots=sorted({canon(w) for w in product(range(1<<n),repeat=n)})
    else:
        roots=sorted({canon(tuple(rng.randrange(1<<n) for _ in range(n))) for _ in range(500)}|{(0,)*n})
    for m in (2,3,4):
        vals=[reduced(w,m) for w in roots];num=[w for w,v in zip(roots,vals) if v[0]==v[2] and v[1] and v[3]]
        print(n,'root count',len(roots),'m',m,'numeric',len(num),'types',len(set(vals)),'first numeric',num[:1],flush=True)
        if n==4:assert not num
    layers,stable=solve(n,30,3);s={4:15,5:6,6:4}[n];idx={w:i for i,w in enumerate(stable)}
    @cache
    def actual(w,r,m):
        prior=[actual(w,r,j) for j in range(m)]
        opts=[[],[]]
        for p in (0,1):
            for d,b,c in moves(w,p):
                if not d:v=actual(c,r,m)
                else:v=layers[r-d][4*idx[c]+min(m,3)]
                opts[p].append(v)
        return combine(opts[0]+prior,opts[1]+prior)
    count=0
    for w in rng.sample(roots,min(150,len(roots))):
        for r in (s+2,):
            for m in range(7):
                assert reduced(w,m)==actual(w,r,m),(n,w,r,m)
                count+=1
    print('actual finite layer vs representative substitution',n,count,flush=True)
    print('reduced cache',reduced.cache_info(),flush=True)
if __name__=='__main__':main(int(sys.argv[1]))
