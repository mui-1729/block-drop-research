from functools import lru_cache as C
import sys
sys.setrecursionlimit(20000)
N=[]
@C(None)
def node(l,r):
 i=len(N);N.append((l,r));return i
def F(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=F();s=F([z],[z]);one=F([z]);minus=F([],[z]);A=F([one],[z]);B=F([one],[s]);J=F([one],[one])
@C(None)
def le(g,h):return not any(le(h,x) for x in N[g][0]) and not any(le(x,g) for x in N[h][1])
def eq(g,h):return le(g,h) and le(h,g)
def lt(g,h):return le(g,h) and not le(h,g)
@C(None)
def G(m,M):
 if m>M:return G(M,m)
 l=[];r=[]
 if m>=3:l.append(G(m-3,M))
 if M>=3:l.append(G(m,M-3))
 if m>=2:
  q=G(m-2,m-2);l.append(q);r.append(q)
 return F(l,r)
@C(None)
def add(g,h):
 if g>h:return add(h,g)
 if g==z:return h
 return F([add(v,h) for v in N[g][0]]+[add(g,v) for v in N[h][0]], [add(v,h) for v in N[g][1]]+[add(g,v) for v in N[h][1]])
@C(None)
def Q(r):return s if r==0 else F([z],[Q(r-1)])
@C(None)
def R(r,j):return z if not j else F([R(r,j-1)],[Q(r)])
@C(None)
def U(j):return s if j==0 else F([z,U(j-1)],[z])
@C(None)
def W(j):return F([Q(2)],[z]) if not j else F([z,W(j-1)],[z])
@C(None)
def Z(r,j):return F([Q(r+3)],[Q(r)]) if not j else F([Z(r,j-1)],[Q(r)])
@C(None)
def E(j):return one if not j else F([E(j-1)],[B])
@C(None)
def K(b,j):return b if not j else F([one,K(b,j-1)],[s])
def predicted(m,M):
 if m==9:return K(B if M%3!=2 else F([one,J],[s]),(M-9)//3)
 if m==10:return add(one,R(0,(M-10)//3))
 if m==11:return E((M-10)//3)
 if m in (12,13):return add(one,U((M-12)//3))
 if m==15:
  j,d=divmod(M-15,3)
  return add(one,R(0,j+2 if d==2 else j))
 if m==17:
  j,d=divmod(M-17,3)
  return add(one,W(j) if d==2 else U(j))
 if m%2==0 and m>=14:return add(one,R((m-14)//2,1+(M-m)//3))
 if m>=19:
  j,d=divmod(M-m,3);r=(m-19)//2
  return add(one,Z(r,j) if d==2 else R(r,j+1))
 raise ValueError(m)
if __name__=='__main__':
 count=0
 for m in range(9,81):
  c=0
  for M in range(m,121):
   x=G(m,M);y=predicted(m,M)
   assert eq(x,y),(m,M,le(x,y),le(y,x));c+=1
  count+=c
 print('exact all-row identities:',count,flush=True)
 count=0
 for r in range(1,41):
  assert lt(Q(r-1),Q(r+1));count+=1
  for j in range(1,11):
   assert lt(R(r,j-1),R(r,j));count+=1
   assert not le(Z(r,j-1),Z(r,j)) and not le(Z(r,j),Z(r,j-1));count+=1
   assert le(Q(r+1),R(r,j)) and le(Q(r+1),Z(r,j));count+=2
 print('tower and ladder order checks:',count,flush=True)
 print('nodes:',len(N),'comparison cache:',le.cache_info(),flush=True)
 def actual(a,b):return '=' if eq(a,b) else '<' if le(a,b) else '>' if le(b,a) else '?'
 def expect(a,b):
  r,x,j=a;t,y,k=b
  if r>t:return {'<':'>','>':'<','?':'?','=':'='}[expect(b,a)]
  if t==r:
   if x!=y:return '<' if x=='R' else '>'
   if j==k:return '='
   if x=='R':return '<' if j<k else '>'
   if abs(j-k)==1:return '?'
   return '>' if j<k else '<'
  if t==r+1:return '?'
  if t==r+2 and x=='Z' and j==0 and y=='R' and k==1:return '?'
  return '<'
 def val(a):
  r,x,j=a;return (R if x=='R' else Z)(r,j)
 keys=[(r,x,j) for r in range(12) for x in ('R','Z') for j in (range(1,9) if x=='R' else range(8))]
 count=0
 for i,a in enumerate(keys):
  for b in keys[i:]:
   assert actual(val(a),val(b))==expect(a,b),(a,b,actual(val(a),val(b)),expect(a,b));count+=1
 print('complete pair comparisons:',count,flush=True)
 print('all assertions passed; nodes:',len(N),'comparison cache:',le.cache_info(),flush=True)
