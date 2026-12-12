from collections import Counter
from fractions import Fraction as F
from verify_width_three_central_period_four import game, number, rel, N

# A profile is (comparison to 0, to EVERY number in (0,1), to 1).
# Outside [0,1], every high-minimum position lies strictly between those numbers.
def p0(g,h):
    g,h=sorted((g,h))
    if g<=1: return '=<<' if h<=2 else '>>=' if h<=5 else '>>>'
    if g==5: return '=<<' if h<=6 else '>>=' if h<=9 else '>>>'
    if g in (6,10,11,15): return '>>=' if h<= {6:8,10:12,11:12,15:16}[g] else '>>>'
    if g==2 or (g==7 and h not in (8,9)):return '?<<'
    if g==3 or g==7:return '???'
    if g in (4,9):return '>??'
    if g in (8,12,13,17):return '>>?'
    if g in (14,16) or g>=18:return '>>>'
    raise AssertionError((g,h))

def ge(r):return r in ('>','=')
def le(r):return r in ('<','=')
def certify(g,h):
    parent=p0(g,h)
    S=p0(g-2,g-2)
    left=[S]
    if g>=3:left.append(p0(g-3,h))
    if h>=3:left.append(p0(g,h-3))
    A=[any(ge(p[i]) for p in left) for i in range(3)]
    B=[le(S[i]) for i in range(3)]
    P=[ge(r) for r in parent];Q=[le(r) for r in parent]
    # 0 has no number options; 1 has only the left option 0.
    assert Q[0]==(not A[0]) and P[0]==(not B[0]),(g,h,parent,A,B)
    assert Q[2]==(not A[2]) and P[2]==(not B[2] and not Q[0]),(g,h,parent,A,B)
    # Every standard dyadic 0<x<1 has left option 0 or interior, right option interior or 1.
    # Check all possible endpoint/interior combinations, not just x=1/2.
    for l in (0,1):
        assert P[1]==(not B[1] and not Q[l]),(g,h,parent,A,B,l)
    for r in (1,2):
        assert Q[1]==(not A[1] and not P[r]),(g,h,parent,A,B,r)

def profile(a,b,c):
    if b<=a and b<=c:
        m=b;r=m%4
        if r==0:
            t=(a-m)//3+(c-m)//3
            return '=<<' if t==0 else '>>=' if t==1 else '>>>'
        if r==1:
            if m+2 not in (a,c):return '<<<'
            u=c if a==m+2 else a
            return '???' if u>=m+2 else '?<<'
        if r==2:return '?<<' if a==c==m else '???'
        return '>??' if a==c==m else '???'
    if a>c:a,c=c,a
    m=a;i=b-m;j=c-m;g,h=sorted((i,j));r=m%4
    assert b>m and c>=m
    if r==0:return p0(g,h)
    if r==1:
        candidates=[]
        if g==1:candidates.append(0)
        if i==2:candidates.append(int(j>=2))
        if j==2:candidates.append(int(i>=2))
        return '<<<' if not candidates else '???' if max(candidates)==1 else '?<<'
    if r==2:return '???' if j>0 else '?<<'
    if j==0:return '=<<' if i<=2 else '><<'
    L=p0(g+3,h+3)
    return ('<' if g==4 else '?')+('?' if ge(L[1]) else '<')+('?' if ge(L[2]) else '<')

def predict(a,b,c,x):
    if x<0:return '>'
    if x>1:return '<'
    return profile(a,b,c)[0 if x==0 else 2 if x==1 else 1]

if __name__=='__main__':
    # For h>=21, h-3>=18 and all row profiles are constant for h>=18.
    # Thus h=21 is a symbolic tail representative, not a height cutoff assumption.
    checks=0
    for g in range(2,18):
        for h in range(g,22):
            certify(g,h);checks+=1
    print('symbolic transfer rows (8 Boolean equations each):',checks,flush=True)
    xs=[F(-1),F(-1,1024),F(0),F(1,1024),F(1,4),F(3,8),F(1,2),F(5,8),F(3,4),F(1023,1024),F(1),F(1025,1024),F(2)]
    stats=Counter();n=0
    for m in range(8,24):
        for i in range(0,25):
            for j in range(0,31):
                for a,b,c in [(m,m+i,m+j),(m+i,m,m+j)]:
                    g=game((a,b,c));stats[profile(a,b,c)]+=1
                    for x in xs:
                        got=rel(g,number(x));want=predict(a,b,c,x)
                        assert got==want,((a,b,c),x,got,want);n+=1
    print('profile counts (overlapping positions):',dict(sorted(stats.items())),flush=True)
    print('direct legal-game numeric comparisons:',n,'nodes:',len(N),flush=True)
    print('all checks passed',flush=True)
