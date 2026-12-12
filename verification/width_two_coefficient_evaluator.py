from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache as C
@dataclass(frozen=True)
class E:
    q:F=F(0)
    p:frozenset=frozenset()
    d:frozenset=frozenset()
    e:int=0
    a:tuple=()
zero=E();star=E(e=1)
def num(x):return E(q=F(x))
def atom(kind,j,t=0,b=0,n=1):return E(a=(((kind,j,F(t),b),n),)) if n else zero
def scale(x,n):
    if n<0:return scale(neg(x),-n)
    out=zero
    while n:
        if n&1:out=plus(out,x)
        x=plus(x,x);n//=2
    return out
def plus(x,y):
    a=dict(x.a)
    for k,v in y.a:a[k]=a.get(k,0)+v
    return E(x.q+y.q,x.p^y.p,x.d^y.d,x.e^y.e^(len(x.d&y.d)%2),tuple(sorted((k,v) for k,v in a.items() if v)))
def neg(x):return E(-x.q,x.p,x.d,x.e^(len(x.d)%2),tuple((k,-v) for k,v in x.a))
def sub(x,y):return plus(x,neg(y))
def sumv(xs):
    g=zero
    for x in xs:g=plus(g,x)
    return g
def sw(t,b=0):
    t=F(t);return E(p=frozenset([t]),d=frozenset([t]) if b else frozenset())
def T(t=1):return plus(num(F(t)/2),sw(t))
def B(t=1):return plus(num(F(t)/2),sw(t,1))
def c(t,b):return plus(num(-F(t)/2),sw(t,b))
def P(j):return atom('P',j)
def pref(j):return E(a=tuple((('P',i,F(0),0),1) for i in range(1,j+1)))
def H(t,b,j):return atom('H',j,t,b) if j else zero
def shift(r):return plus(atom('P',1,n=r),star if r%2 else zero)
def Q(r):return plus(star,shift(r))
def R(r,j):return plus(pref(j),shift(r)) if j else zero
def ZZ(r,j):return plus(atom('Z',j),shift(r))
def U(j):return plus(star,pref(j))
def V(j):return atom('V',j) if j else plus(T(),star)
def width2(m,M):
    m,M=sorted((m,M))
    if m<=1:return num(M//3)
    if m==2:return U((M-2)//3)
    if m==3:return T(M//3)
    if m==4:return B(M//3)
    if m==5:return zero if M<=6 else plus(num(1),H(1,0,(M-7)//3))
    if m==6:return plus(num(1),H(1,1,M//3-2))
    if m==7:
        j,d=divmod(M-7,3)
        return U(j) if not d else plus(V(j),star)
    if m==8:return plus(num(1),U((M-8)//3))
    if m==9:
        j,d=divmod(M-9,3)
        return plus(B(),atom('F',j) if d==2 else H(1,1,j))
    if m==10:return plus(num(1),pref((M-10)//3))
    if m==11:return plus(num(1),H(1,1,(M-10)//3))
    if m in (12,13):return plus(num(1),U((M-12)//3))
    if m==15:
        j,d=divmod(M-15,3);return plus(num(1),pref(j+2 if d==2 else j))
    if m==17:
        j,d=divmod(M-17,3);return plus(num(1),plus(star,atom('Y',j)) if d==2 else U(j))
    if m%2==0:return plus(num(1),R((m-14)//2,1+(M-m)//3))
    j,d=divmod(M-m,3);r=(m-19)//2
    return plus(num(1),ZZ(r,j) if d==2 else R(r,j+1))
@C(None)
def atom_opts(k):
    kind,j,t,b=k
    if kind=='P':return zero,sub(star,pref(j-1))
    if kind=='H':return H(t,b,j-1),c(t,b)
    if kind=='Y':return (atom('Y',j-1) if j else atom('P',1,n=2)),star
    if kind=='Z':return (atom('Z',j-1) if j else atom('P',1,n=3)),star
    if kind=='V':return V(j-1),star
    if kind=='F':return (atom('F',j-1) if j else B()),c(1,1)
    raise ValueError(k)
def switches(x):
    for t in sorted(x.p|x.d):
        if t in x.p:yield t,int(t in x.d)
        elif t in x.d:yield t,0;yield t,1
def options(x,left):
    if x.e:yield sub(x,star)
    for t,b in switches(x):
        y=sub(x,sw(t,b));v=num(t/2 if left else -t/2)
        if not left and b:v=plus(v,star)
        yield plus(y,v)
    for k,n in x.a:
        sg=1 if n>0 else -1
        y=plus(x,E(a=((k,-sg),)))
        l,r=atom_opts(k)
        yield plus(y,(l if left else r) if sg>0 else neg(r if left else l))
def delta(x):return sum(((-1)**i*t/2 for i,t in enumerate(sorted(x.p,reverse=True))),F(0))
@C(None)
def weight(k):return 1+max(rank(x) for y in atom_opts(k) for x in (y,neg(y)))
def rank(x):return 4*(len(x.p)+2*len(x.d-x.p))+x.e+sum(abs(n)*weight(k) for k,n in x.a)
@C(None)
def evaluate(x):
    d=delta(x)
    if x.q>d:return True,False
    if x.q< -d:return False,True
    if d and -d<x.q<d:return False,False
    def wins(left):
        for y in options(x,left):
            assert rank(y)<rank(x),(x,y,rank(x),rank(y))
            if evaluate(y)[int(left==False)]:return False
        return True
    # left option >=0 disproves <=0; right option <=0 disproves >=0
    if d and x.q==d:return wins(False),False
    if d and x.q==-d:return False,wins(True)
    return wins(False),wins(True)
def relation(x):
    a,b=evaluate(x);return '=' if a and b else '>' if a else '<' if b else '?'
