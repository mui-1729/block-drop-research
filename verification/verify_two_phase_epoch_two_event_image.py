"""Verify 4x4 full-epoch and arbitrary-input cascade images.
Also compare the 5x5 compact-epoch image to the direct image.
"""
from itertools import product
from collections import Counter,deque
from functools import lru_cache
from verify_two_phase_compact_direct_two_event_image import image_pred

def event(b):
    n=len(b);d=[0]*n
    for i,x in enumerate(b):
        z=x&(x>>1)&(x>>2)&(x>>3)
        d[i]=z|(z<<1)|(z<<2)|(z<<3)
    for i in range(n-3):
        z=b[i]&b[i+1]&b[i+2]&b[i+3]
        for j in range(i,i+4):d[j]|=z
    return tuple((1<<((x&~y).bit_count()))-1 for x,y in zip(b,d)) if any(d) else None

def moves(b,t):
    n=len(b)
    for w in ((1,2) if t==0 else (2,3)):
        h=4-w
        for i in range(n-w+1):
            a=max(x.bit_length() for x in b[i:i+w])
            if a+h>n:continue
            y=list(b)
            for j in range(i,i+w):y[j]|=((1<<h)-1)<<a
            yield (w,i),tuple(y)

def height(b):return tuple(z.bit_count() for z in b)

def epoch(n):
    C=[tuple((1<<x)-1 for x in c) for c in product(range(4),repeat=n)
       if all(min(c[i:i+4])==0 for i in range(n-3))]
    hist={(b,t):(b,t,[]) for b in C for t in (0,1)}
    queue=deque(hist);img=set();direct=set();by=Counter();new={}
    while queue:
        b,t=queue.popleft()
        orig,ot,path=hist[b,t]
        for m,y in moves(b,t):
            a=event(y)
            if a is None:
                if (y,1-t) not in hist:
                    hist[y,1-t]=(orig,ot,path+[m]);queue.append((y,1-t))
                continue
            z=event(a)
            if z is None:continue
            x=height(z);img.add(x);by[len(path)]+=1
            if not path:direct.add(x)
            if not image_pred(x):new.setdefault(x,(orig,ot,path,m,b,a))
    print('epoch',n,len(hist),len(img),len(direct),len(new),
          'reflection',len({min(x,x[::-1]) for x in img}),'paths',dict(by))
    if n==4:
        assert img==direct=={x for x in product(range(2),repeat=4) if 1<=sum(x)<=2}
        # Test length >=3 independently of shortest-state histories.
        two_paths=Counter()
        for b in C:
            for t in (0,1):
                for m,y in moves(b,t):
                    if event(y):continue
                    for m2,z in moves(y,1-t):
                        a=event(z)
                        if a and event(a):
                            two_paths[m[0],m2[0]]+=1
                        elif a is None:
                            for _,w in moves(z,t):
                                a2=event(w)
                                assert a2 is None or event(a2) is None
        print('two-step paths',dict(two_paths))
    else:
        assert (1,1,0,0,2) in new

@lru_cache(None)
def zwin(x,t):
    n=len(x)
    return (any if t==0 else all)(zwin(x[:i]+(h,)*w+x[i+w:],1-t)
        for w in ((1,2) if t==0 else (2,3)) for i in range(n-w+1)
        if (h:=min(x[i:i+w])-(4-w))>=0)

def arbitrary_four():
    D={};cnt=0;inputs=0
    for b in product(range(16),repeat=4):
        if event(b):continue
        inputs+=1
        for t in (0,1):
            for m,y in moves(b,t):
                a=event(y)
                if a and (z:=event(a)):
                    D.setdefault(height(z),(b,t,m,a));cnt+=1
    assert set(D)=={x for x in product(range(2),repeat=4) if sum(x)<=3}
    for x in D:
        f=tuple(4-v for v in x)
        assert zwin(f,0)==(x!=(1,0,0,1))
        assert zwin(f,1)==(sum(x)==0)
    print('arbitrary four',inputs,cnt,len(D),'terminal comparisons',2*len(D))

if __name__=='__main__':
    epoch(4);epoch(5);arbitrary_four()
