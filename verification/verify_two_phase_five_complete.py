"""Independent oracle check for the structural r=0 evaluator on 4x4/5x5."""
from functools import lru_cache
from itertools import product, groupby

def moves(x,p):
    for k in ((1,2) if p==0 else (2,3)):
        for i in range(len(x)-k+1):
            m=min(x[i:i+k])-(4-k)
            if m>=0: yield x[:i]+(m,)*k+x[i+k:]

@lru_cache(None)
def oracle(x,p):
    return (any if p==0 else all)(oracle(y,1-p) for y in moves(x,p))

def P(a,b):
    return (max(a,b)>=3 or min(a,b)>=2) and (a,b)!=(5,5)

def A(k,d,e):
    if k==0: return d==3 or e==3 or min(d,e)==2
    if k==1: return d==3 and e>=3
    if k==2: return e>=3 and (d in (3,5) or (d==4 and e==3))
    return min(d,e)!=3

def central(x):
    a,b,_,d,e=x
    return (P(a,b) and P(d,e) and max(a,e)>=3
            and (min(a,b)<2 or A(min(a,b)-2,d,e))
            and (min(d,e)<2 or A(min(d,e)-2,b,a)))

def inner(x):
    a,_,c,d,e=x
    if d==1: return a>=3 and e>=3
    if e==1: return a>=3 and d>=3 and min(c,d)!=3
    return min(c,d,e)>=4 and (d,e)!=(5,5)

def edge(x):
    _,b,c,d,e=x
    if e==1: return min(b,c,d)>=4 and (b,c,d)!=(5,5,5)
    return min(b,c,d,e)>=4 and (d,e)!=(5,5)

def q1(x):
    if x[2]==1: return central(x)
    if x[1]==1: return inner(x)
    if x[3]==1: return inner(x[::-1])
    return edge(x if x[0]==1 else x[::-1])

def H(k,a,b,center=False):
    return k!=4 or ((a,b)!=(3,3) if center else (a,b)!=(5,5))

def S(k,a,b,c,inner=False):
    if k==3: return True
    if inner: return k==2 or not(a>=4 and b==c==5)
    if k==1: return b==3 or (a==3 and min(b,c)>=4)
    return a==3 or b==c==3 or min(b,c)>=4

def qhigh(x):
    a,b,c,d,e=x
    return all((H(min(a,b,c)-1,d,e),H(min(b,c,d)-1,a,e,True),
        H(min(c,d,e)-1,b,a),S(min(a,b)-2,c,d,e),
        S(min(b,c)-2,a,d,e,True),S(min(c,d)-2,e,b,a,True),
        S(min(d,e)-2,c,b,a)))

def label(a,b):
    m,M=sorted((a,b))
    if m<=1: return '0' if M<=2 else 'A'
    if m==2: return 's' if M<=4 else 'F'
    if m==3: return 'F'
    if m==4: return 'B'
    return '0'

def add(a,b):
    if a=='0': return b
    if b=='0': return a
    if 'A' in (a,b): return 'A'
    if a==b=='s': return '0'
    if a=='s' or b=='s': return 'F' if 'B' in (a,b) else 'B'
    return 'A'

def qsplit(x):
    parts=[tuple(g) for v,g in groupby(x,key=bool) if v]
    if max(map(len,parts),default=0)<=2:
        v='0'
        for z in parts: v=add(v,label(*(z if len(z)==2 else (0,z[0]))))
        return v in ('0','A','B')
    z=next(z for z in parts if len(z)>=3)
    m=min(z)
    if len(z)==3:
        a,b,c=z
        reserve=any(len(t)==1 and t[0]>=3 for t in parts)
        if reserve:
            return m>=3 or (m==1 and not ((a==1 and min(b,c)==3)
                                       or (c==1 and min(a,b)==3)))
        return (a==c==3 and b>=3) or m==4
    a,b,c,d=z
    if m>=4: return True
    if m>=2: return False
    if a==1: return min(b,c,d)==4
    if d==1: return min(a,b,c)==4
    if b==1: return a>=3 and d>=3 and min(c,d)!=3
    return a>=3 and d>=3 and min(a,b)!=3

def q(x):
    if 0 in x or len(x)<5: return qsplit(x)
    if min(x)==1: return q1(x)
    if min(x)==2: return False
    return qhigh(x)

def left(x):
    return any(q(y) for y in moves(x,0))

if __name__=='__main__':
    for n in (4,5):
        count=0
        for x in product(range(n+1),repeat=n):
            assert (q(x),left(x))==(oracle(x,1),oracle(x,0)),x
            count+=2
        print(n,'both-turn comparisons',count,'mismatches 0')
    count=0
    for k in (2,3,4):
        for a,b in product(range(3,6),repeat=2):
            assert H(k,a,b)==oracle((k,k,k,a,b),0)
            assert H(k,a,b,True)==oracle((a,k,k,k,b),0)
            count+=2
    for k in (1,2,3):
        for a,b,c in product(range(3,6),repeat=3):
            assert S(k,a,b,c)==oracle((k,k,a,b,c),0)
            assert S(k,a,b,c,True)==oracle((a,k,k,b,c),0)
            count+=2
    print('local H/S comparisons',count,'mismatches 0')
