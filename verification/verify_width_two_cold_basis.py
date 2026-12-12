from verify_width_two_all_exact import C,F,z,s,N,Q,R,Z,U,add,eq,lt,le
from itertools import product
import random
@C(None)
def neg(g):return F([neg(x) for x in N[g][1]],[neg(x) for x in N[g][0]])
@C(None)
def mul(g,n):return z if not n else add(g,mul(g,n-1)) if n>0 else mul(neg(g),-n)
@C(None)
def P(j):return F([z],[add(s,neg(R(0,j-1)))])
def rel(g,h):return '=' if eq(g,h) else '<' if le(g,h) else '>' if le(h,g) else '?'
def sign(n):return next((1 if a>0 else -1 for a in n if a),0)
def pred(n,e):
 k=sign(n)
 if not e:return {0:'=',1:'>',-1:'<'}[k]
 if not k:return '?'
 a=tuple(k*i for i in n)
 J=max(j for j,v in enumerate(a) if v>0)
 d=tuple(v-(j<=J) for j,v in enumerate(a))
 return ('>' if k==1 else '<') if sign(d)>0 else '?'
if __name__=='__main__':
 count=0;u=Q(1);w=add(u,s)
 for r in range(41):
  assert eq(Q(r),add(mul(u,r),s if r%2==0 else z)),r;count+=1
  for j in range(1,21):
   assert eq(R(r,j),add(R(0,j),mul(w,r))),(r,j);count+=1
  for j in range(21):
   assert eq(Z(r,j),add(Z(0,j),mul(w,r))),(r,j);count+=1
 print('tower and shift equations:',count,flush=True)
 count=0
 for j in range(1,41):
  assert eq(P(j),add(R(0,j),neg(R(0,j-1)))),j;count+=1
  assert eq(U(j),add(s,R(0,j))),j;count+=1
 print('increment and U equations:',count,flush=True)
 rng=random.Random(1729);count=0
 for j in range(1,9):
  for i in range(j+1,11):
   for n in range(1,5):
    assert lt(mul(P(i),n),P(j)),(j,i,n);count+=1
  for _ in range(12):
   lower=z
   for i in rng.sample(range(j+1,13),3):lower=add(lower,P(i))
   assert lt(lower,P(j)),j;count+=1
 print('hierarchy checks:',count,flush=True)
 count=0
 for n in product(range(-2,3),repeat=4):
  if sum(map(abs,n))>5:continue
  g=z
  for j,k in enumerate(n,1):g=add(g,mul(P(j),k))
  for e in (0,1):
   got=rel(add(g,s if e else z),z);want=pred(n,e)
   assert got==want,(n,e,got,want);count+=1
 print('signed coefficient/star outcome checks:',count,flush=True)
 print('all passed; nodes:',len(N),'order cache:',le.cache_info(),flush=True)
