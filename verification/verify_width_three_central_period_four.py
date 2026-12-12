from functools import lru_cache
from fractions import Fraction
from collections import Counter
import sys
sys.setrecursionlimit(10000)
N=[]
@lru_cache(None)
def node(l,r):
    i=len(N);N.append((l,r));return i
def form(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=form()
@lru_cache(None)
def number(x):
    x=Fraction(x)
    if x==0:return z
    if x.denominator==1:return form([number(x-1)]) if x>0 else form([],[number(x+1)])
    d=Fraction(1,x.denominator);return form([number(x-d)],[number(x+d)])
@lru_cache(None)
def le(g,h):return not any(le(h,x) for x in N[g][0]) and not any(le(x,g) for x in N[h][1])
def rel(g,h):
    a,b=le(g,h),le(h,g)
    return '=' if a and b else '<' if a else '>' if b else '?'
@lru_cache(None)
def game(x):
    if x[::-1]<x:return game(x[::-1])
    left=[];right=[]
    for i,a in enumerate(x):
        if a>=3:left.append(game(x[:i]+(a-3,)+x[i+1:]))
    for k in (2,3):
        for i in range(len(x)-k+1):
            m=min(x[i:i+k]);d=4-k
            if m>=d:
                v=game(x[:i]+(m-d,)*k+x[i+k:]);right.append(v)
                if k==2:left.append(v)
    return form(left,right)
def profile(a,b,c,x):
    assert a>=b>=8 and c>=b
    r=b%4
    if r==0:
        t=(a-b)//3+(c-b)//3;q=min(t,1)
        return '>' if x<q or (x==q and t>=2) else '=' if x==q else '<'
    if x<0:return '>'
    if r==1:
        if b+2 not in (a,c):return '<'
        u=c if a==b+2 else a
        k=int(u>=b+2)
        return '?' if x<=k else '<'
    if r==2:
        k=int(max(a,c)>b)
        return '?' if x<=k else '<'
    return '>' if x==0 and a==b==c else '?' if x<=1 else '<'
def boundary(m,u,x):
    t=(u-m)//3;q=min(t,1)
    return '>' if x<q or (x==q and t>=2) else '=' if x==q else '<'
# Numeric comparisons sampled across all boundary regimes; no theorem depends on sampling.
xs=sorted({Fraction(i,2) for i in range(-4,7)}|{Fraction(q)+s*Fraction(1,2**j) for q in (-1,0,1,2) for s in (-1,1) for j in (2,5,10)})
if __name__=='__main__':
    pos=Counter();checks=Counter();pairs=0
    for b in range(8,37):
        for a in range(b,b+15):
            for c in range(a,b+25):
                g=game((a,b,c));g4=game((a+4,b+4,c+4));pos[b%4]+=1
                for x in xs:
                    n=number(x);ex=profile(a,b,c,x);got=rel(g,n)
                    assert got==ex,(a,b,c,x,got,ex)
                    assert rel(g4,n)==ex,('shift',a,b,c,x)
                    checks[b%4]+=1;pairs+=1
    print('central-minimum positions by residue:',dict(sorted(pos.items())),flush=True)
    print('numeric profile comparisons by residue:',dict(sorted(checks.items())),flush=True)
    print('translated profile comparisons:',pairs,flush=True)
    count=0
    for m in range(8,41,4):
        for u in range(m,m+61):
            g=game((m,m+1,u))
            for x in xs:
                got=rel(g,number(x));ex=boundary(m,u,x)
                assert got==ex,(m,u,x,got,ex);count+=1
    print('boundary comparisons:',count,flush=True)
    for b in range(4,8):
        # Confirm sharp start for the simultaneous translation property, with explicit witness.
        witness=None
        for a in range(b,b+8):
            for c in range(a,b+12):
                for x in xs:
                    r0=rel(game((a,b,c)),number(x));r4=rel(game((a+4,b+4,c+4)),number(x))
                    if r0!=r4:
                        witness=(a,b,c,str(x),r0,r4);break
                if witness:break
            if witness:break
        assert witness is not None,b
        print('preperiod counterexample:',witness,flush=True)
    print('total comparisons:',2*pairs+count,'plus 4 preperiod witnesses; nodes:',len(N),flush=True)
