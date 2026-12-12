from functools import lru_cache as C
from fractions import Fraction as Q
from collections import Counter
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
# base comparisons needed by the proof, with explicit finite base witness
for x,w in [((2,2,2),'<'),((5,5,5),'<'),((6,6,6),'<'),((5,6,6),'<'),((9,9,9),'<'),((10,10,10),'<'),((13,13,13),'<'),((14,14,14),'<')]:
 assert rel(game(x),T)==w,(x,rel(game(x),T))
print('base strict comparisons: 8',flush=True)
count=0
for m in range(6,33):
 if m==9:continue
 for i in range(0,13):
  for j in range(0,17):
   for x in [(m,m+i,m+j),(m+i,m,m+j)]:
    assert not le(T,game(x)),x;count+=1
print('no game >= switch, minimum 6..32 except 9:',count,flush=True)
counts=Counter();center_checks=0;sign_checks=0
for m in range(11,29):
 for i in range(0,13):
  for j in range(0,17):
   for x in [(m,m+i,m+j),(m+i,m,m+j)]:
    g=game(x);p=''.join(rel(g,n) for n in (z,num(Q(1,2)),one)); counts[p]+=1
    for k in (1,2,4,8):
     e=Q(1,2**k)
     if p[1]=='?':lo,hi=switch(-e),switch(e)
     else:
      center=int(p[1]=='>');lo,hi=num(center-e),num(center+e)
     assert rel(lo,g)=='<' and rel(g,hi)=='<',(x,p,k,rel(lo,g),rel(g,hi));center_checks+=2
    if p[1]=='?':
     assert rel(g,T)==('?' if p[0]=='>' else '<'),(x,p,rel(g,T));sign_checks+=1
print('profiles:',dict(sorted(counts.items())),flush=True)
print('center enclosure comparisons:',center_checks,flush=True)
print('hot residual sign checks:',sign_checks,flush=True)
print('all passed; nodes:',len(N),'comparison cache:',le.cache_info(),flush=True)
