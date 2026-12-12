from arbitrary_tail import engine
from itertools import product
from collections import Counter
from fractions import Fraction
from shared_numeric import S

canon,_,_,_,E=engine(4)
roots={canon(w) for w in product(range(16),repeat=4)}
sig=Counter(tuple(E(w,m) for m in range(3)) for w in roots)
assert len(roots)==32896
assert len(sig)==24
assert len({p for s in sig for p in s})==31
ends={Fraction(v,S) for s in sig for p in s for v in (p[0],p[2])}
assert ends=={Fraction(v) for v in ('-1','-1/2','-1/4','0','1','2')}
print('joint signatures',len(sig))
print('individual profiles',len({p for s in sig for p in s}))
print('largest denominator',max(v.denominator for v in ends))
print('endpoints',sorted(map(str,ends)))
