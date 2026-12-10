"""Verify the exact low-core formula and the modular width-two pruning.

The low-core check enumerates only ternary words of lengths 1..9, as
a sanity check of the analytic formula, not as its proof.
The pruning check verifies the previously checked strategy and its
restriction, without a new game search.
"""
import json
from functools import lru_cache
from itertools import product
from verify_seven_right_first_upper3 import (
    ROOT, CERT, main as verify_original, moves, key,
)

def segment_value(x):
    n=len(x)//3
    run=0
    for v in tuple(x)+(0,):
        if v==2:
            run+=1
        else:
            n+=run//3
            run=0
    return n

def capacity(x):
    """Formula: maximize over the disjoint S pairs; interval DP."""
    n=len(x)
    dp=[-10**9]*(n+1)
    dp[0]=0
    for i in range(n):
        if x[i]==0:
            dp[i+1]=max(dp[i+1],dp[i])
            continue
        if i+1<n and x[i]==x[i+1]==2:
            dp[i+2]=max(dp[i+2],dp[i]+1)
        j=i
        while j<n and x[j]>0:
            j+=1
            a=dp[i]+segment_value(x[i:j])
            if j==n or x[j]==0:
                dp[j]=max(dp[j],a)
            if j+1<n and x[j]==x[j+1]==2:
                dp[j+2]=max(dp[j+2],a+1)
    return dp[n]

@lru_cache(None)
def right_only(x):
    return max((1+right_only(y) for y in moves(x,"R").values()),default=0)

def verify_capacity():
    count=0
    for n in range(1,10):
        for x in product(range(3),repeat=n):
            assert capacity(x)==right_only(x),x
            count+=1
    assert count==29523
    print("capacity formula sanity check:",count,"ternary vectors")

def width_two_terminal(x,b):
    touched=set()
    for m in moves(x,"R"):
        i=int(m[1:])-1
        touched.update(range(i,i+(2 if m[0]=="S" else 3)))
    p={i for i,v in enumerate(x) if v>=3 and i not in touched}
    t=sum(x[i]//3 for i in p)
    core=tuple(0 if i in p else v for i,v in enumerate(x))
    components=[]
    run=[]
    for v in core+(0,):
        if v:
            run.append(v)
        elif run:
            components.append(run)
            run=[]
    if any(len(c)>2 for c in components):
        return False
    residues=[min(c)%5 for c in components if len(c)==2]
    n23=sum(r in (2,3) for r in residues)
    n4=residues.count(4)
    return t>=n23+2*max(0,n4-b)

def verify_pruning():
    verify_original()
    pruned=json.loads((ROOT/"verification/seven_right_first_upper3_mod5_certificate.json").read_text(encoding="utf-8"))
    old=CERT["policy"]
    new=pruned["policy"]
    assert pruned["root"]==CERT["root"]
    seen=set()
    used=set()
    cut=set()
    edges=0
    def visit(id):
        nonlocal edges
        if id in seen:
            return
        seen.add(id)
        if id not in old:
            assert id not in new
            return
        k,bs=id.split(":")
        x=tuple(map(int,k))
        b=int(bs)
        if width_two_terminal(x,b):
            assert id not in new
            cut.add(id)
            return
        assert new[id]==old[id],id
        used.add(id)
        rm=moves(x,"R")
        assert {r for r,l in new[id]}==set(rm)
        for r,l in new[id]:
            y=moves(rm[r],"L")[l]
            c=int(l.startswith("S"))
            assert c<=b and sum(y)<sum(x)
            edges+=1
            visit(key(y)+":"+str(b-c))
    visit(pruned["root"])
    assert used==set(new)
    assert cut==set(pruned["width_two_terminals"])
    assert (len(used),edges,len(seen),len(cut))==(839,4446,2936,16)
    print("pruning PASS:",len(used),"policy rows,",edges,"edges,",len(cut),"new analytic terminals")

if __name__=="__main__":
    verify_capacity()
    verify_pruning()
