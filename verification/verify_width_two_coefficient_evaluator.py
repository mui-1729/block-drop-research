import width_two_coefficient_evaluator as ev
from verify_width_two_all_exact import C,F,z,s,N,Q,R,Z,U,W,K,E,B,J,A,G,add,eq,le
from verify_width_two_cold_basis import P,neg,mul,rel
from fractions import Fraction as Fr
import random
@C(None)
def num(x):
    x=Fr(x)
    if not x:return z
    if x.denominator==1:return F([num(x-1)]) if x>0 else F([],[num(x+1)])
    d=Fr(1,x.denominator);return F([num(x-d)],[num(x+d)])
@C(None)
def sw(t,b):return F([num(t/2)],[add(num(-t/2),s if b else z)])
@C(None)
def av(k):
    l,r=ev.atom_opts(k);return F([value(l)],[value(r)])
@C(None)
def value(x):
    v=num(x.q)
    if x.e:v=add(v,s)
    for t,b in ev.switches(x):v=add(v,sw(t,b))
    for k,n in x.a:v=add(v,mul(av(k),n))
    return v
@C(None)
def T7(j):return A if not j else F([z,T7(j-1)],[z])
if __name__=='__main__':
    count=0
    for j in range(31):
        assert eq(add(T7(j),s),value(ev.V(j))),j;count+=1
        assert eq(add(W(j),s),value(ev.atom('Y',j))),j;count+=1
        assert eq(K(B,j),value(ev.plus(ev.B(),ev.H(1,1,j)))),j;count+=1
        assert eq(K(F([num(1),J],[s]),j),value(ev.plus(ev.B(),ev.atom('F',j)))),j;count+=1
    print('four exceptional family equalities:',count,flush=True)
    count=0
    for m in range(25):
        for M in range(m,min(m+5,27)):
            x=ev.width2(m,M)
            assert eq(G(m,M),value(x)),(m,M);count+=1
    print('complete local conversion equalities:',count,flush=True)
    count=0
    for m in range(25):
        for M in range(m,m+12):
            x=ev.width2(m,M)
            assert ev.relation(x)==rel(G(m,M),z),(m,M);count+=1
    print('local outcome checks:',count,flush=True)
    rng=random.Random(127);count=0
    pool=[(m,m+d) for m in range(0,16) for d in range(0,4)]
    for i in range(30):
        x=ev.zero;g=z
        for _ in range(rng.randrange(1,3)):
            m,M=rng.choice(pool);sg=rng.choice((-1,1));a=ev.width2(m,M)
            x=ev.plus(x,a if sg>0 else ev.neg(a));g=add(g,G(m,M) if sg>0 else neg(G(m,M)))
        q=rng.choice((Fr(0),-x.q,Fr(1,2)-x.q,-Fr(1,2)-x.q))
        x=ev.plus(x,ev.num(q));g=add(g,num(q))
        got=ev.relation(x);want=rel(g,z)
        assert got==want,(i,x,got,want);count+=1
    print('signed mixed-width-two comparisons:',count,flush=True)
    count=0
    pool2=[ev.H(Fr(1,2),0,1),ev.H(2,1,1),ev.P(2),ev.P(3),ev.atom('Y',0),ev.atom('Z',1),ev.V(1),ev.atom('F',0),ev.sw(Fr(1,2),1),ev.sw(2),ev.star]
    for i in range(40):
        x=ev.zero
        for a in rng.sample(pool2,rng.randrange(1,3)):x=ev.plus(x,a if rng.randrange(2) else ev.neg(a))
        h=ev.delta(x);x=ev.plus(x,ev.num(rng.choice((-h,h,Fr(0)))-x.q))
        got=ev.relation(x);want=rel(value(x),z)
        assert got==want,(i,x,got,want);count+=1
    print('general mixed coefficient boundary comparisons:',count,flush=True)
    print('all passed; evaluation cache:',ev.evaluate.cache_info(),'direct nodes:',len(N),flush=True)
