"""Check three-column nonnegative integer contexts, including split cases."""
from functools import lru_cache
from itertools import product,groupby

def moves(x,p):
    for k in ((1,2) if p==0 else (2,3)):
        for i in range(len(x)-k+1):
            m=min(x[i:i+k])-(4-k)
            if m>=0:yield x[:i]+(m,)*k+x[i+k:]

@lru_cache(None)
def oracle(x,p,k=0):
    v=[oracle(y,1-p,k) for y in moves(x,p)]
    if p==0 and k:v.append(oracle(x,1,k-1))
    return (any if p==0 else all)(v)

def label(a,b):
    m,M=sorted((a,b))
    if m<=1:return '0' if M<=2 else 'A'
    if m==2:return 's' if M<=4 else 'F'
    if m==3:return 'F'
    if m==4:return 'B'
    return '0'

def add(a,b):
    if a=='0':return b
    if b=='0':return a
    if 'A' in (a,b):return 'A'
    if a==b=='s':return '0'
    if 's' in (a,b):return 'F' if 'B' in (a,b) else 'B'
    return 'A'

def t(x):
    if 0 in x:
        v='0'
        for ok,g in groupby(x,key=bool):
            if ok:
                z=tuple(g)
                v=add(v,label(*(z if len(z)==2 else (0,z[0]))))
        return int(v in ('s','F'))
    a,b,c=x;m=min(x)
    if (a==c==3 and b>=3) or m==4:return 0
    if m==2 or (m==1 and ((a==1 and min(b,c)==3) or(c==1 and min(a,b)==3))):return 2
    return 1

def u(x):return min([1+t(x)]+[t(y) for y in moves(x,0)])

if __name__=='__main__':
    for x in product(range(6),repeat=3):
        for k in range(5):
            assert (k>=u(x),k>=t(x))==(oracle(x,0,k),oracle(x,1,k)),(x,k,u(x),t(x))
    print('three-column integer-context comparisons',216*5*2,'mismatch 0')
