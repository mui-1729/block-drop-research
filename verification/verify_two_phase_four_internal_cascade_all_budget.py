"""4x4 internal HSV obstruction: affine up certificate and direct checks.
Python 3.10+. No external dependencies. Run as a standalone script.
"""
from functools import lru_cache
from itertools import product
INF=float('inf')

@lru_cache(None)
def event(b):
    d=[0]*4
    for i,x in enumerate(b):
        v=x&(x>>1)&(x>>2)&(x>>3)
        d[i]=v|v<<1|v<<2|v<<3
    v=b[0]&b[1]&b[2]&b[3]
    d=[x|v for x in d]
    return tuple((1<<(x&~y).bit_count())-1 for x,y in zip(b,d)) if any(d) else None

def moves(b,t):
    for w in ((1,2) if t==0 else (2,3)):
        for i in range(5-w):
            h=4-w;a=max(x.bit_length() for x in b[i:i+w])
            if a+h<=4:
                yield tuple(x|(((1<<h)-1)<<a) if i<=j<i+w else x for j,x in enumerate(b))

def compact(s):return tuple((1<<int(x))-1 for x in s)
def mirror(b):return min(b,b[::-1])

def combine(L,R):
    A0=max((x[2] for x in R),default=-1);A1=max((x[3] for x in R),default=-1)
    B0=min((x[0] for x in L),default=INF);B1=min((x[1] for x in L),default=INF)
    if A0==-1 or B1==-1:X=A0
    elif B0==-1:X=max(A0,min(B1+1,A1+2))
    else:X=max(A0,min(B1+1,max(A1+2,B0+3)))
    Z=min(B0,X+1);Y=max(A1,Z+1 if Z>=0 else -1);W=min(B1,X,Y+1)
    return X,Y,Z,W

@lru_cache(None)
def tgame(b,r):
    if not r:b=tuple((1<<x.bit_length())-1 for x in b)
    if b>b[::-1]:return tgame(b[::-1],r)
    C=[[],[]]
    for t in (0,1):
        for y in moves(b,t):
            k=r
            while k and (v:=event(y)) is not None:y=v;k-=1
            C[t].append(tgame(y,k))
    return combine(*C)

# Affine comparisons valid on all k>=0, not a test at sample k.
def add(a,k):return (a[0]+k,a[1])
def choose(a,b,high):
    if a[0]==INF or b[0]==INF:
        return (INF,0) if high else (b if a[0]==INF else a)
    if a[0]==b[0]:return (max if high else min)(a,b,key=lambda x:x[1])
    if (a[0]<b[0] and a[1]<=b[1]) or (a[0]>b[0] and a[1]>=b[1]):
        return (max if high else min)(a,b)
    raise ValueError(('crossing',a,b))

def mx(*a):
    v=a[0]
    for w in a[1:]:v=choose(v,w,True)
    return v

def mn(*a):
    v=a[0]
    for w in a[1:]:v=choose(v,w,False)
    return v

def isneg(a):
    if a[0]==-1 and a[1]!=0:raise ValueError(('branch',a))
    return a==(-1,0)

def ac(L,R):
    A0=mx(*[x[2] for x in R]) if R else (-1,0)
    A1=mx(*[x[3] for x in R]) if R else (-1,0)
    B0=mn(*[x[0] for x in L]) if L else (INF,0)
    B1=mn(*[x[1] for x in L]) if L else (INF,0)
    if isneg(A0) or isneg(B1):X=A0
    elif isneg(B0):X=mx(A0,mn(add(B1,1),add(A1,2)))
    else:X=mx(A0,mn(add(B1,1),mx(add(A1,2),add(B0,3))))
    Z=mn(B0,add(X,1));Y=mx(A1,(-1,0) if isneg(Z) else add(Z,1));W=mn(B1,X,add(Y,1))
    return X,Y,Z,W

def closure():
    S={mirror(compact(c)) for c in product(range(4),repeat=4) if min(c)==0}
    D=set(S);queue=list(S)
    while queue:
        b=queue.pop()
        for t in (0,1):
            for y in moves(b,t):
                if event(y) is not None:continue
                y=mirror(y)
                if y not in D:D.add(y);queue.append(y)
    assert (len(S),len(D))==(91,231)
    return sorted(D,key=lambda b:-sum(x.bit_count() for x in b))

def certify(D,b,p=2):
    A={}
    for i in range(-2,p):
        A[i]={}
        for B in D:
            v=tgame(B,b+i);w=tgame(B,b+i+p)
            assert all(x==INF and y==INF or x!=INF and y!=INF and y>=x for x,y in zip(v,w))
            A[i][B]=tuple((x,0 if x==INF else y-x) for x,y in zip(v,w))
    for i in range(p):
        done={}
        for B in D:
            C=[[],[]]
            for t in (0,1):
                for y in moves(B,t):
                    a=event(y);d=0
                    while a is not None:y=a;d+=1;a=event(y)
                    y=mirror(y);C[t].append(A[i-d][y] if d else done[y])
            done[B]=ac(*C)
        assert done==A[i],('phase mismatch',b,i)
    for i in (-2,-1):
        for B in D:
            assert tuple((a+s,s) for a,s in A[i][B])==A[i+p][B]
    return A

def thresholds(r):
    X=tgame(compact('2212' if r==1 else '1101'),max(0,r-2))
    Y=tgame(compact('1100'),r-1)
    return X,Y,combine([X,Y],[Y]),combine([Y],[Y])

def affine_main():
    D=closure()
    for b in range(15,24):
        try:A=certify(D,b);print('certificate start',b);break
        except (ValueError,AssertionError) as e:print('failed candidate',b,str(e)[:100])
    else:raise AssertionError('no certificate')
    assert b==23
    for r in range(b+2,b+4):
        X=A[r-2-b][mirror(compact('1101'))]
        i=r-1-b;k=i//2;i%=2
        Y=tuple((a+k*s,s) for a,s in A[i][mirror(compact('1100'))])
        J=ac([X,Y],[Y]);K=ac([Y],[Y])
        assert X==((r-12,2),(r-12,2),(r-13,2),(r-13,2))
        assert Y==J==((r-11,2),(r-11,2),(r-12,2),(r-12,2))
        assert K==((r-10,2),(r-10,2),(r-11,2),(r-11,2))
        print('phase',r,X,Y,J,K)
    print('symbolic coordinates',len(D)*4*2)
    for r in range(1,12):
        X,Y,J,K=thresholds(r);assert X[0]>=0 and Y[2]==-1
    X,Y,J,K=thresholds(12)
    assert J==(3,3,2,2) and K==(4,3,2,3)
    for r in range(15,b+2):
        X,Y,J,K=thresholds(r)
        assert J==(r-11,r-11,r-12,r-12)
        assert K==(r-10,r-10,r-11,r-11)
    print('finite threshold bridges passed')

# Uncanonized game DAG for independent Conway-order and external-context checks.
nodes=[];ids={}
def game(L=(),R=()):
    key=(tuple(sorted(set(L))),tuple(sorted(set(R))))
    if key not in ids:ids[key]=len(nodes);nodes.append(key)
    return ids[key]

@lru_cache(None)
def le(a,b):
    return not any(le(b,l) for l in nodes[a][0]) and not any(le(r,a) for r in nodes[b][1])

@lru_cache(None)
def g(b,r):
    if not r:b=tuple((1<<x.bit_length())-1 for x in b)
    if b>b[::-1]:return g(b[::-1],r)
    C=[[],[]]
    for t in (0,1):
        for y in moves(b,t):
            k=r
            while k and (v:=event(y)) is not None:y=v;k-=1
            C[t].append(g(y,k))
    return game(*C)

def exact_main():
    for r in (13,14):
        Y=g(compact('1100'),r-1);X=g(compact('1101'),r-2)
        J=g((14,14,3,0),r);K=game([Y],[Y])
        assert J==game([X,Y],[Y])
        assert le(K,J) and not le(J,K)
        print(r,'strict',le.cache_info(),flush=True)
    le.cache_clear()

@lru_cache(None)
def rightwin(a,m,e,t):
    opts=[rightwin(v,m,e,1-t) for v in nodes[a][t]]
    if m:opts.append(rightwin(a,m-1,e^(t==1),1-t))
    if e:opts.append(rightwin(a,m,0,1-t))
    return (all if t==0 else any)(opts)

def context_main():
    for r in (12,15,16,23,24,25,26,40):
        Y=g(compact('1100'),r-1);X=g(compact('1101'),r-2)
        J=game([X,Y],[Y]);K=game([Y],[Y]);m=4 if r==12 else r-10
        assert rightwin(K,m,0,1) and not rightwin(J,m,0,1)
        print(r,m,'K,J',True,False)
    print(rightwin.cache_info())

if __name__=='__main__':
    affine_main();exact_main();context_main()
