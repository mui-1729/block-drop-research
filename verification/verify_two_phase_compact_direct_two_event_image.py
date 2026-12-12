"""Independent compact direct-exit check, Python 3.10+.
Checks arithmetic heights, cascade classification and reverse image predicates
against a cell-set implementation. No win/lose recursion.
"""
from itertools import product
from collections import Counter

def stable(c):
    return max(c)<=3 and all(min(c[i:i+4])==0 for i in range(len(c)-3))

def formula(c,i,w):
    n=len(c);d=4-w;I=set(range(i,i+w));t=max(c[i:i+w])
    if t+d>n:return
    p=[0]*n
    for j in range(n-3):
        J=set(range(j,j+4))
        if not J&I:continue
        k=max(0,min(d,min(c[x] for x in J-I)-t))
        for x in J:p[x]=max(p[x],k)
    vertical={x for x in I if c[x]==t and t+d>=4}
    if not(vertical or any(p)):return 0,None,None
    a=tuple(0 if x in vertical else c[x]+(d if x in I else 0)-p[x] for x in range(n))
    b=tuple(0 if a[x]>=4 else a[x]-max([min(a[j:j+4]) for j in range(n-3) if j<=x<j+4]+[0]) for x in range(n))
    return 1+(a!=b),a,b

def direct(c,i,w):
    n=len(c);d=4-w;t=max(c[i:i+w])
    if t+d>n:return
    a={(x,y) for x,h in enumerate(c) for y in range(h)}|{(x,y) for x in range(i,i+w) for y in range(t,t+d)}
    def step(a):
        dead=set()
        for x,y in a:
            for dx,dy in [(1,0),(0,1)]:
                run={(x+k*dx,y+k*dy) for k in range(4)}
                if run<=a:dead|=run
        if not dead:return None
        return tuple(sum(x==j for x,y in a-dead) for j in range(n))
    c1=step(a)
    if c1 is None:return 0,None,None
    c2=step({(x,y) for x,h in enumerate(c1) for y in range(h)})
    return (2,c1,c2) if c2 is not None else (1,c1,c1)

def category(c,i,w):
    n=len(c);t=max(c[i:i+w])
    if w==1:return 'none'
    if w==3:
        if n==5 and t==3 and ((i==0 and c[0]==3 and max(c[1:3])<3 and min(c[3:])>0) or (i==2 and c[4]==3 and max(c[2:4])<3 and min(c[:2])>0)):return 'H-edge'
        return 'none'
    if t==1:
        I=set(range(i,i+2))
        p=max([max(0,min(2,min(c[x] for x in set(range(j,j+4))-I)-t)) for j in range(n-3) if set(range(j,j+4))&I]+[0])
        return 'S-middle' if p==1 else 'none'
    if t==3 and min(c[i:i+2])==2:return 'S-vertical'
    if n==5 and t>=2 and ((i==0 and c[0]==t and c[1]==0 and min(c[2:])>0) or (i==3 and c[4]==t and c[3]==0 and min(c[:3])>0)):return 'S-edge'
    return 'none'

def image_pred(x):
    n=len(x)
    if n==4:return max(x)<=1 and 1<=sum(x)<=2
    for y in (x,x[::-1]):
        if y[0]==0 and max(y)<=2 and (y[1]==0 or y[2]==0):return True
        if y[0]==0 and ((y[1]==1 and max(y[2:])<=2 and min(y[2:])==0) or (y[1]==0 and max(y[2:])<=1)):return True
    for i in range(4):
        if x[i:i+2]==(0,0) and stable(x[:i]+(2,3)+x[i+2:]):return True
    if max(x)>1:return False
    for i in range(4):
        if sum(x[i:i+2])!=1:continue
        I=set(range(i,i+2))
        for lo,hi in ((0,4),(1,5),(0,5)):
            J=set(range(lo,hi))
            if not I<=J or any(x[k] for k in range(n) if k not in J):continue
            c=tuple(v+2 if k in J-I else v for k,v in enumerate(x))
            if stable(c) and all(min(c[k] for k in set(range(j,j+4))-I)<=2 for j in range(2) if set(range(j,j+4))&I):return True
    return False

if __name__=='__main__':
    for n in (4,5):
        cnt=Counter();cats=Counter();images=set();examples={}
        for c in product(range(4),repeat=n):
            if not stable(c):continue
            for w in (1,2,3):
                for i in range(n-w+1):
                    f=formula(c,i,w);g=direct(c,i,w)
                    assert f==g,(c,i,w,f,g)
                    if f is None:continue
                    cnt[w,f[0]]+=1
                    k=category(c,i,w)
                    assert (k!='none')==(f[0]==2),(c,i,w,k,f)
                    if f[0]==2:
                        cats[k]+=1;images.add(f[2])
                        examples.setdefault(k,(c,i,w,f[1:]))
        predicted={c for c in product(range(4),repeat=n) if stable(c) and image_pred(c)}
        assert images==predicted,(images^predicted)
        print(n,'counts',dict(cnt),'cats',dict(cats),'images',len(images),
              'low',sum(max(x)<=2 for x in images),'reflection',
              len({min(x,x[::-1]) for x in images}),'examples',examples)
        print('image predicate',n,len(predicted),'difference',predicted^images)
