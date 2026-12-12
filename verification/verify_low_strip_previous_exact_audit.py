"""Independent recheck of the earlier branch's short-strip exact-value formulas."""
from functools import cache
from itertools import product
from verify_concentrated_escape import Z,form,num,le,eq,game
@cache
def add(a,b):
    return tuple(frozenset([add(x,b) for x in a[p]]+[add(a,x) for x in b[p]]) for p in (0,1))
star=form([Z],[Z]);X=form([Z],[num(-1)]);Y=form([Z],[num(-2)])
D=[form([star],[num(-j)]) for j in range(3)]
U=[form([Z,star],[num(-j)]) for j in (1,2)]
V=form([star],[num(-1),add(num(-1),star)])
W=form([X],[num(-3)])
def single(a,k,b):
    q=a//3+b//3;i=a%3;j=b%3;t=(i==2)+(j==2)
    if k==2:g=X if t==2 else star
    elif k==3:g=add(num(-1),X) if t==2 else Y if i+j==3 else X
    elif k==4:g=D[2] if t else U[(i+j==2)]
    elif k==5:g=V if i+j==0 else W if t==2 else D[2]
    return add(num(-q),g)
def two(a,g,b):
    q=a//3+b//3;t=(a%3==2)+(b%3==2)
    if g==1:return add(num(-q),D[t])
    q+=g//3
    if g%3!=2 or t==0:return num(-q)
    if t==2:return num(-q-1)
    return add(num(-q),add(X,star))
def main():
    c=0
    for n in range(9):
        for w in product((1,2),repeat=n):
            assert eq(game((1,1,1)+w),add(game(w),num(-1))),w
            assert eq(game(w+(1,1,1)),add(game(w),num(-1))),w
            c+=2
    print('old terminal identity rerun:',c,flush=True)
    c=0
    for a,k,b in product(range(9),range(2,6),range(9)):
        assert eq(game((1,)*a+(2,)*k+(1,)*b),single(a,k,b)),(a,k,b)
        c+=1
    print('old single run exact values rerun:',c,flush=True)
    c=0
    for a,g,b in product(range(7),range(1,10),range(7)):
        assert eq(game((1,)*a+(2,2)+(1,)*g+(2,2)+(1,)*b),two(a,g,b)),(a,g,b)
        c+=1
    print('old two run exact values rerun:',c,flush=True)
    K=form([num(2)],[Z]);actual=form([K,num(2)],[Z]);candidate=form([form([num(1)],[Z]),num(2)],[Z])
    assert eq(candidate,K) and not le(actual,K)
    print('nonstrict grid counterexample: 1',flush=True)
if __name__=='__main__':main()
