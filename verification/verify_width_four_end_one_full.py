from functools import lru_cache
from itertools import product
from math import inf
@lru_cache(None)
def cost(x,right):
    vals=[]
    for w in ((2,3) if right else (1,2)):
        for i in range(len(x)-w+1):
            h=min(x[i:i+w])-(4-w)
            if h>=0:
                vals.append(cost(x[:i]+(h,)*w+x[i+w:],not right)+(not right and w==2))
    return (max(vals,default=0) if right else min(vals,default=inf))
if __name__=='__main__':
    for a,b,c in product(range(1,31),repeat=3):
        expected=cost((a,b,c),True) if min(a,b,c)>=4 else inf
        assert cost((1,a,b,c),True)==expected,(a,b,c)
    print('PASS: 27000 triples')
