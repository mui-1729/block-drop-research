from functools import lru_cache as C
from fractions import Fraction as Q
from collections import Counter
from itertools import product
N=[]
@C(None)
def node(l,r):
 i=len(N);N.append((l,r));return i
def form(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=form();one=form([z]);T=form([one],[z])
@C(None)
def num(x):
 x=Q(x)
 if x==0:return z
 if x.denominator==1:return form([num(x-1)]) if x>0 else form([],[num(x+1)])
 d=Q(1,x.denominator);return form([num(x-d)],[num(x+d)])
@C(None)
def le(g,h):return not any(le(h,v) for v in N[g][0]) and not any(le(v,g) for v in N[h][1])
def rel(g,h):
 a,b=le(g,h),le(h,g)
 return '=' if a and b else '<' if a else '>' if b else '?'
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
@C(None)
def switch(q):return form([num(q+1)],[num(q)])
counts=Counter();n=0;sc=0
for m in (8,9,10):
 for i in range(0,29):
  for j in range(0,35):
   for x in [(m,m+i,m+j),(m+i,m,m+j)]:
    g=game(x);p=''.join(rel(g,v) for v in (z,num(Q(1,2)),one))
    for k in (1,2,4,8,12):
     e=Q(1,2**k)
     if p[1]=='?':lo,hi=switch(-e),switch(e)
     else:
      center=int(p[1]=='>');lo,hi=num(center-e),num(center+e)
     assert rel(lo,g)=='<' and rel(g,hi)=='<',(x,p,k);n+=2
    if p[1]=='?':
     w='?' if p[0]=='>' else '<'
     if m==9 and x[1]==9:
      assert min(x[0],x[2])==11
      w='=' if max(x[0],x[2])<=13 else '>'
     assert rel(g,T)==w,(x,p,rel(g,T),w);sc+=1;counts[(m,w)]+=1
print('positions:',3*29*35*2,'enclosure:',n,'hot residual:',sc, 'counts:',dict(sorted(counts.items())),flush=True)
@C(None)
def add(g,h):
 if g>h:return add(h,g)
 if g==z:return h
 return form([add(v,h) for v in N[g][0]]+[add(g,v) for v in N[h][0]],[add(v,h) for v in N[g][1]]+[add(g,v) for v in N[h][1]])
@C(None)
def neg(g):return form([neg(x) for x in N[g][1]],[neg(x) for x in N[g][0]])
@C(None)
def Y(j):return T if j==0 else form([one,Y(j-1)],[z])
@C(None)
def L(j):return z if j==0 else form([L(j-1)],[neg(T)])
count=0
for u in range(11,111):
 j=(u-11)//3
 assert rel(game((11,9,u)),Y(j))=='=',u;count+=1
print('central-nine exact ladder equations:',count,flush=True)
for j in range(31):
 assert rel(add(Y(j),neg(T)),L(j))=='=',j
 assert rel(add(T,L(j)),Y(j))=='=',j
print('centered ladder equations: 62',flush=True)
for j in range(1,31):
 assert rel(add(game((5,7+3*j)),T),add(one,Y(j)))=='=',j
print('cross-width equalities: 30',flush=True)
print('all passed; nodes:',len(N),flush=True)
# Reinitialize the addition caches exactly as in the second locally executed section.
star=form([z],[z]);c=form([z],[num(-1)])
@C(None)
def add(g,h):
 if g>h:return add(h,g)
 if g==z:return h
 return form([add(v,h) for v in N[g][0]]+[add(g,v) for v in N[h][0]],[add(v,h) for v in N[g][1]]+[add(g,v) for v in N[h][1]])
@C(None)
def neg(g):return form([neg(x) for x in N[g][1]],[neg(x) for x in N[g][0]])
@C(None)
def L(j):return z if j==0 else form([L(j-1)],[c])
@C(None)
def mult(g,n):return z if n==0 else add(g,mult(g,n-1)) if n>0 else mult(neg(g),-n)
def vec(n):return (sum(n),)+tuple(-i for i in n)
def sign(n):return next((1 if v>0 else -1 for v in vec(n) if v),0)
def edge(n,e):
 if e:return True
 if sign(n)<=0:return False
 for j in range(len(n)-1,-1,-1):
  if n[j]>0:
   u=list(n);u[j]-=1
   return sign(u)>0
 return False
def expected(q,p,e,n):
 if not p:return '>' if q>0 else '<' if q<0 else '?' if e else {1:'>',0:'=',-1:'<'}[sign(n)]
 if q>0:return '>'
 if q<-1:return '<'
 if -1<q<0:return '?'
 if q==0:return '>' if edge(n,e) else '?'
 return '<' if edge(tuple(-a for a in n),e) else '?'
count=0
for n in product(range(-2,3),repeat=3):
 if sum(map(abs,n))>4:continue
 X=z
 for j,a in enumerate(n,1):X=add(X,mult(L(j),a))
 for p,e in product((0,1),repeat=2):
  g=add(add(X,T if p else z),star if e else z)
  for q in (Q(-2),Q(-1),Q(-1,2),Q(0),Q(1,2)):
   got=rel(g,num(-q));want=expected(q,p,e,n)
   assert got==want,(n,p,e,q,got,want);count+=1
print('exact switch-ladder algebra comparisons:',count,flush=True)
print('all passed; nodes:',len(N),flush=True)
