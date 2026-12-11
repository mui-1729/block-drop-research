from functools import lru_cache
import sys
sys.setrecursionlimit(20000)
nodes=[]
@lru_cache(None)
def node(l,r):
    i=len(nodes);nodes.append((l,r));return i
def form(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
zero=form();one=form([zero]);star=form([zero],[zero]);A=form([one],[zero]);B=form([one],[star])
@lru_cache(None)
def G(a,b):
    if a>b:return G(b,a)
    l=[];r=[]
    if a>=3:l.append(G(a-3,b))
    if b>=3:l.append(G(a,b-3))
    if a>=2:
        q=G(a-2,a-2);l.append(q);r.append(q)
    return form(l,r)
@lru_cache(None)
def le(g,h):return not any(le(h,x) for x in nodes[g][0]) and not any(le(x,g) for x in nodes[h][1])
def eq(g,h):return le(g,h) and le(h,g)
def lt(g,h):return le(g,h) and not le(h,g)
def rel(g,h):return '=' if eq(g,h) else '<' if lt(g,h) else '>' if lt(h,g) else '?'
@lru_cache(None)
def upper(k):return form([one]) if k==0 else form([one],[upper(k-1)])
@lru_cache(None)
def lower(k):return zero if k==0 else form([lower(k-1)],[one])
@lru_cache(None)
def D(j):return zero if j==0 else form([D(j-1)],[A])
@lru_cache(None)
def E(j):return one if j==0 else form([E(j-1)],[B])
@lru_cache(None)
def U(j):return star if j==0 else form([zero,U(j-1)],[zero])
@lru_cache(None)
def T(j):return A if j==0 else form([zero,T(j-1)],[zero])
@lru_cache(None)
def J(j):return form([one],[one]) if j==0 else form([one,J(j-1)],[one])
for m in (5,6,7,8):
    for M in range(m,301):
        expected={5:lambda:D((M-4)//3),6:lambda:E(M//3-2),7:lambda:U((M-7)//3) if M%3==1 else T((M-8)//3),8:lambda:J((M-8)//3)}[m]()
        assert eq(G(m,M),expected),(m,M)
print('previous exact formulas: 1178 equalities')
for j in range(1,99):assert lt(D(j),D(j+1))
for j in range(2,30):
    for k in range(13):assert lt(one,D(j)) and lt(D(j),upper(k))
for j in range(1,80):assert lt(E(j-1),E(j))
for j in range(1,25):
    for k in range(13):assert lt(one,E(j)) and lt(E(j),upper(k))
print('previous strict and infinitesimal checks: 853')
count=0
for m in range(8,81):
    for M in range(m,121):
        expected='?' if m in (8,9,12,13,17) else '=' if (m in (10,11) and M<=12) or (m==15 and M<=16) else '>'
        assert rel(G(m,M),one)==expected,(m,M,rel(G(m,M),one),expected)
        count+=1
print('comparison with 1:',count)
hi=lo=0
for m in range(5,41):
    for M in range(m,81):
        g=G(m,M)
        for k in range(9):
            assert lt(g,upper(k)),(m,M,k,'upper')
            hi+=1
            if m>=10:
                assert lt(lower(k),g),(m,M,k,'lower')
                lo+=1
print('dyadic upper bounds:',hi,'lower bounds:',lo)
assert rel(G(17,17),one)=='?'
print('threshold 18 sharp; mismatches=0')
