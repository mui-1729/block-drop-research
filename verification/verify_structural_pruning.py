"""Reproduce the structural pruning of the previously verified mod5 policy.

Only the given policy is traversed. The stopping rule is proved in
local-width-reduction.md, width-two-pooled-responses.md and
width-four-budget-families.md. Local one-round tests decrease the width
rank and are not full-height game-tree solves.
"""
import json
from functools import lru_cache
from math import inf
from verify_local_width_reduction import ROOT, moves, key, split, primitive

def debt(m):
    r=m%5
    return 0 if r<=1 else 1 if r<=3 else 2

def four(c,b):
    if len(c)!=4:
        return inf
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
def compose(x,b,k,pool,p4):
    t,runs=split(x)
    dp=[0]*(b+1)
    if pool:
        D=sum(debt(min(c)) for c in runs if len(c)==2)
        dp=[D-2*min(h,D//2) for h in range(b+1)]
        runs=[c for c in runs if len(c)!=2]
    for c in runs:
        dp=[min(dp[h-j]+bound(c,j,k,pool,p4) for j in range(h+1)) for h in range(b+1)]
    return max(0,dp[b]-t)

@lru_cache(None)
def bound(c,b,k,pool,p4):
    if k==0:
        return primitive(c,b)
    if len(c)<k:
        return bound(c,b,0 if k==3 else k-1,pool,p4)
    if len(c)>k:
        return inf
    prev=0 if k==3 else k-1
    values=[]
    for y in moves(c,"R").values():
        opts=[1+compose(y,b,prev,pool,p4)]
        for l,z in moves(y,"L").items():
            cost=int(l.startswith("S"))
            if cost<=b:
                opts.append(compose(z,b-cost,prev,pool,p4))
        values.append(min(opts))
    ans=max(values,default=0)
    if k==3:
        ans=min(ans,primitive(c,b))
    if k==4 and p4:
        ans=min(ans,four(c,b))
    return ans

def prune(old,k,pool,p4):
    seen=set()
    used={}
    cut=[]
    edges=0
    def visit(id):
        nonlocal edges
        if id in seen:
            return
        seen.add(id)
        if id not in old["policy"]:
            return
        s,bs=id.split(":")
        x=tuple(map(int,s))
        b=int(bs)
        assert len(x)==7 and key(x)==s and 0<=b<=3
        if compose(x,b,k,pool,p4)==0:
            cut.append(id)
            return
        row=old["policy"][id]
        used[id]=row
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

def main():
    old=json.loads((ROOT/"verification/seven_right_first_upper3_mod5_certificate.json").read_text(encoding="utf-8"))
    new=json.loads((ROOT/"verification/seven_right_first_upper3_structural_certificate.json").read_text(encoding="utf-8"))
    for stage,expected in new["stages"].items():
        k,pool,p4=map(int,stage.split(":"))
        rows,cut,stats=prune(old,k,bool(pool),bool(p4))
        assert stats==expected,(stage,stats)
        print(stage,stats)
        if stage=="7:1:1":
            assert rows==new["policy"] and cut==new["local_terminals"]
    assert new["root"]==old["root"]=="7777777:3"
    print("PASS: structural pruning relative to verified mod5 policy")

if __name__=="__main__":
    main()
