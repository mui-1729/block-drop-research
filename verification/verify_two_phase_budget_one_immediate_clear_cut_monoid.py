from functools import lru_cache as cache
from itertools import product
from collections import defaultdict
import random

# Short-game nodes and independent order on zero-budget empty-height games.
nodes=[]; ids={}
def mk(l=(),r=()):
    k=(tuple(sorted(set(l))),tuple(sorted(set(r))))
    if k not in ids: ids[k]=len(nodes);nodes.append(k)
    return ids[k]
z=mk()
@cache(None)
def le(a,b):
    return not any(le(b,x) for x in nodes[a][0]) and not any(le(x,a) for x in nodes[b][1])
@cache(None)
def add(a,b):
    if a==z:return b
    if b==z:return a
    return mk([add(x,b) for x in nodes[a][0]]+[add(a,x) for x in nodes[b][0]],[add(x,b) for x in nodes[a][1]]+[add(a,x) for x in nodes[b][1]])
@cache(None)
def neg(a):return mk([neg(x) for x in nodes[a][1]],[neg(x) for x in nodes[a][0]])
reps=[]
@cache(None)
def cls(a):
    for b in reps:
        if le(a,b) and le(b,a):return b
    reps.append(a);return a
@cache(None)
def g(h):
    out=[]
    for L in (True,False):
        o=[]
        for k,d in ([(1,3)] if L else [(3,1)])+[(2,2)]:
            for i in range(len(h)-k+1):
                t=min(h[i:i+k])
                if t>=d:o.append(g(h[:i]+(t-d,)*k+h[i+k:]))
        out.append(o)
    return mk(*out)
@cache(None)
def moves(b,L):
    o=[]
    for k,d in ([(1,3)] if L else [(3,1)])+[(2,2)]:
        for i in range(5-k):
            t=max(v.bit_length() for v in b[i:i+k])
            if t+d<=4:
                m=((1<<d)-1)<<t
                o.append((('V' if k==1 else 'H' if k==3 else 'S')+str(i+1),b[:i]+tuple(v|m for v in b[i:i+k])+b[i+k:]))
    return o
@cache(None)
def deletion(b):
    a=b[0]&b[1]&b[2]&b[3];d=tuple(a|(15 if v==15 else 0) for v in b)
    return tuple((v&~m).bit_count() for v,m in zip(b,d)) if any(d) else None
def gv(p):return cls(g(tuple(4-v for v in p)))
def ant(xs,L):
    xs=set(map(cls,xs))
    return tuple(sorted(x for x in xs if not any(x!=y and (le(x,y) if L else le(y,x)) for y in xs)))
def signature(b):
    p=tuple(v.bit_count() for v in b);e=[]
    for L in (True,False):
        d=tuple(deletion(v) for _,v in moves(b,L))
        if None in d:return None
        e.append(d)
    v=gv(p)
    return (v,ant((add(gv(t),neg(v)) for t in e[0]),True),ant((add(gv(t),neg(v)) for t in e[1]),False)),(p,tuple(sorted(set(e[0]))),tuple(sorted(set(e[1]))))
def combine(s,t):return cls(add(s[0],t[0])),ant(s[1]+t[1],True),ant(s[2]+t[2],False)
def cut(s):return mk([add(s[0],a) for a in s[1]],[add(s[0],a) for a in s[2]])
def direct(bs):
    out=[[],[]]
    for i,b in enumerate(bs):
        for j,L in enumerate((True,False)):
            for _,e in moves(b,L):
                p=deletion(e);assert p is not None
                a=gv(p)
                for k,c in enumerate(bs):
                    if i!=k:a=add(a,gv(tuple(v.bit_count() for v in c)))
                out[j].append(a)
    return mk(*out)

# Separate raw cell-set solver, with global compaction.
@cache(None)
def cellwin(bs,r,L):
    for j,b in enumerate(bs):
        for k,d in ([(1,3)] if L else [(3,1)])+[(2,2)]:
            for i in range(5-k):
                t=max((y+1 for x,y in b if i<=x<i+k),default=0)
                if t+d>4:continue
                new=list(bs)
                new[j]=b|frozenset((x,y) for x in range(i,i+k) for y in range(t,t+d))
                s=r
                if r:
                    ds=[]
                    for c in new:
                        ds.append(frozenset().union(*(frozenset((x,y) for y in range(4)) for x in range(4) if all((x,y) in c for y in range(4))),*(frozenset((x,y) for x in range(4)) for y in range(4) if all((x,y) in c for x in range(4)))))
                    if any(ds):
                        new=[frozenset((x,y) for x in range(4) for y in range(sum(a==x for a,_ in c-e))) for c,e in zip(new,ds)]
                        s=0
                if cellwin(tuple(new),s,not L)==L:return L
    return not L
def cells(b):return frozenset((x,y) for x,m in enumerate(b) for y in range(4) if m>>y&1)

if __name__=='__main__':
    groups=defaultdict(list);raw=set();count=0;terminal=0
    for b in product(range(15),repeat=4):
        if deletion(b) is not None:continue
        sig=signature(b)
        if sig is None:continue
        s,t=sig;groups[s].append((b,t));raw.add(t);count+=1;terminal+=not(s[1] or s[2])
    print('eligible',count,'terminal',terminal,'raw signatures',len(raw),'value signatures',len(groups),'reps',len(reps),'nodes',len(nodes))
    assert (count,terminal,len(raw),len(groups))==(30237,16970,2425,703)
    assert signature((0,1,5,13))[0]==signature((0,2,11,11))[0]
    random.seed(1729)
    allb=[(b,s) for s,bs in groups.items() for b,t in bs]
    for i in range(60):
        bs,ss=zip(*(random.choice(allb) for _ in range(random.randint(1,2))))
        s=(z,(),())
        for t in ss:s=combine(s,t)
        a,b=cut(s),direct(bs)
        assert le(a,b) and le(b,a)
    print('verified 60',le.cache_info())
    for i in range(20):
        bs,ss=zip(*(random.choice(allb) for _ in range(2)))
        a=cut(combine(*ss));cs=tuple(map(cells,bs))
        assert cellwin(cs,1,True)==(not le(a,z))
        assert cellwin(cs,1,False)==le(z,a)
    print('verified raw-cell 20 pairs / 40 turn bits',cellwin.cache_info())
