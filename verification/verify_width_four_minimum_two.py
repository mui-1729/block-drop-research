"""Verify the width-four minimum-two theorem and its 7x7 certificate.

The theorem itself is proved in proofs/width-four-minimum-two.md.
The first check is a finite sanity check of the exact minimax recurrence.
The second check replays only the already-existing finite policy and
replaces states covered by analytic local bounds; it is not a new search
for a 7x7 strategy.
"""
import json
from functools import lru_cache
from itertools import product
from math import inf
from verify_seven_v2_repaired import ROOT, moves, key
from verify_local_width_reduction import split

@lru_cache(None)
def exact_cost(x):
    """Minimum worst-case number of left S moves, right to move."""
    rm=moves(x,"R")
    return max((
        min((int(l.startswith("S"))+exact_cost(z)
             for l,z in moves(y,"L").items()), default=inf)
        for y in rm.values()
    ), default=0)

def verify_minimum_two():
    checked=0
    for x in product(range(1,21), repeat=4):
        if min(x)==2:
            assert exact_cost(x)==inf, (x,exact_cost(x))
            checked+=1
    assert checked==25345
    print("minimum-two theorem sanity check:",checked,"vectors; all R-winning")

def debt(m):
    r=m%5
    return 0 if r<=1 else 1 if r<=3 else 2

def exact_width_three(x):
    a,c,e=x
    m=min(x)
    if m%4 in (1,2):
        return inf
    if m%4==3:
        return (m+1)//4 if a==e==m else inf
    g=max(min(a,c),min(c,e))-m
    u=(0,0,3,2,1)[g%5]
    return m//4+u if g>=4*u else inf

def primitive(c,b):
    if len(c)<=1:
        return 0
    if len(c)==2:
        d=debt(min(c))
        return d-2*min(b,d//2)
    if len(c)!=3:
        return inf
    if exact_width_three(c)<=b:
        return 0
    m=min(c)
    if b>=1 and m in (3,4):
        return 1
    if m<=2:
        if c[1]<=2:
            return c[1]
        costs=[]
        for a in (c,c[::-1]):
            if a[0]<=2:
                r=min(a[1:])%5
                if a[0]==1:
                    costs.append(2 if r==3 or (r==4 and b==0) else 1)
                else:
                    costs.append(3 if r==4 and b==0 else 2)
        return min(costs,default=inf)
    return inf

def width_four_direct(c,b):
    if min(c)==2:
        return 0
    for a,m,n,d in (c,c[::-1]):
        if a>=3 and d>=3 and m==1 and n<=2:
            return 0
        if b>=1 and a>=3 and m==1 and n>=4 and d>=4 and min(n,d)<=7:
            return 0
        if b>=1 and m==n==3 and min(a,d)>=3 and max(a,d)>=6:
            return 0
        if b>=1 and m==n and m in (4,5) and min(a,d)>=4:
            return 0
    return 0 if b>=2 and all(6<=v<=7 for v in c) else inf

@lru_cache(None)
def bound(c,b,k):
    if k==0:
        return primitive(c,b)
    if len(c)<k:
        return bound(c,b,0 if k==3 else k-1)
    if len(c)>k:
        return inf
    prev=0 if k==3 else k-1
    values=[]
    for y in moves(c,"R").values():
        opts=[1+compose(y,b,prev)]
        for l,z in moves(y,"L").items():
            cost=int(l.startswith("S"))
            if cost<=b:
                opts.append(compose(z,b-cost,prev))
        values.append(min(opts))
    ans=max(values,default=0)
    if k==3:
        ans=min(ans,primitive(c,b))
    if k==4:
        ans=min(ans,width_four_direct(c,b))
    return ans

@lru_cache(None)
def compose(x,b,k):
    t,runs=split(x)
    D=sum(debt(min(c)) for c in runs if len(c)==2)
    runs=[c for c in runs if len(c)!=2]
    dp=[D-2*min(h,D//2) for h in range(b+1)]
    for c in runs:
        old=dp
        dp=[min(old[h-j]+bound(c,j,k) for j in range(h+1))
            for h in range(b+1)]
    return max(0,dp[b]-t)

def prune(old,k):
    seen=set()
    used={}
    cut=[]
    edges=0
    def visit(state):
        nonlocal edges
        if state in seen:
            return
        seen.add(state)
        if state not in old["policy"]:
            return
        s,bs=state.split(":")
        x=tuple(map(int,s))
        b=int(bs)
        assert len(x)==7 and key(x)==s and 0<=b<=3
        if compose(x,b,k)==0:
            cut.append(state)
            return
        row=old["policy"][state]
        used[state]=row
        rm=moves(x,"R")
        assert len(row)==len(rm) and {r for r,l in row}==set(rm)
        for r,l in row:
            y=moves(rm[r],"L")[l]
            cost=int(l.startswith("S"))
            assert cost<=b and sum(y)<sum(x)
            edges+=1
            visit(key(y)+":"+str(b-cost))
    visit(old["root"])
    return used,sorted(cut),dict(rows=len(used),edges=edges,cut=len(cut),visited=len(seen))

def verify_certificate():
    old=json.loads((ROOT/"verification/seven_right_first_upper3_structural_certificate.json").read_text(encoding="utf-8"))
    new=json.loads((ROOT/"verification/seven_right_first_upper3_width4_min2_certificate.json").read_text(encoding="utf-8"))
    rows,cut,stats=prune(old,7)
    assert stats==new["stats"],(stats,new["stats"])
    assert rows==new["policy"]
    assert cut==new["new_terminals"]
    assert new["root"]==old["root"]=="7777777:3"
    print("7x7 policy compression:",stats)
    print("PASS: exact policy replay with width-four minimum-two terminal rule")

if __name__=="__main__":
    verify_minimum_two()
    verify_certificate()
