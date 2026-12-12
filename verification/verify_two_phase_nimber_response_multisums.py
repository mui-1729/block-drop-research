"""Independent ordinary-move oracle vs balanced two-reply set algebra."""
from functools import lru_cache
from itertools import combinations_with_replacement,product

@lru_cache(None)
def oracle(P,N,k,p):
    if not p:
        return (any(oracle(P[:i]+P[i+1:],N,k,1) for i in range(len(P))) or
                any(oracle(P,N[:j]+N[j+1:],k^t,1) for j,T in enumerate(N) for t in T) or
                any(oracle(P,N,l,1) for l in range(k)))
    return (all(oracle(P,N[:j]+N[j+1:],k,0) for j in range(len(N))) and
            all(oracle(P[:i]+P[i+1:],N,k^s,0) for i,S in enumerate(P) for s in S) and
            all(oracle(P,N,l,0) for l in range(k)))

def mex_filter(A,B):
    a=min(A,default=float('inf'));b=min(B,default=float('inf'))
    if a<b:return A,frozenset()
    if b<a:return frozenset(),B
    if a==float('inf'):return frozenset(),frozenset()
    return frozenset((a,)),frozenset((a,))

@lru_cache(None)
def loss(P,N):
    assert len(P)==len(N)
    if not P:return frozenset((0,)),frozenset((0,))
    A=None;B=None
    for j,T in enumerate(N):
        for t in T:
            Z=set()
            for i,S in enumerate(P):
                L,R=loss(P[:i]+P[i+1:],N[:j]+N[j+1:])
                Z.update(k^s^t for k in L for s in S)
            A=Z if A is None else A&Z
    for i,S in enumerate(P):
        for s in S:
            Z=set()
            for j,T in enumerate(N):
                L,R=loss(P[:i]+P[i+1:],N[:j]+N[j+1:])
                Z.update(k^s^t for k in R for t in T)
            B=Z if B is None else B&Z
    return mex_filter(frozenset(A),frozenset(B))

def pred(P,N,k):
    a,b=len(P),len(N)
    if a-b>=2:return True,True
    if b-a>=2:return False,False
    if a==b:
        L,R=loss(P,N)
        return k not in L,k in R
    if a==b+1:
        return True, all(k^s not in loss(P[:i]+P[i+1:],N)[0]
                         for i,S in enumerate(P) for s in S)
    return any(k^t in loss(P,N[:j]+N[j+1:])[1]
               for j,T in enumerate(N) for t in T),False

def norm(S):
    return min(tuple(sorted(s^t for s in S)) for t in S)

def main():
    sets=[tuple(i for i in range(1,4) if (m>>(i-1))&1) for m in range(1,8)]
    ps=[list(combinations_with_replacement(sets,d)) for d in range(4)]
    count=0
    for a,b in product(range(4),repeat=2):
        for P,N in product(ps[a],ps[b]):
            for k in range(8):
                got=(oracle(P,N,k,0),oracle(P,N,k,1))
                assert got==pred(P,N,k),(P,N,k,got,pred(P,N,k))
                count+=2
    print('all comparisons',count,'oracle',oracle.cache_info(),
          'loss',loss.cache_info(),flush=True)
    assert count==230400
    for d in (2,3):
        found=[]
        for P,N in product(ps[d],repeat=2):
            if sorted(map(norm,P))==sorted(map(norm,N)):continue
            L,R=loss(P,N)
            if L&R:found.append((P,N,L&R))
        print('nontrivial orbit relations d',d,'count',len(found),
              'examples',found[:5],flush=True)

if __name__=='__main__':main()
