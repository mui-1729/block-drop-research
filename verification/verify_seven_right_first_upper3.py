"""Verify the finite 7x7 right-first upper bound of three squares.

No strategy search: every nonterminal state has a fixed explicit response table.
All analytic terminals use protected-column-square-budget-correction.md.
"""
import json
from functools import lru_cache
from verify_seven_v2_repaired import (
    ROOT, DATA, ZERO, canon, key, moves, terminal0, terminal1,
    read_rows, verify_zero_table, verify_branch,
)

CERT = json.loads((ROOT/"verification/seven_right_first_upper3_certificate.json").read_text(encoding="utf-8"))

def build_known():
    verify_zero_table()
    known = {k:0 for k in ZERO if len(k)==7}
    def add(x,n):
        k=key(x)
        known[k]=min(known.get(k,99),n)
    for name,meta in DATA["branches"].items():
        verify_branch(name,meta)
        if len(meta["rootState"])!=7:
            continue
        rows=read_rows(name,meta)
        @lru_cache(None)
        def cost(i):
            x,es=rows[i]
            if i.startswith("B"):
                n=0 if terminal0(x) or key(x) in ZERO else 1
                if n:
                    assert terminal1(x)
            else:
                n=max((int(l.startswith("S"))+cost(d) for r,l,d in es),default=0)
            add(x,n)
            return n
        assert cost(meta["root"])==meta["max"]
    # Check all eleven connections before treating the V2 root as known.
    x=(7,4,7,7,7,7,7)
    rm=moves(x,"R")
    assert set(rm)==set(DATA["opening"])
    for r,(l,d,b) in DATA["opening"].items():
        y=moves(rm[r],"L")[l]
        assert b+int(l.startswith("S"))<=2
        if d=="reserve":
            assert b==1 and terminal1(y)
        elif d=="width-five-h7-one-square":
            assert y==(0,0,7,7,7,7,7)
            assert DATA["branches"][d]["max"]==1
            assert tuple(DATA["branches"][d]["rootState"])==(7,)*5
        else:
            assert canon(y)==canon(tuple(DATA["branches"][d]["rootState"]))
            assert DATA["branches"][d]["max"]<=b
    add(x,2)
    return known

def budget_terminal(x,b):
    rm=moves(x,"R")
    touched=set()
    for m in rm:
        i=int(m[1:])-1
        touched.update(range(i,i+(2 if m[0]=="S" else 3)))
    p={i for i,v in enumerate(x) if v>=3 and i not in touched}
    t=sum(x[i]//3 for i in p)
    core=tuple(0 if i in p else v for i,v in enumerate(x))
    q=n=0
    for v in core+(0,):
        if v:
            n+=1
        else:
            q+=n//3
            n=0
    M=sum(min(v,2) for v in core)
    return t>q and M<=7*b+3*t-1+(3 if max(core)<=2 else 0)

def main():
    known=build_known()
    table=CERT["policy"]
    visited=set()
    used=set()
    counts={}
    edges=0
    def visit(id):
        nonlocal edges
        if id in visited:
            return
        visited.add(id)
        k,bs=id.split(":")
        x=tuple(map(int,k))
        b=int(bs)
        assert len(x)==7 and all(0<=v<=7 for v in x) and key(x)==k and 0<=b<=3
        if terminal0(x):
            reason="reserve0"
        elif b>=1 and terminal1(x):
            reason="reserve1"
        elif budget_terminal(x,b):
            reason="budget"
        elif known.get(k,99)<=b:
            reason="known"
        else:
            reason=None
        if reason:
            counts[reason]=counts.get(reason,0)+1
            return
        used.add(id)
        es=table[id]
        rm=moves(x,"R")
        assert len(es)==len(rm) and {e[0] for e in es}==set(rm),(id,"coverage")
        for r,l in es:
            c=int(l.startswith("S"))
            assert c<=b
            y=moves(rm[r],"L")[l]
            assert sum(y)<sum(x)
            edges+=1
            visit(key(y)+":"+str(b-c))
    assert CERT["root"]=="7777777:3"
    visit(CERT["root"])
    assert used==set(table)
    print("policy rows",len(used),"edges",edges,"visited",len(visited),"terminal reasons",counts)
    print("PASS: empty right-first 7x7 has a three-square strategy.")
if __name__=="__main__":
    main()
