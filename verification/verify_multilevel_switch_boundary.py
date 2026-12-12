from functools import lru_cache as C
from itertools import combinations, product
from fractions import Fraction as F
from collections import Counter
import random
N=[]
@C(None)
def node(l,r):
 i=len(N);N.append((l,r));return i
def form(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=form();star=form([z],[z])
@C(None)
def num(x):
 x=F(x)
 if x==0:return z
 if x.denominator==1:return form([num(x-1)]) if x>0 else form([],[num(x+1)])
 d=F(1,x.denominator);return form([num(x-d)],[num(x+d)])
@C(None)
def le(g,h):return not any(le(h,v) for v in N[g][0]) and not any(le(v,g) for v in N[h][1])
def rel(g,h):
 a,b=le(g,h),le(h,g)
 return '=' if a and b else '<' if a else '>' if b else '?'
@C(None)
def add(g,h):
 if g>h:return add(h,g)
 if g==z:return h
 return form([add(v,h) for v in N[g][0]]+[add(g,v) for v in N[h][0]], [add(v,h) for v in N[g][1]]+[add(g,v) for v in N[h][1]])
@C(None)
def neg(g):return form([neg(x) for x in N[g][1]],[neg(x) for x in N[g][0]])
@C(None)
def c(t,b):return form([z],[add(num(-t),star) if b else num(-t)])
@C(None)
def L(t,b,j):return z if not j else form([L(t,b,j-1)],[c(t,b)])
@C(None)
def mul(g,n):return z if n==0 else add(g,mul(g,n-1)) if n>0 else mul(neg(g),-n)
@C(None)
def total(keys,ns):return z if not keys else add(mul(L(*keys[0]),ns[0]),total(keys[1:],ns[1:]))
def vec(keys,ns,t,b):
 a={j:n for (u,d,j),n in zip(keys,ns) if u==t and d==b and n}
 return (sum(a.values()),)+tuple(-a.get(j,0) for j in range(1,max((k[2] for k in keys),default=0)+1))
def sg(v):return next((1 if a>0 else -1 for a in v if a),0)
def edge(keys,ns,s,e):
 if e:return True
 for t in sorted({k[0] for k,n in zip(keys,ns) if n and k[0]<s}):
  signs=[sg(vec(keys,ns,t,b)) for b in (0,1)]
  if any(signs):return max(signs)>0
 if sg(vec(keys,ns,s,1))>0:return True
 js=[j for (t,b,j),n in zip(keys,ns) if t==s and b==0 and n>0]
 if not js:return False
 J=max(js);u=list(ns);u[keys.index((s,0,J))]-=1
 return sg(vec(keys,u,s,0))>0
def run(s,keys,vectors):
 switch=form([num(s)],[z]);count=0;stats=Counter()
 for n in vectors:
  x=total(keys,n)
  for e in (0,1):
   g=add(add(switch,x),star if e else z)
   want='>' if edge(keys,n,s,e) else '?'
   got=rel(g,z)
   assert got==want,(s,n,e,got,want)
   got2=rel(g,num(s));want2='<' if edge(keys,tuple(-a for a in n),s,e) else '?'
   assert got2==want2,(s,n,e,got2,want2)
   stats[got]+=1;count+=2
 print('s=',s,'vectors=',len(vectors),'comparisons=',count,'lower outcomes=',dict(stats),flush=True)
 return count
if __name__=='__main__':
 count=0
 for s in (F(1,2),F(1),F(2)):
  keys=tuple((t,b,j) for t in (s/2,s,s*2) for b in (0,1) for j in (1,2))
  vectors=[(0,)*len(keys)]
  for k in (1,2):
   for ix in combinations(range(len(keys)),k):
    for coeff in product((-2,-1,1,2),repeat=k):
     if sum(map(abs,coeff))>3:continue
     n=[0]*len(keys)
     for i,a in zip(ix,coeff):n[i]=a
     vectors.append(tuple(n))
  rng=random.Random(1729)
  for _ in range(120):
   ix=rng.sample(range(len(keys)),3);n=[0]*len(keys)
   for i in ix:n[i]=rng.choice((-1,1))
   vectors.append(tuple(n))
  count+=run(s,keys,vectors)
  print('nodes=',len(N),'cache=',le.cache_info(),flush=True)
 print('total comparisons:',count,flush=True)
