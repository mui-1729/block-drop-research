"""4x4 cascade origin and end-pair boundary formula checks, Python 3.10+."""
from functools import lru_cache
from itertools import product
from collections import Counter

@lru_cache(None)
def event(b):
    d=[0]*4
    for i,x in enumerate(b):
        v=x&(x>>1)&(x>>2)&(x>>3)
        d[i]=v|(v<<1)|(v<<2)|(v<<3)
    v=b[0]&b[1]&b[2]&b[3]
    d=[x|v for x in d]
    return tuple((1<<((x&~y).bit_count()))-1 for x,y in zip(b,d)) if any(d) else None

def moves(b,t):
    for w in ((1,2) if t==0 else (2,3)):
        h=4-w
        for i in range(5-w):
            a=max(x.bit_length() for x in b[i:i+w])
            if a+h>4:continue
            y=list(b)
            for j in range(i,i+w):y[j]|=((1<<h)-1)<<a
            yield 'VSH'[w-1]+str(i+1),tuple(y)

def origin(c):
    if sum(c)==1:return 'I'
    if sorted(c)==[0,0,1,2] and any(sorted(c[i:i+2])==[0,1] for i in range(3)):return 'II'
    if any(sorted(c[i:i+2])==[0,1] and sorted(c[:i]+c[i+2:]) in ([2,2],[2,3]) for i in range(3)):return 'III'
    return ''

def paths(b,t,path=()):
    for m,y in moves(b,t):
        a=event(y)
        if a is not None:
            if event(a) is not None:yield path+(m,)
        else:
            # No-clear occupancy strictly increases; recurse to its natural end.
            yield from paths(y,1-t,path+(m,))

@lru_cache(None)
def zwin(x,t):
    children=[]
    for w in ((1,2) if t==0 else (2,3)):
        for i in range(5-w):
            h=min(x[i:i+w])-(4-w)
            if h>=0:children.append(zwin(x[:i]+(h,)*w+x[i+w:],1-t))
    return (any if t==0 else all)(children)

@lru_cache(None)
def win(b,r,t):
    if not r:return zwin(tuple(4-x.bit_length() for x in b),t)
    children=[]
    for _,y in moves(b,t):
        k=r
        while k and (a:=event(y)) is not None:y=a;k-=1
        children.append(win(y,k,1-t))
    return (any if t==0 else all)(children)

def boundary(c,r,t):
    return win(tuple((1<<int(x))-1 for x in c),r,t)

def formula(r):
    P=lambda c:boundary(c,r-1,0)
    Q=lambda c:boundary(c,r-1,1)
    p=Q('0001') or Q('0110') or P('1012') and P('1102') and Q('0101')
    q=P('0110') and (Q('0023') or Q('1001') or P('0301') and P('2033'))
    return p,q

if __name__=='__main__':
    cnt=Counter();reps=Counter()
    for c in product(range(4),repeat=4):
        if min(c):continue
        b=tuple((1<<x)-1 for x in c)
        p=[list(paths(b,t)) for t in (0,1)]
        k=origin(c)
        assert bool(p[0])==bool(p[1])==bool(k),(c,p,k)
        assert all(len(path)<=2 for ps in p for path in ps)
        cnt[k]+=1
        if c<=c[::-1]:reps[k]+=1
    assert cnt=={'':143,'I':4,'II':10,'III':18}
    print('350 origin conditions:',dict(cnt),'reflection',dict(reps))
    vals=[]
    for r in range(1,18):
        p,q=formula(r)
        assert (p,q)==(boundary('1001',r,0),boundary('1001',r,1))
        vals.append('L' if p and q else 'N' if p else 'P' if q else 'R')
    print('r=1..17:', ''.join(vals),'zero residues:',[i+1 for i,x in enumerate(vals) if x=='P'])
    print('boundary cache',win.cache_info())
