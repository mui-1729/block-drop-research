"""Constructive verification of the 405-shape image and 402 V-only image.
First run the accompanying C++ scan, saving stdout to /tmp/fivecascade_side.txt,
then run this Python script (optional first argument is that output path).
"""
from itertools import product
from functools import lru_cache
from collections import Counter
import sys

def stable(c):
    return max(c)<=3 and min(c[:4])==min(c[1:])==0
def image(c):
    return stable(c) and (max(c)<=2 or c.count(0)>=2 and 0 in c[1:4])
def event(b):
    n=len(b);d=[0]*n
    for i,x in enumerate(b):
        v=x&(x>>1)&(x>>2)&(x>>3);d[i]=v|v<<1|v<<2|v<<3
    for i in range(n-3):
        v=b[i]&b[i+1]&b[i+2]&b[i+3]
        for j in range(i,i+4):d[j]|=v
    return tuple((1<<((x&~y).bit_count()))-1 for x,y in zip(b,d)) if any(d) else None
def choose(mask,k):
    return sum(1<<i for i in [i for i in range(5) if mask>>i&1][:k])

def vtwozeros(x):
    j=next(i for i in range(1,4) if x[i]==0)
    k=next(i for i in range(5) if x[i]==0 and i!=j)
    O=[i for i in range(5) if i not in (j,k)]
    if k in (0,4):
        W=range(4) if k==0 else range(1,5)
        pair=[i for i in O if i in W];assert len(pair)==2
        A=dict(zip(pair,(7,28)));A[next(i for i in O if i not in W)]=25
    else:A=dict(zip(O,(7,28,7)))
    B=[0]*5;B[j]=1;B[k]=27
    for i in O:B[i]=choose(A[i],x[i])
    return tuple(B),j,1

def construct(x):
    if max(x)<=2 and 0 in x[1:4]:
        j=next(i for i in range(1,4) if x[i]==0)
        E=[24|((1<<v)-1) for v in x];E[j]=20
        i=max(0,min(j-1,2));w=3
        return tuple(v & ~16 if i<=k<i+3 else v for k,v in enumerate(E)),i,w
    if max(x)<=2:
        return (1,choose(7,x[1]+1),choose(28,x[2]+1),choose(25,x[3]+1),1),0,1
    return vtwozeros(x)

def vpred(x):
    return image(x) and not (x.count(0)==1 and 0 in x[1:4] and x.count(2)==4)
def vconstruct(x):
    if 0 not in x[1:4]:return construct(x)
    if x.count(0)>=2:return vtwozeros(x)
    j=next(i for i in range(1,4) if x[i]==0);i=x.index(1)
    far=4-i if i in (0,4) else -1
    E=[choose(27,v+2) for v in x];E[j]=5;E[i]=7
    if far>=0:E[far]=choose(28,x[far]+1)
    E[i]=0
    return tuple(E),i,1

def check(x,witness):
    B,i,w=witness;assert event(B) is None,(x,B)
    t=max(v.bit_length() for v in B[i:i+w]);d=4-w;assert t+d<=5
    E=list(B)
    for j in range(i,i+w):E[j]|=((1<<d)-1)<<t
    a=event(E);assert a is not None,(x,B,E)
    b=event(a);assert b is not None,(x,B,E,a)
    assert tuple(v.bit_count() for v in b)==x,(x,B,E,a,b)
    assert event(b) is None

@lru_cache(None)
def zwin(x,L):
    return (any if L else all)(zwin(y,not L) for y in zmoves(x,L))
def zmoves(x,L):
    for w in ((1,2) if L else (2,3)):
        for i in range(6-w):
            h=min(x[i:i+w])-(4-w)
            if h>=0:yield x[:i]+(h,)*w+x[i+w:]
if __name__=='__main__':
    path=sys.argv[1] if len(sys.argv)>1 else '/tmp/fivecascade_side.txt'
    side={tuple(map(int,l.split()[0])):int(l.split()[-1]) for l in open(path)}
    P={x for x in product(range(4),repeat=5) if image(x)}
    assert P==set(side),(P^set(side))
    for x in P:check(x,construct(x))
    print('constructive image',len(P),'reflection',len({min(x,x[::-1]) for x in P}),'all witnesses pass')
    counts=Counter()
    for x in P:
        f=tuple(5-v for v in x);p=zwin(f,1);q=zwin(f,0);counts[max(x),p,q]+=1
        if max(x)==3:assert not q
    print('terminal outcomes by maximum occupied height',sorted(counts.items()))
    pred={x for x in P if vpred(x)}
    assert pred=={x for x,m in side.items() if m&1}
    for x in pred:
        witness=vconstruct(x);assert witness[2]==1;check(x,witness)
    print('V inverse witnesses',len(pred),'all pass')
    print('V/S/H image counts',[sum(bool(m&(1<<i)) for m in side.values()) for i in range(3)])
