from functools import lru_cache

nodes = []
@lru_cache(None)
def node(left, right):
    i = len(nodes)
    nodes.append((left, right))
    return i

def form(left=(), right=()):
    return node(tuple(sorted(set(left))), tuple(sorted(set(right))))

zero = form()
one = form([zero])
star = form([zero], [zero])
A = form([one], [zero])

@lru_cache(None)
def actual(a,b):
    if a>b: return actual(b,a)
    left, right = [], []
    if a>=3: left.append(actual(a-3,b))
    if b>=3: left.append(actual(a,b-3))
    if a>=2:
        s=actual(a-2,a-2)
        left.append(s); right.append(s)
    return form(left,right)

@lru_cache(None)
def le(g,h):
    return not any(le(h,x) for x in nodes[g][0]) and not any(le(x,g) for x in nodes[h][1])

def eq(g,h): return le(g,h) and le(h,g)
def lt(g,h): return le(g,h) and not le(h,g)

@lru_cache(None)
def D(j):
    if j==0: return zero
    return form([D(j-1)], [A])

@lru_cache(None)
def above_one(k):
    if k==0: return form([one])
    return form([one], [above_one(k-1)])

n=0
for b in range(5,301):
    assert eq(actual(5,b),D((b-4)//3)), b
    n+=1
assert eq(D(1),one)
orders=0
for j in range(1,99):
    assert lt(D(j),D(j+1)),j
    orders+=1
bounds=0
for j in range(2,30):
    for k in range(13):
        assert lt(one,D(j)) and lt(D(j),above_one(k)), (j,k)
        bounds+=1
print(f'positions={n}, strict_steps={orders}, infinitesimal_bounds={bounds}, mismatches=0')
