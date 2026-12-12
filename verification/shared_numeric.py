from functools import cache
from itertools import product
import sys,math
S=1<<24
def combine(L,R):
    a=max(((x[0],x[1]) for x in L),default=None)
    b=min(((x[2],not x[3]) for x in R),default=None)
    if a is not None and b is not None:
        l,lc=a;u,uo=b
        if l>u or l==u and (lc or not uo):return u,uo,l,not lc
    step=S
    while step:
        lo=None if a is None else (a[0]//step+1 if a[1] else -((-a[0])//step))
        hi=None if b is None else (b[0]//step if b[1] else -((-b[0])//step)-1)
        if lo is None or hi is None or lo<=hi:
            q=(lo if lo is not None and lo>0 else hi if hi is not None and hi<0 else 0)*step
            return q,True,q,True
        step//=2
    raise ArithmeticError('grid exhausted')

def solve(n,maxr,maxm):
    def canon(w):return min(w,w[::-1])
    @cache
    def cut(w):
        dels=[0]*n
        for i,c in enumerate(w):
            for j in range(n-3):
                bits=15<<j
                if c&bits==bits:dels[i]|=bits
        for i in range(n-3):
            x=w[i]&w[i+1]&w[i+2]&w[i+3]
            for j in range(i,i+4):dels[j]|=x
        if not any(dels):return None
        return canon(tuple((1<<(c&~d).bit_count())-1 for c,d in zip(w,dels)))
    @cache
    def children(w):
        top=[c.bit_length() for c in w];out=[set(),set()]
        for k,d,ps in ((1,3,(0,)),(2,2,(0,1)),(3,1,(1,))):
            for i in range(n-k+1):
                h=max(top[i:i+k])
                if h+d>n:continue
                t=list(w);bits=((1<<d)-1)<<h
                for j in range(i,i+k):t[j]|=bits
                t=canon(tuple(t));c=cut(t)
                if c is None:child=(0,t,t)
                else:
                    e=cut(c);child=(1,c,c) if e is None else (2,c,e)
                for p in ps:out[p].add(child)
        return tuple(tuple(x) for x in out)
    znum=set()
    def isnum(v):return v[0]==v[2] and v[1] and v[3]
    @cache
    def z(w,m):
        out=[[],[]]
        for k,d,ps in ((1,3,(0,)),(2,2,(0,1)),(3,1,(1,))):
            for i in range(n-k+1):
                h=min(w[i:i+k])
                if h<d:continue
                t=canon(w[:i]+(h-d,)*k+w[i+k:]);v=z(t,m)
                for p in ps:out[p].append(v)
        prev=[z(w,j) for j in range(m)]
        ans=combine(out[0]+prev,out[1]+prev)
        if m==maxm and isnum(ans):znum.add(w)
        return ans
    def base(w,m):return z(canon(tuple(n-c.bit_length() for c in w)),m)
    stable=sorted(set(canon(tuple((1<<c)-1 for c in w)) for w in product(range(4),repeat=n) if all(not all(w[i:i+4]) for i in range(n-3))))
    print('n',n,'stable',len(stable),'maxm',maxm,flush=True)
    layers=[tuple(base(w,m) for w in stable for m in range(maxm+1))];idx={w:i for i,w in enumerate(stable)}
    seen={};empty=(0,)*n
    for r in range(1,maxr+1):
        gnum=set()
        @cache
        def g(w,m):
            out=[[],[]]
            for p,cs in enumerate(children(w)):
                for d,c,e in cs:
                    if d==0:v=g(c,m)
                    elif r==1:v=base(c,m)
                    else:v=layers[r-d][idx[e]*(maxm+1)+m]
                    out[p].append(v)
            prev=[g(w,j) for j in range(m)]
            ans=combine(out[0]+prev,out[1]+prev)
            if m==maxm and isnum(ans):gnum.add(w)
            return ans
        layer=tuple(g(w,m) for w in stable for m in range(maxm+1));layers.append(layer)
        ep=tuple(g(empty,m) for m in range(maxm+1))
        den=max((S//math.gcd(S,abs(v)) for x in layer for v in (x[0],x[2])),default=1)
        print(r,'empty',[(a/S,b,c/S,d) for a,b,c,d in ep[:3]],'den',den,'types',len(set(layer)),'states',g.cache_info().currsize,'numeric_at_cap',len(gnum),'zero_phase_numeric_at_cap',len(znum),flush=True)
        if n in (4,5,6) and maxm==3:assert not gnum and not znum
        if maxm==2 and gnum:print("shifted nimber 2 witness",min(gnum),flush=True)
        key=(layers[-1],layers[-2])
        if key in seen:
            print('CYCLE',seen[key],r,'period',r-seen[key],flush=True)
            if n in (4,5,6) and maxm==3:
                tail={4:15,5:6,6:4}[n]
                assert r==tail+2 and layers[-1]==layers[-2]==layers[-3]
                for i,w in enumerate(stable):
                    special=n==4 and max(w)==3
                    for m in range(4):
                        exp=(0,True,0,False) if n==5 else (-S,bool(m),0,True) if special else (0,False,0,True)
                        assert layers[tail][4*i+m]==exp,(w,m,exp)
                print('asserted cap and geometric tail certificate',n,flush=True)
                i=stable.index(empty)
                print('empty r0 profiles',[(a/S,b,c/S,d) for a,b,c,d in layers[0][4*i:4*i+4]],flush=True)
            break
        seen[key]=r;g.cache_clear()
    print('cache',children.cache_info(),z.cache_info(),flush=True)
    return layers,stable
if __name__=='__main__':solve(*map(int,sys.argv[1:]))
