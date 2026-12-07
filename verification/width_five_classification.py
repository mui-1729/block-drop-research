"""Width 5 partizan game: exact small-height cycles and inductive certificates."""
from functools import lru_cache
from itertools import product

@lru_cache(None)
def lw(a,t):
    for k,c in ([(1,3),(2,2)] if t==0 else [(2,2),(3,1)]):
        for i in range(6-k):
            m=min(a[i:i+k])-c
            if m>=0:
                v=lw(a[:i]+(m,)*k+a[i+k:],1-t)
                if v==(t==0):
                    return v
    return t==1

def model(h):
    lines=[15<<(y*5+i) for y in range(h) for i in range(2)]
    lines += [sum(1<<(5*(y+j)+i) for j in range(4))
              for i in range(5) for y in range(h-3)]
    cols=[sum(1<<(5*y+i) for y in range(h)) for i in range(5)]
    def packed(a):
        return sum(1<<(5*y+i) for i,v in enumerate(a) for y in range(v))
    def heights(b):
        return tuple(((b&c).bit_length()-1)//5+1 if b&c else 0 for c in cols)
    @lru_cache(None)
    def moves(b,t):
        a=heights(b);out=[]
        for k,c in ([(1,3),(2,2)] if t==0 else [(2,2),(3,1)]):
            for i in range(6-k):
                y=max(a[i:i+k])
                if y+c>h:continue
                v=b|sum(((1<<k)-1)<<(5*j+i) for j in range(y,y+c))
                seq=[v]
                while True:
                    rm=0
                    for line in lines:
                        if v&line==line:rm|=line
                    if not rm:break
                    v=packed(tuple(((v&~rm)&col).bit_count() for col in cols))
                    seq.append(v)
                assert len(seq)<=3
                out.append(tuple(seq))
        return out
    def play(seq,r):
        used=min(r,len(seq)-1)
        return seq[used],r-used
    def win0(b,t):
        return lw(tuple(h-x for x in heights(b)),t)
    return packed,moves,play,win0

def invariant(h):
    packed,moves,play,win0=model(h)
    C={packed(a) for a in product(range(4),repeat=5)}
    rules={}
    for b in C:
        clauses=[]
        # r>=5 is equivalent to r=5 for whether the budget runs out in two moves.
        for r in range(1,6):
            for s in moves(b,1):
                p,q=play(s,r)
                if q==0:
                    if not win0(p,0):clauses.append(set())
                    continue
                options=set();done=False
                for z in moves(p,0):
                    u,v=play(z,q)
                    if v==0:
                        if win0(u,1):done=True;break
                    elif u in C:options.add(u)
                if not done:clauses.append(options)
        rules[b]=clauses
    good=C.copy()
    while True:
        new={b for b in good if all(opts&good for opts in rules[b])}
        if new==good:break
        good=new
    left=all(any((win0(u,1) if v==0 else u in good)
                 for u,v in (play(z,r) for z in moves(0,0)))
             for r in range(1,4))
    assert 0 in good and left
    print('invariant',h,len(good),'empty R',0 in good,'empty L',left)
    return len(good)

def full(h):
    _,moves,play,win0=model(h)
    # All reachable states with positive remaining budget: clear to stability.
    seen={(0,0),(0,1)};todo=list(seen);trans={}
    while todo:
        b,t=todo.pop();opts=moves(b,t);trans[b,t]=opts
        for seq in opts:
            q=(seq[-1],1-t)
            if q not in seen:seen.add(q);todo.append(q)
    order=sorted(seen,key=lambda x:(-x[0].bit_count(),x))
    base={q:win0(*q) for q in order};tables=[base];signatures={}
    print('full h',h,'states',len(seen),'r0',base[0,0],base[0,1])
    for r in range(1,501):
        d={}
        for b,t in order:
            out=[]
            for seq in trans[b,t]:
                p,k=play(seq,r)
                val=win0(p,1-t) if k==0 else (d if k==r else tables[k])[p,1-t]
                out.append(val)
            d[b,t]=any(out) if t==0 else all(out)
        tables.append(d)
        print(r,int(d[0,0]),int(d[0,1]))
        if r>=2:
            sig=(bytes(tables[r-1][q] for q in order),bytes(d[q] for q in order))
            if sig in signatures:
                print('repeat',signatures[sig],r,'h',h)
                return len(seen),signatures[sig],r,[(d[0,0],d[0,1]) for d in tables]
            signatures[sig]=r
    raise AssertionError("period not found")

if __name__=='__main__':
    expected=[(False,False),(False,False),(True,True),(True,True),
              (False,False),(True,False)]+[(True,True)]*4
    for h in range(1,11):
        got=(lw((h,)*5,0),lw((h,)*5,1))
        assert got==expected[h-1],(h,got)
        print('r0',h,got)
    assert [invariant(h) for h in range(6,11)]==[340,861,978,1024,1024]
    stats=[(5,2,3),(42,2,3),(1968,4,6),(2831,11,12),(3496,7,8)]
    for h in range(1,6):
        count,start,end,vals=full(h)
        assert (count,start,end)==stats[h-1]
        for r,v in enumerate(vals):
            expected=(False,False) if h<=2 or (h==5 and r==0) or (h==4 and r>=8) else (True,False) if h==4 and 5<=r<=7 else (True,True)
            assert v==expected,(h,r,v)
