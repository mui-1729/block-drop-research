from verify_cold_critical_and_square_free import *
@C(None)
def Cj(k,l,b,j):
 r=add(num(l),star if b else z)
 return form([num(k)] if not j else [num(k),Cj(k,l,b,j-1)],[r])
if __name__=='__main__':
 n=0
 for t in (Fq(1,2),Fq(1),Fq(2),Fq(3)):
  for l in (-2,Fq(-1,2),0,2):
   for b in (0,1):
    for j in range(8):
     assert eq(Cj(l+t,l,b,j),add(Cj(l+t,l,b,0),H(t,b,j))),(t,l,b,j);n+=1
 print('general switch-ladder translation identities:',n,flush=True)
 n=0
 for a in range(2,25):
  for c in range(a,31):
   k=max(a//3,c//3)
   j=max((v-2)//3 for u,v in ((a,c),(c,a)) if u//3==k)
   g=add(form([num(k)],[num(-1)]),H(k+1,0,j))
   assert eq(game((a,2,c)),g),(a,c);n+=1
 print('physical central-two conversion identities:',n,flush=True)
 rng=Random(219);n=0
 for w in range(3,15):
  d,r=divmod(w,3)
  for _ in range(10):
   i=rng.randrange(r+1)+3*rng.randrange(d)
   a=[0]*w
   for j in range(i,i+3):a[j]=0 if j and a[j-1] else rng.randrange(5)
   h=tuple(3*v+1 for v in a);q=1-d-Fq(1,2**sum(a))
   assert numerical(tuple(a))==q and eq(game(h),num(q)),(h,q);n+=1
 print('single maximum-packing triple identities:',n,flush=True)
 for k in (3,4,5):
  a=(0,1,0,1,0,0,0,k,0,k,0,0);h=tuple(3*v+1 for v in a)
  v=numerical(a);p=-sum(Fq(1,2**sum(a[i:i+3])) for i in range(0,12,3))
  assert v<p and eq(game(h),num(v));print('partition counterexample:',k,v,p,flush=True)
 print('all passed',flush=True)
