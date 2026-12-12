"""Numeric envelope transfer across shared-clear epochs, exact Fractions.
All normal-play options (not just alternating paths) are considered.
"""
from functools import cache
from itertools import product
from fractions import Fraction as F
from verify_low_strip_dyadic_profile import combine, check_profile, abstract_profile, nim
from verify_low_strip_internal_gap import form, add, le, nodes
import argparse

class Model:
    def __init__(self,n,M):
        self.n=n; self.M=M
        self.stable=tuple(c for c in product(range(min(n,3)+1),repeat=n) if not any(all(c[i:i+4]) for i in range(n-3)))
        self.stable=tuple(c for c in self.stable if c<=c[::-1])
        self.idx={c:i for i,c in enumerate(self.stable)}
        self.zero=cache(self.zero_impl);self.edges=cache(self.edges_impl)
    def pack(self,c):return tuple((1<<x)-1 for x in c)
    def mirror(self,x):return min(x,x[::-1])
    def clear(self,B):
        n=self.n;deleted=[0]*n
        for i,c in enumerate(B):
            m=c&(c>>1)&(c>>2)&(c>>3);deleted[i]|=m|(m<<1)|(m<<2)|(m<<3)
        for i in range(n-3):
            m=B[i]&B[i+1]&B[i+2]&B[i+3]
            for j in range(i,i+4):deleted[j]|=m
        if not any(deleted):return None
        return tuple((b&~d).bit_count() for b,d in zip(B,deleted))
    def edges_impl(self,B):
        n=self.n;h=tuple(c.bit_length() for c in B);L=set();R=set()
        def put(kind,i,span,height):
            top=max(h[i:i+span]);
            if top+height>n:return
            m=((1<<height)-1)<<top
            C=B[:i]+tuple(x|m for x in B[i:i+span])+B[i+span:]
            c=self.clear(C)
            if c is None:e=(0,self.mirror(C),None)
            else:
                d=self.clear(self.pack(c));e=(1,self.mirror(c),None if d is None else self.mirror(d))
            if kind!='H':L.add(e)
            if kind!='V':R.add(e)
        for i in range(n):put('V',i,1,3)
        for i in range(n-1):put('S',i,2,2)
        for i in range(n-2):put('H',i,3,1)
        return L,R
    def zero_impl(self,x,m):
        n=self.n;L=set();R=set()
        for i in range(n):
            if x[i]>=3:L.add(self.mirror(x[:i]+(x[i]-3,)+x[i+1:]))
        for i in range(n-1):
            h=min(x[i:i+2]);
            if h>=2:
                z=self.mirror(x[:i]+(h-2,)*2+x[i+2:]);L.add(z);R.add(z)
        for i in range(n-2):
            h=min(x[i:i+3]);
            if h:R.add(self.mirror(x[:i]+(h-1,)*3+x[i+3:]))
        small=[self.zero(x,j) for j in range(m)]
        return combine([self.zero(z,m) for z in L]+small,[self.zero(z,m) for z in R]+small)
    def layer(self,r,prev=None,older=None):
        n=self.n; numeric_at_cap=0; witnesses=[]
        def boundary(c,m,remaining):
            if remaining==0:return self.zero(self.mirror(tuple(n-x for x in c)),m)
            table=prev if remaining==r-1 else older
            return table[self.idx[c]][m]
        @cache
        def evaluate(B,m):
            nonlocal numeric_at_cap
            L,R=self.edges(B)
            def child(e):
                kind,c,d=e
                if kind==0:return evaluate(c,m)
                if r>=2 and d is not None:return boundary(d,m,r-2)
                return boundary(c,m,r-1)
            small=[evaluate(B,j) for j in range(m)]
            result=combine([child(e) for e in L]+small,[child(e) for e in R]+small)
            if m==self.M and result[0]==result[2] and result[1] and result[3]:
                numeric_at_cap+=1; witnesses.append((B,result[0]))
            return result
        W=tuple(tuple(evaluate(self.pack(c),m) for m in range(self.M+1)) for c in self.stable)
        stats=evaluate.cache_info().currsize
        evaluate.cache_clear()
        self.last_numeric_witnesses=tuple(witnesses)
        return W,stats,numeric_at_cap
    def run(self,max_r):
        seen={};prev=older=None;empty=self.idx[(0,)*self.n]
        for r in range(1,max_r+1):
            W,stats,numeric_at_cap=self.layer(r,prev,older)
            max_den=max(max(p[0].denominator,p[2].denominator) for row in W for p in row)
            print('n',self.n,'M',self.M,'r',r,'states',stats,'maxden',max_den,'numeric_at_cap',numeric_at_cap,'empty_m0_m1_m2_cap',tuple(W[empty][m] for m in sorted(set((0,min(1,self.M),min(2,self.M),self.M)))),flush=True)
            if r>=2:
                pair=(W,prev)
                if pair in seen:
                    print('REPEATED PAIR: r',r,'previous',seen[pair],'period',r-seen[pair],flush=True)
                    return
                seen[pair]=r
            older,prev=prev,W
        print('no repeat in tested layers',max_r,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('n',type=int);p.add_argument('M',type=int);p.add_argument('r',type=int);a=p.parse_args();Model(a.n,a.M).run(a.r)
