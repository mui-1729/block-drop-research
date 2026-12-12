from verify_width_three_central_period_four import game, number, rel, N
from fractions import Fraction as F
from collections import Counter

# Independent legal-move generator and Conway order imported from earlier verifier.
xs=sorted({F(-2),F(-1),F(0),F(1),F(2),F(3),F(1,2),F(1,4),F(3,4)} | {F(q)+s*F(1,2**k) for q in (0,1) for s in (-1,1) for k in (3,8)})

def expected(m,b,c,x):
    # Here the first end has the minimum, and b>m.
    if x<0:return '>'
    if m%4==1:
        candidates=[]
        if min(b,c)==m+1:candidates.append(0)
        if b==m+2:candidates.append(int(c>=m+2))
        if c==m+2:candidates.append(int(b>=m+2))
        return '?' if candidates and x<=max(candidates) else '<'
    if m%4==2:
        return '?' if x<=int(c>m) else '<'
    if x>1:return '<'
    return None

if __name__=='__main__':
    positions=Counter();period=Counter();formulas=Counter()
    for m in range(8,25):
        for b in range(m+1,m+17):
            for c in range(m,m+17):
                a=game((m,b,c));d=game((m+4,b+4,c+4));positions[m%4]+=1
                for x in xs:
                    n=number(x);got=rel(a,n);shift=rel(d,n)
                    assert got==shift,(m,b,c,x,got,shift)
                    period[m%4]+=1
                    want=expected(m,b,c,x)
                    if want is not None:
                        assert got==want,(m,b,c,x,got,want);formulas[m%4]+=1
    print('numbers sampled:',len(xs),'edge positions by residue:',dict(sorted(positions.items())),flush=True)
    print('translation equality checks:',dict(sorted(period.items())),sum(period.values()),flush=True)
    print('explicit formula/bound checks:',dict(sorted(formulas.items())),sum(formulas.values()),flush=True)
    count=0
    for m in range(8,33,4):
        for u in range(m,m+45):
            for a in ((m,u,m),(m,u,m+1),(m,m+1,u)):
                g=game(a);t=(u-m)//3;q=min(1,t)
                for x in xs:
                    want='>' if x<q or (x==q and t>=2) else '=' if x==q else '<'
                    assert rel(g,number(x))==want,(a,x,want);count+=1
    print('low-gap boundary comparisons:',count,'nodes:',len(N),flush=True)
    print('all checks passed',flush=True)
