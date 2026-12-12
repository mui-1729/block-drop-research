"""Independent Conway comparisons for multi-direction fixed-right resource grids."""
from functools import cache
from fractions import Fraction
from itertools import product
from random import Random
from verify_concentrated_escape import form,num,le,eq,ladder

def check_ladders():
    c=0
    for R in (Fraction(-3,2),Fraction(0),Fraction(5,4)):
        for d,e,x,y in product(range(6),range(6),range(1,6),range(1,6)):
            a=ladder(R,d,num(R+Fraction(x,4)))
            b=ladder(R,e,num(R+Fraction(y,4)))
            ge=(x>=y) if d==e else False if d>e else (e-d>=2 or x>y)
            assert le(b,a)==ge,(R,d,e,x,y)
            c+=1
        le.cache_clear();ladder.cache_clear()
    print('ladder comparisons:',c,flush=True)

def check_grid(R,weights,offsets,max_p):
    m=len(weights)
    def boundary(i,p):
        # Each other coordinate increases the positive dyadic boundary strictly.
        z=offsets[i]+sum(weights[i][j]*p[j] for j in range(m) if j!=i)
        z+=Fraction(1,16)*sum(p[j]*p[k] for j in range(m) for k in range(j+1,m) if j!=i and k!=i)
        return R+z
    @cache
    def raw(p):
        if 0 in p:
            i=p.index(0);return num(boundary(i,p))
        opts=[]
        for i in range(m):
            t=list(p);t[i]-=1;opts.append(raw(tuple(t)))
        return form(opts,[num(R)])
    c=0
    for p in product(range(1,max_p+1),repeat=m):
        params=[boundary(i,p) for i in range(m)]
        candidates=[ladder(R,p[i]-1,num(params[i])) for i in range(m)]
        expected=form(candidates,[num(R)])
        actual=raw(p)
        assert eq(actual,expected),(R,p,'full')
        d=min(p);x=max(params[i] for i in range(m) if p[i]==d)
        reduced=[ladder(R,d-1,num(x))]
        nexts=[params[i] for i in range(m) if p[i]==d+1]
        if nexts and max(nexts)>=x:reduced.append(ladder(R,d,num(max(nexts))))
        assert eq(actual,form(reduced,[num(R)])),(R,p,'reduced')
        # For each maximal direct candidate the corresponding first move equals it.
        for i,v in enumerate(candidates):
            if not any(le(v,h) and not le(h,v) for h in candidates):
                t=list(p);t[i]-=1
                assert eq(raw(tuple(t)),v),(R,p,i,'maximal')
        c+=1
    return c

def main():
    check_ladders();rng=Random(1729);c=0
    for m in range(2,6):
        for trial in range(4):
            R=Fraction(rng.randint(-5,5),4)
            weights=[[Fraction(rng.randint(1,7),4) for j in range(m)] for i in range(m)]
            offsets=[Fraction(rng.randint(1,9),4) for i in range(m)]
            c+=check_grid(R,weights,offsets,4 if m<=3 else 3)
            le.cache_clear();ladder.cache_clear();num.cache_clear()
        print('resource grids through dimension',m,':',c,flush=True)
    print('all multidirectional grids:',c,flush=True)
if __name__=='__main__':main()
