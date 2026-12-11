"""Check local width-reduction pruning without a full game solve."""
import json
from functools import lru_cache
from math import inf
from verify_seven_right_first_upper3 import ROOT, moves, key

def split(x):
    touched=set()
    for m in moves(x,"R"):
        i=int(m[1:])-1
        touched.update(range(i,i+(2 if m[0]=="S" else 3)))
    p={i for i,v in enumerate(x) if v>=3 and i not in touched}
    t=sum(x[i]//3 for i in p)
    runs=[]
    run=[]
    for i,v in enumerate(x+(0,)):
        if v and i not in p:
            run.append(v)
        elif run:
            runs.append(tuple(run))
            run=[]
    return t,runs

def primitive(c,b):
    if len(c)<=1:
        return 0
    if len(c)==2:
        r=min(c)%5
        return 0 if r<=1 else 1 if r<=3 else 0 if b else 2
    if len(c)!=3:
        return inf
    m=min(c)
    if m<=2:
        if c[1]<=2:
            return c[1]
        costs=[]
        for a in (c,c[::-1]):
            if a[0]<=2:
                r=min(a[1:])%5
                if a[0]==1:
                    costs.append(2 if r==3 or (r==4 and not b) else 1)
                else:
                    costs.append(3 if r==4 and not b else 2)
        return min(costs)
    if b>=1 and (c==(3,3,3) or (m==4 and min(c[:2])<=5 and min(c[1:])<=5)):
        return 0
    if b>=2 and c==(7,7,7):
        return 0
    return inf

@lru_cache(None)
def compose(x,b,k):
    t,runs=split(x)
    dp=[0]*(b+1)
    for c in runs:
        dp=[min(dp[h-j]+bound(c,j,k) for j in range(h+1)) for h in range(b+1)]
    return max(0,dp[b]-t)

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
        options=[1+compose(y,b,prev)]
        for l,z in moves(y,"L").items():
            cost=int(l.startswith("S"))
            if cost<=b:
                options.append(compose(z,b-cost,prev))
        values.append(min(options))
    result=max(values,default=0)
    return min(result,primitive(c,b)) if k==3 else result

def prune(old,k):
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
        if compose(x,b,k)==0:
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
    new=json.loads((ROOT/"verification/seven_right_first_upper3_local_width5_certificate.json").read_text(encoding="utf-8"))
    for name,k in (("primitive",0),("width3",3),("width4",4),("width5",5)):
        rows,cut,stats=prune(old,k)
        assert stats==new["stages"][name],(name,stats)
        print(name,stats)
    assert rows==new["policy"] and cut==new["local_terminals"] and new["root"]==old["root"]
    print("PASS: local-width pruning relative to verified mod5 policy")

if __name__=="__main__":
    main()
