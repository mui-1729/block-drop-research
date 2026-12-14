"""All-nimber affine profile and sharp order-gap verification.
Python 3.10+, no dependencies. Default checks coefficient certificate and finite
bridges. Use --exact for the memory-intensive direct order checks, --contexts
for the exploratory 30-context test. The shifted comparison search is not a proof.
"""
from functools import lru_cache
from itertools import product
import sys
INF=float('inf')
@lru_cache(None)
def event(b):
    d=[0]*4
    for i,x in enumerate(b):
        v=x&(x>>1)&(x>>2)&(x>>3);d[i]=v|v<<1|v<<2|v<<3
    v=b[0]&b[1]&b[2]&b[3];d=[x|v for x in d]
    return tuple((1<<(x&~y).bit_count())-1 for x,y in zip(b,d)) if any(d) else None
def moves(b,t):
    for w in ((1,2) if t==0 else (2,3)):
        for i in range(5-w):
            h=4-w;a=max(x.bit_length() for x in b[i:i+w])
            if a+h<=4:
                yield tuple(x|(((1<<h)-1)<<a) if i<=j<i+w else x for j,x in enumerate(b))
def compact(s):return tuple((1<<int(x))-1 for x in s)
def mirror(b):return min(b,b[::-1])
def solve(A0,A1,B0,B1):
    if A0==-1 or B1==-1:X=A0
    elif B0==-1:X=max(A0,min(B1+1,A1+2))
    else:X=max(A0,min(B1+1,max(A1+2,B0+3)))
    Z=min(B0,X+1);Y=max(A1,Z+1 if Z>=0 else -1);W=min(B1,X,Y+1)
    return X,Y,Z,W
def combine(L,R):
    a,b=-1,INF;out=[]
    for j in range(4):
        A0=max([a]+[x[j][2] for x in R]);A1=max([a]+[x[j][3] for x in R])
        B0=min([b]+[x[j][0] for x in L]);B1=min([b]+[x[j][1] for x in L])
        v=solve(A0,A1,B0,B1);out.append(v);a=max(a,v[2],v[3]);b=min(b,v[0],v[1])
    return tuple(out)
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
def vals(r):
    X=tgame(compact('2212' if r==1 else '1101'),max(0,r-2))
    Y=tgame(compact('1100'),r-1)
    return X,Y,combine([X,Y],[Y]),combine([Y],[Y])
def add(a,k):return a[0]+k,a[1]
def choose(a,b,high):
    if a[0]==INF or b[0]==INF:return (INF,0) if high else (b if a[0]==INF else a)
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
def acsolve(A0,A1,B0,B1):
    if isneg(A0) or isneg(B1):X=A0
    elif isneg(B0):X=mx(A0,mn(add(B1,1),add(A1,2)))
    else:X=mx(A0,mn(add(B1,1),mx(add(A1,2),add(B0,3))))
    Z=mn(B0,add(X,1));Y=mx(A1,(-1,0) if isneg(Z) else add(Z,1));W=mn(B1,X,add(Y,1))
    return X,Y,Z,W
def ac(L,R):
    a,b=(-1,0),(INF,0);out=[]
    for j in range(4):
        A0=mx(a,*[x[j][2] for x in R]);A1=mx(a,*[x[j][3] for x in R])
        B0=mn(b,*[x[j][0] for x in L]);B1=mn(b,*[x[j][1] for x in L])
        v=acsolve(A0,A1,B0,B1);out.append(v);a=mx(a,v[2],v[3]);b=mn(b,v[0],v[1])
    return tuple(out)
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
def certify(D,b=23,p=2):
    A={}
    for i in range(-2,p):
        A[i]={}
        for B in D:
            v=tgame(B,b+i);w=tgame(B,b+i+p)
            assert all(x==INF and y==INF or x!=INF and y!=INF and y>=x for a,z in zip(v,w) for x,y in zip(a,z))
            A[i][B]=tuple(tuple((x,0 if x==INF else y-x) for x,y in zip(a,z)) for a,z in zip(v,w))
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
            assert tuple(tuple((a+s,s) for a,s in v) for v in A[i][B])==A[i+p][B]
    return A
def affine_main():
    D=closure();A=certify(D)
    print('symbolic coordinates',len(D)*16*2)
    for r in (25,26):
        X=A[r-2-23][mirror(compact('1101'))];i=r-1-23;k=i//2;i%=2
        Y=tuple(tuple((a+k*s,s) for a,s in v) for v in A[i][mirror(compact('1100'))])
        J=ac([X,Y],[Y]);K=ac([Y],[Y])
        assert X==(((r-12,2),(r-12,2),(r-13,2),(r-13,2)),)*4
        assert Y==J==(((r-11,2),(r-11,2),(r-12,2),(r-12,2)),)*4
        assert K==(((r-10,2),(r-10,2),(r-11,2),(r-11,2)),)*4
        print('phase',r,X[0],Y[0],J[0],K[0])
    for r in range(15,25):
        X,Y,J,K=vals(r)
        assert X==((r-12,r-12,r-13,r-13),)*4
        assert J==Y==((r-11,r-11,r-12,r-12),)*4
        assert K==((r-10,r-10,r-11,r-11),)*4
    print('10 finite bridges, all passed',tgame.cache_info())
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
    for r in (15,16,17,18):
        X=g(compact('1101'),r-2);Y=g(compact('1100'),r-1)
        J=g((14,14,3,0),r);K=game([Y],[Y])
        assert J==game([X,Y],[Y])
        assert le(Y,X) and not le(J,X) and not le(X,J) and le(K,J) and not le(J,K)
        print(r,'Y<X, X fuzzy J, J>K',le.cache_info(),flush=True)
        le.cache_clear()
@lru_cache(None)
def neg(a):return game([neg(x) for x in nodes[a][1]],[neg(x) for x in nodes[a][0]])
@lru_cache(None)
def plus(a,b):
    return game([plus(x,b) for x in nodes[a][0]]+[plus(a,x) for x in nodes[b][0]],
                [plus(x,b) for x in nodes[a][1]]+[plus(a,x) for x in nodes[b][1]])
@lru_cache(None)
def cgame(b,r,c):
    if c==game():return tgame(b,r)
    if not r:b=tuple((1<<x.bit_length())-1 for x in b)
    if b>b[::-1]:return cgame(b[::-1],r,c)
    C=[[],[]]
    for t in (0,1):
        for y in moves(b,t):
            k=r
            while k and (v:=event(y)) is not None:y=v;k-=1
            C[t].append(cgame(y,k,c))
        C[t].extend(cgame(b,r,d) for d in nodes[c][t])
    return combine(*C)
def context_main():
    z=game();s=game([z],[z]);u=game([z],[s]);one=game([z],[]);n=game([],[z]);s2=game([z,s],[z,s])
    C=[game([z],[u]),game([z],[neg(u)]),game([z],[game([z],[n])]),
       game([z],[game([z],[plus(n,s)])]),game([z],[plus(u,s)]),game([z],[plus(neg(u),s)]),
       game([u],[z]),game([neg(u)],[z]),game([z],[s2]),game([z],[plus(u,s2)]),
       game([z],[plus(neg(u),s2)]),game([one],[n]),game([z],[n]),game([u],[u]),game([neg(u)],[neg(u)])]
    C+=list(map(neg,C));count=0
    for c in C:
        for r in (15,17,20,25,26,30):
            assert cgame((14,14,3,0),r,c)==cgame(compact('1100'),r-1,c)
            count+=1
    print('exploratory context profiles',count,cgame.cache_info())
if __name__=='__main__':
    affine_main()
    if '--exact' in sys.argv:exact_main()
    if '--contexts' in sys.argv:context_main()
