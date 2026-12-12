from verify_multilevel_switch_boundary import C, F, N, form, z, star, num, le, rel, add, neg, L, mul, total
from itertools import product
from collections import Counter
import random

@C(None)
def S(t,a=0,b=0):
    r=t/2
    return form([add(num(r),star if a else z)],[add(num(-r),star if b else z)])
@C(None)
def D(t):return add(S(t),S(t,0,1))
TS=(F(1,2),F(1),F(2))
KEYS=tuple((t,b,j) for t in TS for b in (0,1) for j in (1,2))
def sign(v):return next((1 if a>0 else -1 for a in v if a),0)
def cold(n,d,e):
    if any(d) or e:return '?'
    for t in TS:
        signs=[]
        for b in (0,1):
            ns=tuple(a for (u,c,j),a in zip(KEYS,n) if u==t and b==c)
            signs.append(sign((sum(ns),)+tuple(-a for a in ns)))
        if any(signs):
            return '?' if min(signs)<0<max(signs) else '>' if max(signs)>0 else '<'
    return '='
def delta(p):
    return sum(((-1)**i*t/2 for i,t in enumerate(reversed([t for t,b in zip(TS,p) if b]))),F(0))
def toggle(p,d,e,i,b):
    p=list(p);d=list(d);p[i]^=1
    if b:e^=d[i];d[i]^=1
    return tuple(p),tuple(d),e
@C(None)
def edge(p,d,e,n):
    assert any(p)
    i0=max(i for i,b in enumerate(p) if b)
    def fails(p1,d1,e1,n1):
        if not any(p1):return cold(n1,d1,e1) in ('<','=')
        return edge(p1,d1,e1^(sum(d1)%2),tuple(-a for a in n1))
    for i in range(i0,len(TS)):
        marks=(d[i],) if p[i] else (0,1) if d[i] else ()
        for b in marks:
            p1,d1,e1=toggle(p,d,e,i,b)
            if fails(p1,d1,e1,n):return False
    for j,((t,b,k),a) in enumerate(zip(KEYS,n)):
        if a<=0 or t<TS[i0]:continue
        n1=list(n);n1[j]-=1
        p1,d1,e1=toggle(p,d,e,TS.index(t),b)
        if fails(p1,d1,e1,tuple(n1)):return False
    return True
def predict(q,p,d,e,n):
    if not any(p):return '>' if q>0 else '<' if q<0 else cold(n,d,e)
    h=delta(p)
    if q>h:return '>'
    if q< -h:return '<'
    if -h<q<h:return '?'
    if q==h:return '>' if edge(p,d,e,n) else '?'
    return '<' if edge(p,d,e^(sum(d)%2),tuple(-a for a in n)) else '?'
@C(None)
def value(p,d,e,n):
    g=total(KEYS,n)
    for t,a,b in zip(TS,p,d):
        if a:g=add(g,S(t,0,b))
        elif b:g=add(g,D(t))
    return add(g,star) if e else g
@C(None)
def game(x):
    if x[::-1]<x:return game(x[::-1])
    l=[];r=[]
    for i,a in enumerate(x):
        if a>=3:l.append(game(x[:i]+(a-3,)+x[i+1:]))
    for k in (2,3):
        for i in range(len(x)-k+1):
            m=min(x[i:i+k]);d=4-k
            if m>=d:
                v=game(x[:i]+(m-d,)*k+x[i+k:]);r.append(v)
                if k==2:l.append(v)
    return form(l,r)
if __name__=='__main__':
    count=0
    for t in TS:
        for a,b in product((0,1),repeat=2):
            assert rel(add(S(t,a,b),star),S(t,a^1,b^1))=='=';count+=1
        assert rel(mul(D(t),2),star)=='=';count+=1
        assert rel(mul(D(t),4),z)=='=';count+=1
    print('decorated identities:',count,flush=True)
    zero=(0,)*len(KEYS);count=0;stats=Counter()
    for p,d in product(product((0,1),repeat=3),repeat=2):
        for e in (0,1):
            h=delta(p);g=value(p,d,e,zero)
            for q in sorted({-h,h,F(0),-h-F(1,8),h+F(1,8),-h/2,h/2}):
                got=rel(g,num(-q));want=predict(q,p,d,e,zero)
                assert got==want,(p,d,e,q,got,want);count+=1;stats[got]+=1
    print('all torsion/switch supports:',count,dict(stats),flush=True)
    rng=random.Random(8675309);count=0;stats=Counter();coldcount=0
    for trial in range(150):
        if trial<35:p=(0,0,0)
        else:p=tuple(rng.randrange(2) for _ in TS)
        d=tuple(rng.randrange(2) for _ in TS)
        if sum(1 if a else 2*b for a,b in zip(p,d))>3:continue
        n=[0]*len(KEYS)
        for j in rng.sample(range(len(KEYS)),rng.randrange(1,3)):n[j]=rng.choice((-1,1))
        n=tuple(n);h=delta(p)
        for e in (0,1):
            g=value(p,d,e,n)
            for q in (-h,h) if h else (F(0),):
                got=rel(g,num(-q));want=predict(q,p,d,e,n)
                assert got==want,(p,d,e,n,q,got,want);count+=1;stats[got]+=1;coldcount+=not any(p)
    print('mixed boundary comparisons:',count,dict(stats),'cold:',coldcount,flush=True)
    print('edge cache:',edge.cache_info(),'nodes:',len(N),flush=True)
    count=0
    for k in range(1,13):
        m=max(4,3*k)
        A=form([num(k)],[z]);B=form([num(k)],[star])
        assert rel(game((3,m)),A)=='=';count+=1
        assert rel(game((4,m)),B)=='=';count+=1
        assert rel(add(game((3,m)),game((4,m))),add(num(k),D(F(k))))=='=';count+=1
    print('physical width-two identities:',count,flush=True)
