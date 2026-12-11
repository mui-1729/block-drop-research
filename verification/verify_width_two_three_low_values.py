from functools import lru_cache
nodes=[]; ids={}
def game(L=(),R=()):
    key=tuple(sorted(set(L))),tuple(sorted(set(R)))
    if key not in ids:
        ids[key]=len(nodes);nodes.append(key)
    return ids[key]
Z=game()
@lru_cache(None)
def integer(k):
    if k==0:return Z
    return game((integer(k-1),),()) if k>0 else game((),(integer(k+1),))
@lru_cache(None)
def ge(x,y):
    return not any(ge(y,r) for r in nodes[x][1]) and not any(ge(l,x) for l in nodes[y][0])
def eq(x,y):return ge(x,y) and ge(y,x)
@lru_cache(None)
def board(x):
    L=[];R=[]
    for k in (1,2,3):
        for i in range(len(x)-k+1):
            h=min(x[i:i+k])-(4-k)
            if h<0:continue
            v=board(x[:i]+(h,)*k+x[i+k:])
            if k<=2:L.append(v)
            if k>=2:R.append(v)
    return game(L,R)
@lru_cache(None)
def U(j):
    return game((Z,) if j==0 else (Z,U(j-1)),(Z,))
@lru_cache(None)
def W(k,j):
    return game((integer(k),) if j==0 else (integer(k),W(k,j-1)),(integer(-1),))
def check(x,g):
    assert eq(board(x),g),x
if __name__=='__main__':
    low=0
    for M in range(2,151):
        for x in [(2,M),(1,2,M),(1,M,2)]:
            check(x,U((M-2)//3));low+=1
        if M>=3:
            check((3,M),game((integer(M//3),),(Z,)));low+=1
            for x in [(1,3,M),(1,M,3)]:
                check(x,W(M//3,0));low+=1
        if M>=4:
            check((4,M),game((integer(M//3),),(U(0),)));low+=1
    middle=0
    for a in range(2,81):
        for c in range(a,81):
            k=max(a,c)//3
            j=max((y-2)//3 for x,y in [(a,c),(c,a)] if x//3==k)
            check((a,2,c),W(k,j));middle+=1
    print(f'low={low}, middle={middle}, mismatches=0; nodes={len(nodes)}')
