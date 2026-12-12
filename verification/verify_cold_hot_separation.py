from verify_width_two_cold_basis import C,F,N,z,s,add,neg,mul,rel,lt,P,sign
from itertools import product
import random
@C(None)
def I(n):return z if n==0 else F([],[I(n+1)]) if n<0 else F([I(n-1)])
@C(None)
def H(t,b,j):return z if not j else F([H(t,b,j-1)],[F([z],[add(I(-t),s if b else z)])])
keys=[(t,b,j) for t in (1,2) for b in (0,1) for j in (1,2)]
def cold(n):
 g=z
 for j,k in enumerate(n,1):g=add(g,mul(P(j),k))
 return g
def hot(n):
 g=z
 for k,a in zip(keys,n):g=add(g,mul(H(*k),a))
 return g
def hot_sign(n):
 for t in (1,2):
  signs=[]
  for b in (0,1):
   a=[n[i] for i,k in enumerate(keys) if k[:2]==(t,b)]
   signs.append(sign((sum(a),)+tuple(-x for x in a)))
  if any(signs):return '?' if min(signs)<0<max(signs) else '>' if max(signs)>0 else '<'
 return '='
def predict(n,h,e):
 k=sign(n)
 if not e:return '>' if k>0 else '<' if k<0 else hot_sign(h)
 if not k:return '?'
 a=tuple(k*v for v in n);J=max(i for i,v in enumerate(a) if v>0)
 d=tuple(v-(i<=J) for i,v in enumerate(a));g=sign(d)
 if not g:return None
 return ('>' if k>0 else '<') if g>0 else '?'
if __name__=='__main__':
 count=0;rng=random.Random(619)
 for j in range(1,7):
  for _ in range(50):
   g=z
   for _ in range(rng.randrange(1,4)):
    if rng.randrange(2):g=add(g,P(rng.randrange(j+1,j+5)))
    else:g=add(g,H(*rng.choice(keys)))
   assert lt(g,P(j)),j;count+=1
 print('mixed lower-tier sum checks:',count,flush=True)
 count=0;edge=0
 for _ in range(450):
  n=tuple(rng.randrange(-1,2) for _ in range(3));h=[0]*len(keys)
  for i in rng.sample(range(len(keys)),rng.randrange(0,3)):h[i]=rng.choice((-1,1))
  h=tuple(h);g=add(cold(n),hot(h))
  for e in (0,1):
   want=predict(n,h,e)
   if want is None:edge+=1;continue
   got=rel(add(g,s if e else z),z);assert got==want,(n,h,e,got,want);count+=1
 print('mixed signed and noncritical star comparisons:',count,'excluded exact cold-prefix boundary:',edge,flush=True)
 print('all passed; nodes:',len(N),'order cache:',__import__('verify_width_two_all_exact').le.cache_info(),flush=True)
