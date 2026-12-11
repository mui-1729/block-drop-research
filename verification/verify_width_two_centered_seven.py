from functools import lru_cache as C
from itertools import combinations_with_replacement
import sys
sys.setrecursionlimit(20000)
nodes=[]
@C(None)
def node(l,r):
    i=len(nodes);nodes.append((l,r));return i
def form(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=form();o=form([z]);s=form([z],[z]);neg=form([],[z]);up=form([z],[s])
@C(None)
def le(g,h):return not any(le(h,x) for x in nodes[g][0]) and not any(le(x,g) for x in nodes[h][1])
def eq(g,h):return le(g,h) and le(h,g)
def lt(g,h):return le(g,h) and not le(h,g)
@C(None)
def add(g,h):
    if g>h:return add(h,g)
    if g==z:return h
    return form([add(x,h) for x in nodes[g][0]]+[add(g,x) for x in nodes[h][0]], [add(x,h) for x in nodes[g][1]]+[add(g,x) for x in nodes[h][1]])
@C(None)
def G(a,b):
    if a>b:return G(b,a)
    l=[];r=[]
    if a>=3:l.append(G(a-3,b))
    if b>=3:l.append(G(a,b-3))
    if a>=2:
        q=G(a-2,a-2);l.append(q);r.append(q)
    return form(l,r)
H=lambda m,M:add(G(m,M),neg)
A0=form([o],[z]);B0=form([o],[s]);E1=form([o],[B0]);Q=G(9,9)
c=form([z],[neg]);b=form([z],[add(s,neg)]);d=form([z],[b]);a=form([d,add(s,neg)],[add(s,neg)])
assert eq(c,add(A0,neg)) and eq(b,add(B0,neg)) and eq(d,add(E1,neg)) and eq(a,add(Q,neg))
@C(None)
def ladder(j,r):return z if j==0 else form([ladder(j-1,r)],[r])
count=0
for m in (5,6,11):
    for M in range(m,151):
        if m==5 and M<=6:continue
        j=(M-7)//3 if m==5 else M//3-2 if m==6 else max(0,(M-10)//3)
        assert eq(H(m,M),ladder(j,{5:c,6:b,11:a}[m])),(m,M,j)
        count+=1
print('exceptional ladder equalities:',count,flush=True)
def label(m,M):
    if m==8:return 's' if M<=10 else 'F'
    if m==10:return '0' if M<=12 else 'B'
    if m==11 and M<=12:return '0'
    if m==12:return 's' if M<=14 else 'F'
    if m==13:return 's' if M<=14 else 'F'
    if m==14:return 'B'
    if m==15:return '0' if M<=16 else 'B'
    if m==17:return 's' if M<=18 else 'F'
    if m==19:return 'B'
    if m==16 or m==18 or m>=20:return 'A'
    raise ValueError((m,M))
def actual_label(h):
    if eq(h,z):return '0'
    if eq(h,s):return 's'
    if lt(z,h):return 'A' if le(s,h) else 'B'
    if lt(s,h):return 'F'
    return '?'
count=0
for m in range(8,61):
    for M in range(m,101):
        if m==9 or (m==11 and M>=13):continue
        assert actual_label(H(m,M))==label(m,M),(m,M)
        count+=1
print('local equalities/order classifications:',count,flush=True)
labels='0sBFA';table=['0sBFA','s0FBA','BFAAA','FBAAA','AAAAA']
samples=[(8,8),(8,11),(10,10),(10,13),(11,12),(12,12),(12,15),(13,15),(14,14),(15,16),(15,17),(16,16),(17,17),(17,19),(18,18),(19,19),(20,20),(21,21)]
count=0
for group in combinations_with_replacement(samples,2):
    h=z;l='0'
    for m,M in group:
        h=add(h,H(m,M));l=table[labels.index(l)][labels.index(label(m,M))]
    assert actual_label(h)==l,(group,l);count+=1
print('ordinary sum checks:',count,flush=True)
x=H(11,13);y=add(x,x);assert lt(z,x) and not le(s,y) and not le(y,s)
print('exception (11,13): positive, twice fuzzy with star',flush=True)
Z=(0,0,0); S=(0,0,1); E=(0,1,0); ES=(0,1,1); R=(1,0,0); RS=(1,0,1); STR=(2,0,0)
vals=[Z,S,E,ES,R,RS,STR]
def combine(x,y):
    t=min(2,x[0]+y[0]); e=x[1] or y[1]; p=x[2]^y[2]
    return STR if t==2 else (1,0,p) if t==1 else (0,e,p)
def sign(x):return ('L' if x[2]==0 or x[0]==2 else 'N') if x[0] or x[1] else ('N' if x[2] else 'P')
def outcome(g):return 'P' if eq(g,z) else 'L' if lt(z,g) else 'R' if lt(g,z) else 'N'
@C(None)
def U(j):return s if j==0 else form([z,U(j-1)],[z])
samples=[(z,Z),(s,S),(ladder(1,c),E),(ladder(1,b),E),(ladder(1,a),E),(ladder(2,a),E),(add(ladder(1,a),s),ES),(up,R),(U(1),RS),(H(15,17),R),(H(16,16),STR)]
for k in (1,2,3):
    count=0
    for group in combinations_with_replacement(range(len(samples)),k):
        g=z;l=Z
        for i in group:g=add(g,samples[i][0]);l=combine(l,samples[i][1])
        assert outcome(g)==sign(l),(group,l,outcome(g));count+=1
    print('sum size',k,':',count,flush=True)
for x in vals:
    for y in vals:
        for w in vals:assert combine(combine(x,y),w)==combine(x,combine(y,w))
for i,x in enumerate(vals):
    for y in vals[i+1:]:assert any(sign(combine(x,c))!=sign(combine(y,c)) for c in vals)
print('associativity 343, separation 21; mismatches=0',flush=True)
