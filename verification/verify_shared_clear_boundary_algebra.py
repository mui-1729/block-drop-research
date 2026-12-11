from random import Random

def clear_ref(b,h):
 w=len(b); c=[[bool(v&(1<<y)) for y in range(h)] for v in b];d=[[False]*h for _ in b]
 for i in range(w):
  for y in range(h-3):
   if all(c[i][y:y+4]):
    for z in range(y,y+4):d[i][z]=True
 for y in range(h):
  for i in range(w-3):
   if all(c[j][y] for j in range(i,i+4)):
    for j in range(i,i+4):d[j][y]=True
 e=any(any(a) for a in d);u=tuple(sum(1<<y for y in range(h) if c[i][y] and not d[i][y]) for i in range(w))
 return e,u

def summary(b,h):
 e,u=clear_ref(b,h);w=len(b);p=set(range(min(w,3)))|set(range(max(0,w-3),w));return w,tuple((i,b[i],u[i]) for i in sorted(p)),tuple(v.bit_count() for v in u),e

def merge(A,B):
 a,ae,ac,af=A;b,be,bc,bf=B;w=a+b
 edge={i:(x,y) for i,x,y in ae};edge.update({a+i:(x,y) for i,x,y in be});marks={i:0 for i in edge}
 for j in range(max(0,a-3),min(a-1,w-4)+1):
  v=edge[j][0]&edge[j+1][0]&edge[j+2][0]&edge[j+3][0]
  for i in range(j,j+4):marks[i]|=v
 c=list(ac+bc)
 for i,(x,y) in edge.items():
  c[i]-=(y&marks[i]).bit_count();edge[i]=(x,y&~marks[i])
 p=set(range(min(w,3)))|set(range(max(0,w-3),w));return w,tuple((i,*edge[i]) for i in sorted(p)),tuple(c),af or bf or any(marks.values())

def packed(c):return tuple((1<<v)-1 for v in c)
def stable(b,h):return not clear_ref(b,h)[0]
def apply(b,m,h,r):
 i=int(m[1:])-1;k,d={'V':(1,3),'S':(2,2),'H':(3,1)}[m[0]];y=max(x.bit_length() for x in b[i:i+k]);assert i>=0 and i+k<=len(b) and y+d<=h
 a=list(b)
 for j in range(i,i+k):a[j]|=((1<<d)-1)<<y
 a=tuple(a)
 while r:
  e,u=clear_ref(a,h)
  if not e:break
  a=packed(v.bit_count() for v in u);r-=1
 return a,r

def legal(b,h,t):
 return {f'{k}{i+1}' for k,w,d in ([('V',1,3),('S',2,2)] if t=='L' else [('H',3,1),('S',2,2)]) for i in range(len(b)-w+1) if max(x.bit_length() for x in b[i:i+w])+d<=h}

def replay(ms):
 b=(0,)*5;r=3
 for i,m in enumerate(ms):
  assert m in legal(b,5,'R' if i%2==0 else 'L');b,r=apply(b,m,5,r)
 return b,r
A=(25,29,4,7,0);B=(24,29,4,7,0)
assert replay('H1 V3 H1 V4 H2 S1'.split())==(A,1)
assert replay('H2 V2 H2 V3 H2 S1'.split())==(B,1)
# Verify explicit strategies, no minimax.
a,r=apply(A,'S4',5,1);assert r==0
assert legal(a,5,'L')=={'V3','V4','V5','S3','S4'}
for lm,rm in [('V3','H3'),('V4','H3'),('V5','H2'),('S3','H3'),('S4','H1')]:
 u,_=apply(a,lm,5,0);u,_=apply(u,rm,5,0);assert not legal(u,5,'L')
assert legal(B,5,'R')=={'H3','S3','S4'}
branches={'H3':('S2',{'S4':'V4'}),'S3':('V2',{'H3':'V4','S3':'S3','S4':'V4'}),'S4':('V5',{'H1':'V4','H2':'V1','S3':'S3'})}
for rm,(lm,tail) in branches.items():
 u,r=apply(B,rm,5,1);assert r==0;u,_=apply(u,lm,5,0);assert legal(u,5,'R')==set(tail)
 for x,y in tail.items():
  v,_=apply(u,x,5,0);v,_=apply(v,y,5,0);assert not legal(v,5,'R')
print('witness: two reachability paths, 5+7 terminal branches PASS')
R=Random(1729);cnt=0;cone=0
for h in range(1,13):
 for _ in range(200):
  w=R.randrange(1,31);b=tuple(R.randrange(1<<h) for _ in range(w));i=R.randrange(w+1);j=R.randrange(i,w+1)
  a,c,d=(summary(b[:i],h),summary(b[i:j],h),summary(b[j:],h))
  assert merge(merge(a,c),d)==merge(a,merge(c,d))==summary(b,h);cnt+=1
  # Remove original runs without compaction to generate a stable mask for cone checks.
  _,s=clear_ref(b,h);assert stable(s,h)
  for t in ('L','R'):
   for m in legal(s,h,t):
    l=int(m[1:])-1;k={'V':1,'S':2,'H':3}[m[0]];a1,r=apply(s,m,h,1)
    if r==0:
     c0=tuple(v.bit_count() for v in s);c1=tuple(v.bit_count() for v in a1)
     assert all(c1[z]==c0[z] for z in range(w) if not l-3<=z<l+k+3)
     a2,q=apply(s,m,h,2)
     if q==0:
      _,u=clear_ref(packed(c0),h);c2=tuple(v.bit_count() for v in u)
      assert all(a2[z]==packed(c2)[z] for z in range(w) if not l-6<=z<l+k+6)
    cone+=1
print('summary triples:',cnt,'; stable move cone checks:',cone,'PASS')
