from itertools import product
from functools import cache

def verify(w,h):
    def clear(b):
        for c in b:
            if c & (c>>1) & (c>>2) & (c>>3):return True
        return any(b[i]&b[i+1]&b[i+2]&b[i+3] for i in range(w-3))
    def canon(b):return min(b,b[::-1])
    @cache
    def options(b,p):
        top=tuple(c.bit_length() for c in b);out=set()
        for k,d in (((1,3),(2,2)) if p==0 else ((3,1),(2,2))):
            for i in range(w-k+1):
                m=max(top[i:i+k])
                if m+d<=h:
                    t=list(b)
                    for j in range(i,i+k):t[j]|=((1<<d)-1)<<m
                    out.add(canon(tuple(t)))
        return tuple(out)
    @cache
    def can_force(b,p,t):
        if t==0:return False
        for a in options(b,p):
            if clear(a):return True
            if t>1 and all(clear(c) or can_force(c,p,t-1) for c in (a,)+options(a,1-p)):
                return True
        return False
    roots=set(canon(tuple((1<<c)-1 for c in v)) for v in product(range(4),repeat=w) if all(not all(v[i:i+4]) for i in range(w-3)))
    c=d=0
    for b in roots:
        for p in (0,1):
            assert can_force(b,p,2),(w,h,b,p,'own');c+=1
            for a in (b,)+options(b,1-p):
                assert clear(a) or can_force(a,p,2),(w,h,b,p,a,'opp');d+=1
    print(w,h,'roots',len(roots),'own starts',c,'opponent options including pass',d,flush=True)
    return c,d
if __name__=='__main__':
    a=b=0
    for w in range(2,8):
        for h in (5,6):
            c,d=verify(w,h);a+=c;b+=d
    print('total',a,b,flush=True)
