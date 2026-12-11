from functools import lru_cache
import sys
sys.setrecursionlimit(10000)
nodes=[]
@lru_cache(None)
def node(l,r):
 i=len(nodes);nodes.append((l,r));return i
def form(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
zero=form();one=form([zero]);star=form([zero],[zero]);A=form([one],[zero]);B=form([one],[star])
@lru_cache(None)
def actual(a,b):
 if a>b:return actual(b,a)
 l=[];r=[]
 if a>=3:l.append(actual(a-3,b))
 if b>=3:l.append(actual(a,b-3))
 if a>=2:
  s=actual(a-2,a-2);l.append(s);r.append(s)
 return form(l,r)
@lru_cache(None)
def le(g,h):return not any(le(h,x) for x in nodes[g][0]) and not any(le(x,g) for x in nodes[h][1])
def eq(g,h):return le(g,h) and le(h,g)
def lt(g,h):return le(g,h) and not le(h,g)
@lru_cache(None)
def integer(k):return zero if not k else form([integer(k-1)])
@lru_cache(None)
def D(j):return zero if j==0 else form([D(j-1)],[A])
@lru_cache(None)
def above_one(k):return form([one]) if not k else form([one],[above_one(k-1)])
@lru_cache(None)
def E(j):return one if j==0 else form([E(j-1)],[B])
@lru_cache(None)
def U(j):return star if j==0 else form([zero,U(j-1)],[zero])
@lru_cache(None)
def T(j):return A if j==0 else form([zero,T(j-1)],[zero])
for m in (6,7):
 for M in range(m,301):
  if m==6: g=E(M//3-2)
  else: g=U((M-7)//3) if M%3==1 else T((M-8)//3 if M%3==2 else (M-9)//3)
  assert eq(actual(m,M),g),(m,M)
print('m6=295 m7=294 positions, all match')
for j in range(1,80):assert lt(E(j-1),E(j)),j
for j in range(1,25):
 for k in range(13):assert lt(one,E(j)) and lt(E(j),above_one(k)),(j,k)
print('79 strict comparisons, 312 infinitesimal bounds')
@lru_cache(None)
def J(j):return form([one],[one]) if j==0 else form([one,J(j-1)],[one])
for M in range(8,301):assert eq(actual(8,M),J((M-8)//3)),M
print('m8=293 positions, all match')
