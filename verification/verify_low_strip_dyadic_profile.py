"""Exact numeric-envelope arithmetic and dyadic-context nimber saturation.
Raw Conway comparisons are independent of the predicted endpoint profiles.
"""
from functools import cache
from fractions import Fraction as F
from itertools import product
from random import Random
from verify_low_strip_internal_gap import raw, num, le, add, form, moves, compress, Z, nodes
from verify_low_strip_nimber_context import nim, matching

# A profile (lo, lo_closed, hi, hi_closed) means x<=G iff x<lo or x=lo
# and lo_closed; G<=x iff x>hi or x=hi and hi_closed.
def floor(x):return x.numerator//x.denominator
def ceil(x):return -floor(-x)

def simplest(L, Lclosed, R, Rclosed):
    # Return None for the empty allowed interval. None endpoints are infinite.
    if L is not None and R is not None:
        if L>R or (L==R and not(Lclosed and Rclosed)):return None
        if L==R:return L
    def integer_limits(scale):
        lo=None if L is None else ceil(L*scale) if Lclosed else floor(L*scale)+1
        hi=None if R is None else floor(R*scale) if Rclosed else ceil(R*scale)-1
        return lo,hi
    lo,hi=integer_limits(1)
    if lo is None or hi is None or lo<=hi:
        return F(lo if lo is not None and lo>0 else hi if hi is not None and hi<0 else 0)
    scale=2
    while True:
        lo,hi=integer_limits(scale)
        if lo<=hi:
            assert lo==hi
            return F(lo,scale)
        scale*=2

def combine(left,right):
    L=max((p[0] for p in left),default=None)
    R=min((p[2] for p in right),default=None)
    lb=any(p[0]==L and p[1] for p in left)
    rb=any(p[2]==R and p[3] for p in right)
    q=simplest(L,not lb,R,not rb)
    if q is not None:return q,True,q,True
    assert L is not None and R is not None
    return R,not rb,L,not lb

@cache
def exact_profile(w,m):
    cap=matching(w)+1
    if m>cap:return exact_profile(w,cap)
    left=[exact_profile(z,m) for z in moves(w,0)]
    right=[exact_profile(z,m) for z in moves(w,1)]
    smaller=[exact_profile(w,j) for j in range(m)]
    return combine(left+smaller,right+smaller)

@cache
def abstract_profile(g):
    return combine(*([abstract_profile(h) for h in nodes[g][p]] for p in (0,1)))

@cache
def dyad(x):
    x=F(x)
    if x.denominator==1:return num(x.numerator)
    d=F(1,x.denominator)
    return form([dyad(x-d)],[dyad(x+d)])

def predict(p,x):
    lo,lc,hi,hc=p
    return x<lo or (x==lo and lc),x>hi or (x==hi and hc)

def check_profile(g,p):
    lo,lc,hi,hc=p
    assert lo<=hi
    if lo==hi and lc and hc:
        assert le(g,dyad(lo)) and le(dyad(lo),g),(p,'numeric')
    # Endpoints, the open interval between them, and points outside both.
    probes={lo-F(1,8),lo,lo+F(1,8),hi-F(1,8),hi,hi+F(1,8),(lo+hi)/2}
    for x in probes:
        y=dyad(x)
        assert predict(p,x)==(le(y,g),le(g,y)),(p,x,predict(p,x),(le(y,g),le(g,y)))
    return len(probes)

def board_check(w,ms):
    g=raw(w);v,Q=compress(w);total=0
    for m in ms:
        p=exact_profile(v,m);p=(p[0]-Q,p[1],p[2]-Q,p[3])
        h=add(g,nim(m));total+=check_profile(h,p)
        # Also compare to the unsaturated independent profile of the actual raw game.
        assert p==abstract_profile(h),(w,m,p,abstract_profile(h))
    return total

def main():
    c=d=0
    for n in range(7):
        for w in product((0,1,2),repeat=n):
            d+=board_check(w,range(5));c+=5
    print('low vectors width 0..6: profiles',c,'direct numeric comparisons',d,flush=True)
    c=d=0
    for n in range(7,10):
        for w in product((1,2),repeat=n):
            ms=(0,1,2,matching(w)+1,matching(w)+2)
            d+=board_check(w,ms);c+=len(ms)
    print('positive words width 7..9: profiles',c,'direct numeric comparisons',d,flush=True)
    rng=Random(1729);c=d=0
    for _ in range(90):
        w=tuple(rng.choices((0,1,2),weights=(3,4,3),k=rng.randint(8,17)))
        ms=(0,1,2,matching(w)+1,matching(w)+3)
        d+=board_check(w,ms);c+=len(ms)
    print('random low words width 8..17: profiles',c,'direct numeric comparisons',d,flush=True)
    # General game forms, including arbitrary numbers, switches and non-numberish games.
    pool=[dyad(F(i,4)) for i in range(-8,9)]+[nim(i) for i in range(5)]
    c=d=0
    for _ in range(400):
        L=rng.choices(pool,k=rng.randrange(4));R=rng.choices(pool,k=rng.randrange(4))
        h=form(L,R);pool.append(h)
        p=abstract_profile(h);d+=check_profile(h,p);c+=1
    print('general short game profiles',c,'direct numeric comparisons',d,flush=True)
    # General rank saturation: direct arbitrary dyadic shifts, no predicted cutoff in raw form.
    @cache
    def rank(g,p):
        return max([0]+[rank(h,p)+(q==p) for q in (0,1) for h in nodes[g][q]])
    c=d=0
    for g in pool[::4]:
        cap=min(rank(g,0),rank(g,1))+1
        p=abstract_profile(add(g,nim(cap)))
        for m in (cap+1,cap+2):
            h=add(g,nim(m));assert abstract_profile(h)==p,(g,cap,m,p)
            d+=check_profile(h,p);c+=1
    print('general rank saturation: profiles',c,'direct numeric comparisons',d,flush=True)
if __name__=='__main__':main()
