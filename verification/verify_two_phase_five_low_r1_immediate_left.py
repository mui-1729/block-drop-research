"""Independent check for two-phase-five-low-r1-immediate-left-and-sparse.md.
No game tree is used in the proof. Run with Python 3.10+.
"""
from itertools import product
from functools import lru_cache
from collections import Counter

C = [z for z in product(range(3), repeat=5)
     if 0 in z[:4] and 0 in z[1:]]
def masks(z):
    return tuple((1 << v)-1 for v in z)

@lru_cache(None)
def raw(b, L):
    t = tuple(v.bit_length() for v in b)
    a = []
    for k,h,name in ([(1,3,'V')] if L else [(3,1,'H')])+[(2,2,'S')]:
        for i in range(6-k):
            z = max(t[i:i+k])
            if z+h <= 5:
                m = ((1<<h)-1)<<z
                a.append(((name,i),b[:i]+tuple(v|m for v in b[i:i+k])+b[i+k:]))
    return a

@lru_cache(None)
def clear(b):
    d = [0]*5
    for i,v in enumerate(b):
        for j in range(2):
            m = 15<<j
            if v&m == m:
                d[i] |= m
    for i in range(2):
        m = b[i]&b[i+1]&b[i+2]&b[i+3]
        for j in range(i,i+4):
            d[j] |= m
    if not any(d):
        return None
    return tuple((1<<(v&~m).bit_count())-1 for v,m in zip(b,d))

@lru_cache(None)
def W(b,r,L):
    for _,e in raw(b,L):
        j = r
        while j:
            c = clear(e)
            if c is None:
                break
            e = c
            j -= 1
        if W(e,j,not L) == L:
            return L
    return not L

def Q(z):
    A = {i for i,v in enumerate(z,1) if v==2}
    B = {i for i,v in enumerate(z,1) if v>0}
    if not A:
        return bool(B)
    return ((not A&{1,2} or (4 in A or (3 in A and 5 not in A))) and
            (not A&{4,5} or (2 in A or (3 in A and 1 not in A))) and
            (not A&{2,3} or (1 in A or bool(B&{4,5}))) and
            (not A&{3,4} or (5 in A or bool(B&{1,2}))))

def f(z,name,i):
    k,h = {'V':(1,3),'S':(2,2)}[name]
    I = set(range(i,i+k))
    t = max(z[j] for j in I)
    p = [0]*5
    for u in range(2):
        J = set(range(u,u+4))
        if I&J:
            q = max(0,min(h,min(z[j] for j in J-I)-t))
            for j in J:
                p[j] = max(p[j],q)
    Z = {j for j in I if z[j]==t and t+h>=4}
    if not Z and not any(p):
        return None
    return tuple(0 if j in Z else v+h*(j in I)-p[j]
                 for j,v in enumerate(z))

def main():
    counts = Counter()
    sets = Counter()
    sparse = Counter()
    for z in C:
        wins = []
        sw = []
        for (n,i),b in raw(masks(z),True):
            y = f(z,n,i)
            c = clear(b)
            assert y == (None if c is None else tuple(v.bit_count() for v in c))
            if c is None:
                if W(b,1,False):
                    sw.append((n,i))
                continue
            w = max(y)<=2 and Q(y)
            assert w == W(c,0,False)
            key = (n,z[i] if n=='V' else tuple(sorted(z[i:i+2])))
            counts[key,'clear'] += 1
            counts[key,'win'] += w
            if w:
                wins.append((n,i))
        types = ''.join(n for n in 'VS' if any(a==n for a,i in wins))
        sets[types,bool(sw)] += 1
        s = [i for i,v in enumerate(z) if v]
        if len(s)<=2:
            pred = len(s)==2 and (1 in z or s[1]-s[0] in (1,3))
            assert pred == bool(wins)
        sparse[len(s),bool(wins)] += 1
    print(counts)
    print(sets)
    print(sparse)
    print('W states',W.cache_info())

if __name__=='__main__':
    main()
