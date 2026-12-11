"""Two-layer boundary transfer for 4x4, using structural r=0 evaluator."""
from functools import lru_cache
from itertools import product
from verify_two_phase_zero_clear import q, moves

K = list(product(range(5),repeat=4))
S = [c for c in K if max(c)<=3 and 0 in c]
Sset = set(S)
ROWS = [sum(1<<(4*y+i) for i in range(4)) for y in range(4)]
COLS = [sum(1<<(4*y+i) for y in range(4)) for i in range(4)]
LINES = ROWS+COLS

def compact(c):
    return sum(1<<(4*y+i) for i,h in enumerate(c) for y in range(h))

def heights(B):
    return tuple(max((y+1 for y in range(4) if B>>(4*y+i)&1),default=0) for i in range(4))

@lru_cache(None)
def event(B):
    rm=0
    for line in LINES:
        if B&line==line: rm|=line
    if not rm: return None
    C=B&~rm
    return tuple((C&col).bit_count() for col in COLS)

@lru_cache(None)
def options(B,t):
    h=heights(B)
    out=[]
    for k,d in ((1,3),(2,2)) if t==0 else ((3,1),(2,2)):
        for i in range(5-k):
            y=max(h[i:i+k])
            if y+d<=4:
                E=B|sum(1<<(4*z+j) for j in range(i,i+k) for z in range(y,y+d))
                out.append((E,event(E)))
    return tuple(out)

def base(x,t):
    return q(x) if t==1 else any(q(y) for y in moves(x,0))

Z={(c,t):base(tuple(4-h for h in c),t) for c in K for t in (0,1)}
T={0:{(c,t):Z[c,t] for c in S for t in (0,1)}}

for j in range(1,18):
    @lru_cache(None)
    def W(B,t):
        vals=[]
        for E,c in options(B,t):
            if c is None: v=W(E,1-t)
            elif j==1: v=Z[c,1-t]
            elif c in Sset: v=T[j-1][c,1-t]
            else:
                d=event(compact(c))
                assert d in Sset
                v=T[j-2][d,1-t]
            vals.append(v)
        return any(vals) if t==0 else all(vals)
    T[j]={(c,t):W(compact(c),t) for c in S for t in (0,1)}
    print(j,sum(T[j].values()),sum(T[j][k]!=T[j-1][k] for k in T[j]),W.cache_info().currsize,
          tuple(T[j][(0,0,0,0),t] for t in (0,1)))
assert sum(T[14].values())==4
assert T[15]==T[16]==T[17] and not any(T[17].values())
print('fixed triple at 17; compact threshold 15')
