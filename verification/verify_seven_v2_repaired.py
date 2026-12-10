"""Verify repaired V2 upper bound using only explicit certificates and analytic lemmas.

No minimax search. No enumeration of all height vectors.
"""
import json
import re
from pathlib import Path
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT/"verification/seven_v2_repaired_certificate.json").read_text(encoding="utf-8"))
ZERO = DATA["zero"]

def canon(x):
    return min(x,x[::-1])

def key(x):
    return "".join(map(str,canon(x)))

def moves(x,side):
    specs = {"R":(("S",2),("H",3)), "V":(("V",1),), "L":(("V",1),("S",2))}[side]
    out={}
    for name,k in specs:
        for i in range(len(x)-k+1):
            a=min(x[i:i+k])-(4-k)
            if a>=0:
                out[name+str(i+1)] = x[:i]+(a,)*k+x[i+k:]
    return out

def reserve(x):
    rm=moves(x,"R")
    touched=set()
    for m in rm:
        i=int(m[1:])-1
        touched.update(range(i,i+(2 if m[0]=="S" else 3)))
    p={i for i,v in enumerate(x) if v>=3 and i not in touched}
    t=sum(x[i]//3 for i in p)
    core=tuple(0 if i in p else v for i,v in enumerate(x))
    q=u=n=mass=0
    for v in core+(0,):
        if v:
            n+=1
            mass+=min(v,2)
        else:
            q+=n//3
            u+=mass//3
            n=mass=0
    return t,q,u,max(core,default=0)<=2,any(m[0]=="S" for m in rm),not rm

def terminal0(x):
    t,q,u,low,has_s,no_r=reserve(x)
    return no_r or (not has_s and t>=q) or t>u or (low and t>=u)

def terminal1(x):
    t,q,*_=reserve(x)
    return len(x)<=7 and t>q

def verify_zero_table():
    for k,edges in ZERO.items():
        x=tuple(map(int,k))
        assert key(x)==k
        rm=moves(x,"R")
        assert len(edges)==len(rm) and {e[0] for e in edges}==set(rm),(k,"coverage")
        for r,v,d in edges:
            y=moves(rm[r],"V")[v]
            assert key(y)==d and sum(y)<sum(x)
            assert terminal0(y) or d in ZERO,(k,r,v,d)

EDGE=re.compile(r"([SH])(?:\((\d+),\d+\)|(\d+)-\d+)\s*→\s*([VS])(?:\((\d+),\d+\)|(\d+)-\d+)\s*→\s*([BCDNMX]\d+)")
ROW=re.compile(r"^\|\s*([BCDNM]\d+)\s*\|\s*\(([\d,\s]+)\)\s*\|(.*)$",re.M)
START=re.compile(r"^\|\s*([SH])(\d+)-\d+\s*\|\s*([VS])(\d+)-\d+\s*\|\s*([CM]\d+)\s*\|",re.M)

def read_rows(name,meta):
    text=(ROOT/"proofs"/(name+".md")).read_text(encoding="utf-8")
    rows={}
    for m in ROW.finditer(text):
        x=tuple(map(int,m[2].split(",")))
        es=[(e[1]+(e[2] or e[3]),e[4]+(e[5] or e[6]),e[7]) for e in EDGE.finditer(m[3])]
        assert m[1] not in rows
        rows[m[1]]=(x,es)
    root=meta["root"]
    if root in ("X0","START"):
        rows[root]=(tuple(meta["rootState"]),[(m[1]+m[2],m[3]+m[4],m[5]) for m in START.finditer(text)])
    return rows

def verify_branch(name,meta):
    rows=read_rows(name,meta)
    root=meta["root"]
    bad=set()
    visited=set()
    @lru_cache(None)
    def cost(i):
        visited.add(i)
        x,es=rows[i]
        if i.startswith("B"):
            if terminal0(x) or key(x) in ZERO:
                return 0
            assert terminal1(x),(name,i,"uncertified terminal")
            bad.add(i)
            return 1
        rm=moves(x,"R")
        assert len(es)==len(rm) and {e[0] for e in es}==set(rm),(name,i,"coverage")
        costs=[]
        for r,l,d in es:
            y=moves(rm[r],"L")[l]
            assert canon(y)==canon(rows[d][0]) and sum(y)<sum(x),(name,i,r,l,d)
            costs.append(int(l.startswith("S"))+cost(d))
        return max(costs,default=0)
    n=cost(root)
    assert n==meta["max"] and sorted(bad)==meta["bad"],(name,n,bad)
    assert len(visited)==meta["visited"]
    assert rows[root][0]==tuple(meta["rootState"])
    return n,rows[root][0]

def main():
    verify_zero_table()
    branches={k:verify_branch(k,v) for k,v in DATA["branches"].items()}
    x=(7,4,7,7,7,7,7)
    rm=moves(x,"R")
    assert set(rm)==set(DATA["opening"])
    for r,(l,d,b) in DATA["opening"].items():
        y=moves(rm[r],"L")[l]
        assert b+int(l.startswith("S"))<=2
        if d=="reserve":
            assert b==1 and terminal1(y)
        elif d=="width-five-h7-one-square":
            assert y==(0,0,7,7,7,7,7) and branches[d]==(1,(7,)*5)
        else:
            assert branches[d][0]<=b and canon(y)==canon(branches[d][1])
    print("zero supplement:",len(ZERO),"states,",sum(map(len,ZERO.values())),"edges")
    print("repaired branches:",{k:v[0] for k,v in branches.items()})
    print("PASS: all eleven Right responses after V2 use at most two Left squares.")

if __name__=="__main__":
    main()
