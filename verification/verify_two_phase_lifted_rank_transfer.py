"""Independent r=1 transfer and right-rank verification, Python 3.10+.
The transfer routines tr/lp are tested only at r=1; they process one clear event.
"""
from functools import lru_cache
from itertools import product
import random, collections

def moves(b,L):
 n=len(b)
 for w in ((1,2) if L else (2,3)):
  h=4-w
  for i in range(n-w+1):
   t=max(x.bit_length() for x in b[i:i+w])
   if t+h<=n:
    y=list(b);v=((1<<h)-1)<<t
    for j in range(i,i+w):y[j]|=v
    yield 'VSH'[w-1]+str(i+1),tuple(y)
@lru_cache(None)
def event(b):
 n=len(b);d=[0]*n
 for i,x in enumerate(b):
  z=x&(x>>1)&(x>>2)&(x>>3)
  d[i]=z|(z<<1)|(z<<2)|(z<<3)
 for i in range(n-3):
  z=b[i]&b[i+1]&b[i+2]&b[i+3]
  for j in range(i,i+4):d[j]|=z
 if not any(d):return None
 return tuple((1<<((x&~y).bit_count()))-1 for x,y in zip(b,d))
@lru_cache(None)
def zwin(x,L):
 n=len(x)
 return (any if L else all)(zwin(x[:i]+(v,)*w+x[i+w:],not L) for w in ((1,2) if L else (2,3)) for i in range(n-w+1) if (v:=min(x[i:i+w])-(4-w))>=0)
@lru_cache(None)
def win(b,r,L):
 if not r:return zwin(tuple(len(b)-x.bit_length() for x in b),L)
 def children():
  for _,y in moves(b,L):
   j=r
   while j and (c:=event(y)) is not None:y=c;j-=1
   yield win(y,j,not L)
 return (any if L else all)(children())
def compact(c):return tuple((1<<x)-1 for x in c)
def status(b,r):return 'L' if win(b,r,1) and win(b,r,0) else 'N' if win(b,r,1) else 'P' if win(b,r,0) else 'R'

def safe(b):return event(b) is None
def merge(b, additions):
 return tuple(x|y for x,y in zip(b,additions))
def compatible(b,a,c):
 return not any(x&y for x,y in zip(a,c)) and safe(merge(merge(b,a),c))
def lifted(b,L):
 n=len(b)
 for w in ((1,2) if L else (2,3)):
  h=4-w
  for i in range(n-w+1):
   for t in range(max(x.bit_length() for x in b[i:i+w]),n-h+1):
    a=tuple((((1<<h)-1)<<t) if i<=j<i+w else 0 for j in range(n))
    if safe(merge(b,a)):yield a
def mutex(b):
 r=[m for m,_ in moves(b,False)]
 def topafter(y):return not any(moves(y,False))
 return all(topafter(y) for _,y in moves(b,False))
def rank(b):
 n=len(b);C=n*(3 if n==4 else 4)-sum(x.bit_count() for x in b)
 cap=(C+3)//6
 if cap<=0:return 0
 R=list(lifted(b,False))
 if not R:return 0
 if cap==1:return 1
 L=list(lifted(b,True))
 for i,a in enumerate(R):
  for c in R[i+1:]:
   if not compatible(b,a,c):continue
   p=merge(a,c)
   if any(compatible(b,p,l) for l in L):return cap
 return 1
@lru_cache(None)
def actual(b,L):
 return max((int(not L)+actual(y,not L) for _,y in moves(b,L) if safe(y)),default=0)
@lru_cache(None)
def tr(b,r,j):
 for _,y in moves(b,False):
  if (c:=event(y)) is not None:
   if not win(c,r-1,True):return False
  elif j:
   good=False
   for _,z in moves(y,True):
    if (c:=event(z)) is not None:
     if win(c,r-1,False):good=True;break
    elif tr(z,r,j-1):good=True;break
   if not good:return False
 return True
def lp(b,r,j):
 return any(win(c,r-1,False) if (c:=event(y)) is not None else tr(y,r,j) for _,y in moves(b,True))
if __name__=='__main__':
 rng=random.Random(1729)
 for n in (4,5):
  src=product(range(1<<n),repeat=n) if n==4 else (tuple(rng.randrange(1<<n) for i in range(n)) for _ in range(40000))
  cnt=collections.Counter();ex=None
  for b in src:
   if not safe(b):continue
   j=rank(b);t=max(actual(b,0),actual(b,1));assert t<=j,(b,t,j)
   m=mutex(b);cnt['input']+=1;cnt['rank'+str(j)]+=1;cnt['true'+str(t)]+=1;cnt['mutex']+=m;cnt['new']+=(j<=1 and not m)
   if j<=1 and not m and t==1 and ex is None and any(safe(y) and any(moves(y,False)) for _,y in moves(b,False)):
    ex=b
   assert tr(b,1,j)==win(b,1,False),(b,j,'R')
   assert lp(b,1,j)==win(b,1,True),(b,j,'L')
  print(n,cnt,'example',ex,flush=True)
  print('cache',actual.cache_info(),tr.cache_info(),win.cache_info(),flush=True)
  actual.cache_clear();tr.cache_clear();win.cache_clear();event.cache_clear()
