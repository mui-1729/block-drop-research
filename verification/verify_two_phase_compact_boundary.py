"""Exact two-layer compact boundary evaluation with structural zero-clear base."""
from itertools import product
from functools import lru_cache
from verify_two_phase_five_complete import q,left

def compute(n,maxr=40):
    def stable(c):
        return all(v<=3 for v in c) and all(min(c[i:i+4])==0 for i in range(n-3))
    def canon(B): return min(B,B[::-1])
    def compact(c): return canon(tuple((1<<v)-1 for v in c))
    def top(B): return tuple(v.bit_length() for v in B)
    @lru_cache(None)
    def clear(B):
        dels=[0]*n
        for i,col in enumerate(B):
            r=col&(col>>1)&(col>>2)&(col>>3)
            dels[i]=r|(r<<1)|(r<<2)|(r<<3)
        for i in range(n-3):
            r=B[i]&B[i+1]&B[i+2]&B[i+3]
            for j in range(i,i+4): dels[j]|=r
        if not any(dels): return None
        return compact(tuple((v&~d).bit_count() for v,d in zip(B,dels)))
    @lru_cache(None)
    def edges(B,p):
        out=[];t=top(B)
        for k in ((1,2) if p==0 else (2,3)):
            for i in range(n-k+1):
                b=max(t[i:i+k]);l=4-k
                if b+l>n: continue
                mask=((1<<l)-1)<<b
                E=tuple((v|mask) if i<=j<i+k else v for j,v in enumerate(B))
                C=clear(E)
                if C is None: out.append((0,canon(E),None))
                else:
                    D=clear(C)
                    out.append((1,C,None) if D is None else (2,D,C))
        return tuple(out)
    cs=sorted(set(compact(c) for c in product(range(4),repeat=n) if stable(c)))
    @lru_cache(None)
    def z(B,p):
        a=tuple(n-i for i in top(B))
        return left(a) if p==0 else q(a)
    seen=set();todo=[(B,p) for B in cs for p in (0,1)]
    while todo:
        s=todo.pop()
        if s in seen: continue
        seen.add(s)
        for d,E,C in edges(*s):
            if d==0: todo.append((E,1-s[1]))
    print('n',n,'compact',len(cs),'states',len(seen))
    order=sorted(seen,key=lambda s:sum(v.bit_count() for v in s[0]),reverse=True)
    layers=[{(B,p):z(B,p) for B in cs for p in (0,1)}]
    for r in range(1,maxr+1):
        V={}
        for B,p in order:
            def edgeval(d,E,C):
                if d==0:return V[E,1-p]
                if r==1:return z(E if d==1 else C,1-p)
                return layers[r-d][E,1-p]
            vals=(edgeval(*edge) for edge in edges(B,p))
            V[B,p]=any(vals) if p==0 else all(vals)
        U={(B,p):V[B,p] for B in cs for p in (0,1)}
        print(r,'boundary',sum(U.values()),'L/R',
              sum(v for (B,p),v in U.items() if p==0),
              sum(v for (B,p),v in U.items() if p==1),
              'all',sum(V.values()),'diff',sum(U[s]!=layers[-1][s] for s in U))
        layers.append(U)
        if r>=3 and layers[-1]==layers[-2]==layers[-3]:
            print('fixed point starting <=',r-2)
            break
    return layers
if __name__=='__main__':
    for n,threshold,winner in ((4,15,False),(5,6,True)):
        layers=compute(n)
        assert len(layers)>threshold+1
        assert all(v==winner for layer in layers[threshold:] for v in layer.values())
        assert any(v!=winner for v in layers[threshold-1].values())
