from functools import lru_cache as C
from fractions import Fraction as Fq
from itertools import product
from random import Random
from collections import Counter
import sys
sys.setrecursionlimit(10000)
N=[]
@C(None)
def node(l,r):
 i=len(N);N.append((l,r));return i
def form(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=form();star=form([z],[z])
@C(None)
def num(x):
 x=Fq(x)
 if not x:return z
 if x.denominator==1:return form([num(x-1)]) if x>0 else form([],[num(x+1)])
 d=Fq(1,x.denominator);return form([num(x-d)],[num(x+d)])
@C(None)
def le(g,h):return not any(le(h,v) for v in N[g][0]) and not any(le(v,g) for v in N[h][1])
def eq(g,h):return le(g,h) and le(h,g)
def rel(g,h=z):
 a,b=le(g,h),le(h,g);return '=' if a and b else '<' if a else '>' if b else '?'
@C(None)
def add(g,h):
 if g>h:return add(h,g)
 if g==z:return h
 return form([add(v,h) for v in N[g][0]]+[add(g,v) for v in N[h][0]], [add(v,h) for v in N[g][1]]+[add(g,v) for v in N[h][1]])
@C(None)
def neg(g):return form([neg(v) for v in N[g][1]],[neg(v) for v in N[g][0]])
@C(None)
def mul(g,n):return z if not n else add(g,mul(g,n-1)) if n>0 else mul(neg(g),-n)
@C(None)
def R(j):return z if not j else form([R(j-1)],[star])
@C(None)
def H(t,b,j):return z if not j else form([H(t,b,j-1)],[form([z],[add(num(-t),star if b else z)])])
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
# Numeric short games: simplest dyadic in open interval, None is unbounded.
def simplest(l,r):
 if l is not None and r is not None:assert l<r,(l,r)
 if (l is None or l<0) and (r is None or 0<r):return Fq(0)
 if l is not None and l>=0:
  k=l.numerator//l.denominator+1
  if r is None or k<r:return Fq(k)
  d=2
  while True:
   k=(l*d).numerator//(l*d).denominator+1
   if Fq(k,d)<r:return Fq(k,d)
   d*=2
 assert r is not None and r<=0
 return -simplest(-r,-l if l is not None else None)
@C(None)
def numerical(x):
 # -1 denotes a deleted column; nonnegative entries are available vertical counts.
 l=[];r=[]
 for i,a in enumerate(x):
  if a>0:l.append(numerical(x[:i]+(a-1,)+x[i+1:]))
 for i in range(len(x)-2):
  if min(x[i:i+3])>=0:r.append(numerical(x[:i]+(-1,)*3+x[i+3:]))
 return simplest(max(l,default=None),min(r,default=None))
def short_formula(x):
 a=[v//3 for v in x];n=len(a);t=sum(a)
 k=min(t-sum(a[i:i+3]) for i in range(n-2))
 j=t-2*k
 return Fq(k)-Fq(1,2**j)
if __name__=='__main__':
 rng=Random(1729);count=0
 keys=[(t,b,j) for t in (Fq(1,2),Fq(1),Fq(2)) for b in (0,1) for j in (1,2)]
 for J in range(1,7):
  U=add(R(J),star)
  for _ in range(100):
   B=z
   for _ in range(rng.randrange(0,4)):
    B=add(B,mul(H(*rng.choice(keys)),rng.choice((-1,1))))
   assert rel(add(U,B))=='?',(J,B);count+=1
 print('critical signed H comparisons:',count,flush=True)
 for n in (3,4,5):
  count=0
  for x in product((1,2,4,5,7,8,10,11),repeat=n):
   if x>x[::-1] or any(min(a,b)>1 for a,b in zip(x,x[1:])):continue
   expected=short_formula(x)
   assert eq(game(x),num(expected)),(x,expected,rel(game(x),num(expected)))
   assert numerical(tuple(v//3 for v in x))==expected,x
   count+=1
  print('width',n,'closed-form identities:',count,flush=True)
 count=0;stats=Counter()
 for n in range(6,10):
  for _ in range(60):
   x=[]
   for i in range(n):x.append(1 if x and x[-1]>1 else rng.choice((1,2,4,5,7)))
   expected=numerical(tuple(v//3 for v in x))
   assert eq(game(tuple(x)),num(expected)),(x,expected)
   count+=1;stats[n]+=1
 print('wider exact numeric identities:',count,dict(stats),flush=True)
 print('all assertions passed; nodes:',len(N),'cache:',le.cache_info(),flush=True)
