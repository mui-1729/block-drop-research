"""Verify linear right-only longest-play DP and bank strategy bounds.
Requires verify_low_strip_internal_gap.py (independent raw game builder).
"""
from functools import cache
from itertools import product
from random import Random
from verify_low_strip_internal_gap import moves, raw, num, le, profile_out, nodes, add, threshold

@cache
def right_only(w):
    return max((1+right_only(v) for v in moves(w,1)),default=0)

def max_right(w):
    """Max over disjoint S pairs; score retained H packs and 222 conversions."""
    n=len(w);dp=[{} for _ in range(n+1)];dp[0][0,0]=0
    def put(i,a,b,s):dp[i][a,b]=max(dp[i].get((a,b),-1),s)
    for i,c in enumerate(w):
        for (a,b),s in dp[i].items():
            if c==0:put(i+1,0,0,s)
            elif c==1:put(i+1,(a+1)%3,0,s+(a==2))
            else:put(i+1,(a+1)%3,(b+1)%3,s+(a==2)+(b==2))
            if i+1<n and w[i:i+2]==(2,2):put(i+2,0,0,s+1)
    return max(dp[n].values())

def bank_bound(w):
    # An isolated 2 may be relabelled 1 without changing moves.
    w=tuple(1 if x==2 and (i==0 or w[i-1]!=2) and (i+1==len(w) or w[i+1]!=2) else x for i,x in enumerate(w))
    p=q=0;i=0
    while i<len(w):
        j=i+1
        while j<len(w) and w[j]==w[i]:j+=1
        if w[i]==2:p+=(j-i)//3
        if w[i]==1:q+=(j-i)//3
        i=j
    return q+p//3,q+(p+2)//3

def check(w):
    m=max_right(w);assert m==right_only(w),(w,m,right_only(w))
    g=raw(w);assert le(num(-m),g),(w,m)
    a,b=bank_bound(w)
    for e in (0,1):
        # If cutoff is zero, k=-1 is also valid by G<1, but not a bank claim.
        if a:assert not profile_out(g,a-1,e)[0],(w,a,e,'left')
        if b:assert not profile_out(g,b-1,e)[1],(w,b,e,'right')
        assert profile_out(g,m+1,e)==(True,True),(w,m,e,'upper')
    return 1

def main():
    c=0
    for n in range(9):
        for w in product((0,1,2),repeat=n):c+=check(w)
        right_only.cache_clear();moves.cache_clear()
    print('all vectors width 0..8: longest Right-only and bank/lower/upper bounds:',c,flush=True)
    c=0
    for n in range(9,13):
        for w in product((1,2),repeat=n):c+=check(w)
        right_only.cache_clear();moves.cache_clear()
    print('all connected words width 9..12: same conditions:',c,flush=True)
    rng=Random(946);c=0
    for _ in range(220):
        w=tuple(rng.choices((0,1,2),weights=(2,3,4),k=rng.randint(9,22)))
        c+=check(w);right_only.cache_clear();moves.cache_clear()
    print('random width 9..22: same conditions:',c,flush=True)
    for n in range(10001):
        # For large n do not construct a game tree; check the independent pure-2 DP formula on selected lengths.
        if n<=100 or n in (999,1000,10000):assert max_right((2,)*n)==2*n//3
    print('pure-2 linear DP vs arithmetic: 104 lengths (up to 10000)',flush=True)
if __name__=='__main__':main()
