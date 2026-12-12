"""Independent cell-grid implementation and raw Conway checks for numeric transfers."""
from verify_shared_clear_numeric_profiles import Model
from verify_low_strip_dyadic_profile import check_profile, abstract_profile, nim, dyad, F
from verify_low_strip_internal_gap import form, add, le
from itertools import product
from functools import cache
from random import Random

def cell_clear(B,n):
    cells={(i,j) for i in range(n) for j in range(n) if (B[i]>>j)&1}
    gone=set()
    for i,j in cells:
        for di,dj in ((1,0),(0,1)):
            run={(i+t*di,j+t*dj) for t in range(4)}
            if run<=cells:gone|=run
    if not gone:return None
    return tuple(sum(1 for a,b in cells-gone if a==i) for i in range(n))

def pack(c):return tuple((1<<x)-1 for x in c)
def mirror(B):return min(B,B[::-1])
@cache
def cell_edges(B,n):
    cells={(i,j) for i in range(n) for j in range(n) if (B[i]>>j)&1}
    L=set();R=set()
    for kind,span,height in (('V',1,3),('S',2,2),('H',3,1)):
        for i in range(n-span+1):
            landing=None
            for bottom in range(n-height,-1,-1):
                shape={(i+a,bottom+b) for a in range(span) for b in range(height)}
                if shape & cells:break
                landing=shape
            if landing is None:continue
            after=cells|landing
            C=tuple(sum(1<<b for a,b in after if a==i) for i in range(n))
            c=cell_clear(C,n)
            if c is None:e=(0,mirror(C),None)
            else:
                d=cell_clear(pack(c),n)
                e=(1,mirror(c),None if d is None else mirror(d))
            if kind!='H':L.add((e,mirror(C)))
            if kind!='V':R.add((e,mirror(C)))
    return L,R
@cache
def raw_game(B,n,r):
    opts=[]
    for es in cell_edges(B,n):
        out=[]
        for (typ,c,d),C in es:
            if r==0 or typ==0:out.append(raw_game(C,n,r))
            elif r>=2 and d is not None:out.append(raw_game(pack(d),n,r-2))
            else:out.append(raw_game(pack(c),n,r-1))
        opts.append(out)
    return form(*opts)

def check_edges(model):
    stack=[model.pack(c) for c in model.stable];seen=set();e=0
    while stack:
        B=stack.pop()
        if B in seen:continue
        seen.add(B)
        a=model.edges(B);b=cell_edges(B,model.n)
        assert a==tuple({x for x,C in p} for p in b),(B,a,b)
        for p in a:
            for t,c,d in p:
                e+=1
                if t==0:stack.append(c)
    return len(seen),e

def main():
    rng=Random(1729)
    for n in (4,5):
        model=Model(n,n*n//3+1)
        states,edges=check_edges(model)
        print('n',n,'independent cell-vs-mask epoch nodes',states,'side-labelled edges',edges,flush=True)
        for m in range(model.M+1):
            p=model.zero((n,)*n,m)
            assert p==abstract_profile(add(raw_game((0,)*n,n,0),nim(m)))
        expected=F(3,4) if n==4 else F(-1,2)
        g=raw_game((0,)*n,n,0);q=dyad(expected)
        assert le(g,q) and le(q,g)
        print('n',n,'empty r=0 exact value',expected,flush=True)
        count=0
        for w in product(range(n+1),repeat=n):
            v=mirror(w);p=model.zero(v,2)
            assert not(p[0]==p[2] and p[1] and p[3])
            assert all(model.zero(v,m)==p for m in range(3,model.M+1))
            count+=1
        print('n',n,'all zero-clear vectors m=2 saturation',count,flush=True)
        prev=older=None;ct=0;cmp=0
        for r in (1,2):
            W,_,_=model.layer(r,prev,older)
            roots=[(0,)*n]+rng.sample(list(model.stable),15)
            for c in roots:
                g=raw_game(pack(c),n,r)
                for m in (0,1,2):
                    p=W[model.idx[c]][m];h=add(g,nim(m));cmp+=check_profile(h,p)
                    assert p==abstract_profile(h);ct+=1
            older,prev=prev,W
        print('n',n,'raw shared-clear profiles r=1,2',ct,'numeric comparisons',cmp,flush=True)
    for n,B,r in ((4,(0,3,0,7),2),(5,(1,5,7,4,3),1)):
        h=add(raw_game(B,n,r),nim(2));q=dyad(F(0))
        assert le(h,q) and le(q,h)
        print('cap2 fails: n',n,'r',r,'B',B,'G+nim2=0',flush=True)
if __name__=='__main__':main()
