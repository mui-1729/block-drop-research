"""Finite sanity check only; theorem uses explicit Conway inequalities and induction."""
from functools import lru_cache
forms = []
index = {}

def form(L=(), R=()):
    key = tuple(sorted(set(L))), tuple(sorted(set(R)))
    if key not in index:
        index[key] = len(forms)
        forms.append(key)
    return index[key]

zero = form()
one = form([zero])
two = form([one])

@lru_cache(None)
def le(a, b):
    if a == b:
        return True
    return not any(le(b, x) for x in forms[a][0]) and not any(le(x, a) for x in forms[b][1])

def eq(a, b):
    return le(a, b) and le(b, a)

def settle(cols, r):
    # Independent cell-list implementation; horizontal clears impossible at width 2.
    while r:
        doomed = [set() for _ in cols]
        for i, c in enumerate(cols):
            for j in range(3):
                if all(c[j:j+4]):
                    doomed[i].update(range(j, j+4))
        if not any(doomed):
            break
        cols = tuple(tuple([1]*sum(v and j not in doomed[i] for j,v in enumerate(c)) + [0]*(6-sum(v and j not in doomed[i] for j,v in enumerate(c)))) for i,c in enumerate(cols))
        r -= 1
    return cols, r

def packed(a,b):
    return tuple(tuple([1]*v+[0]*(6-v)) for v in (a,b))

@lru_cache(None)
def raw(cols, r):
    if cols[0] > cols[1]:
        return raw(cols[::-1], r)
    h = [max([j+1 for j,v in enumerate(c) if v]+[0]) for c in cols]
    L,R=[],[]
    for i,k,d in [(0,1,3),(1,1,3),(0,2,2)]:
        y=max(h[i:i+k]);
        if y+d>6: continue
        z=[list(c) for c in cols]
        for j in range(i,i+k):
            z[j][y:y+d]=[1]*d
        c,q=settle(tuple(map(tuple,z)),r)
        v=raw(c,q)
        L.append(v)
        if k==2: R.append(v)
    return form(L,R)

F=[form([one],[one])]
for j in range(1,41): F.append(form([two],[F[-1]]))
checks=0
for r in range(1,21):
    E=raw(packed(0,0),r); U=raw(packed(0,2),r); P=raw(packed(0,3),r)
    Q=raw(packed(2,2),r); T=raw(packed(3,3),r)
    assert eq(E,F[2*r-1]);assert eq(Q,F[2*r-2]);assert eq(T,F[2*r-2]);checks+=3
    if r==1:
        assert eq(U,two) and eq(P,two);checks+=2
    else:
        assert le(U,E) and not le(E,U) and le(P,E) and not le(E,P);checks+=4
    assert le(U,F[2*r]);checks+=1
assert eq(raw(packed(0,0),0),one);checks+=1
for i in range(len(F)):
    for j in range(i+1,len(F)):
        assert not le(F[j],F[i]) and le(F[i],F[j])==(j>=i+2);checks+=2
print(f'PASS: {checks} exact equality/order tests, r=0..20, F_0..F_40; {len(forms)} raw forms')
