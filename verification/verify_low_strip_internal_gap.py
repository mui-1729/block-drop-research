"""Independent raw short-game comparison and compressed integer-context tests.
Run: python verification/verify_low_strip_internal_gap.py
"""
from functools import cache
from itertools import product
from random import Random

nodes=[]; ids={}
def form(L=(), R=()):
    key=(tuple(sorted(set(L))),tuple(sorted(set(R))))
    if key not in ids:
        ids[key]=len(nodes); nodes.append(key)
    return ids[key]
Z=form(); STAR=form([Z],[Z])
@cache
def num(n):
    if n==0: return Z
    return form([num(n-1)],[]) if n>0 else form([],[num(n+1)])
@cache
def le(a,b):
    return not any(le(b,c) for c in nodes[a][0]) and not any(le(c,a) for c in nodes[b][1])
def eq(a,b): return le(a,b) and le(b,a)
@cache
def add(a,b):
    if a==Z:return b
    if b==Z:return a
    if a>b:return add(b,a)
    return form(*[[add(x,b) for x in nodes[a][p]]+[add(a,y) for y in nodes[b][p]] for p in (0,1)])
@cache
def moves(w,p):
    out=set()
    for i in range(len(w)-1):
        if w[i:i+2]==(2,2):out.add(w[:i]+(0,0)+w[i+2:])
    if p:
        for i in range(len(w)-2):
            m=min(w[i:i+3])
            if m:out.add(w[:i]+(m-1,)*3+w[i+3:])
    return out
@cache
def raw(w):
    # Decompose only at actual zero columns; no 1-run compression.
    if 0 in w:
        i=w.index(0); return add(raw(w[:i]),raw(w[i+1:]))
    return form(*([raw(v) for v in moves(w,p)] for p in (0,1)))

def compress(w):
    """Return (core, Q) with exact value raw(core)-Q, not a win label."""
    parts=[];q=0
    for s in ''.join(map(str,w)).split('0'):
        if not s:continue
        s=''.join('1' if c=='2' and (i==0 or s[i-1]!='2') and (i==len(s)-1 or s[i+1]!='2') else c for i,c in enumerate(s))
        if '2' not in s:q+=len(s)//3;continue
        runs=[];i=0
        while i<len(s):
            j=i+1
            while j<len(s) and s[j]==s[i]:j+=1
            n=j-i
            if s[i]=='1':
                target=n%3 if i==0 or j==len(s) else 1 if n==1 else 2+(n-2)%3
                q+=(n-target)//3;n=target
            runs.append(s[i]*n);i=j
        parts.append(''.join(runs))
    return tuple(map(int,'0'.join(parts))),q

@cache
def threshold(w,e=0):
    """Return least nonnegative added integer for Left to win (L/R start)."""
    if e:
        a0,b0=threshold(w,0)
        b=max([a0]+[threshold(z,1)[0] for z in moves(w,1)])
        a=min([b+1,b0]+[threshold(z,1)[1] for z in moves(w,0)])
    else:
        b=max([0]+[threshold(z,0)[0] for z in moves(w,1)])
        a=min([b+1]+[threshold(z,0)[1] for z in moves(w,0)])
    return a,b

def profile_out(g,k,e):
    if e:g=add(g,STAR)
    x=num(-k)
    return not le(g,x),le(x,g)

def check_compress(w):
    v,q=compress(w)
    b=sum(c==2 and ((i>0 and w[i-1]==2) or (i+1<len(w) and w[i+1]==2)) for i,c in enumerate(w))
    assert sum(c!=0 for c in v)<=3*b and sum(c==2 for c in v)==b,(w,v,b)
    assert eq(raw(w),add(raw(v),num(-q))),(w,v,q)
    return v,q

def main():
    c=0
    for n in range(9):
        for w in product((1,2),repeat=n):
            assert eq(raw((1,1,1)+w),add(raw(w),num(-1)))
            assert eq(raw(w+(1,1,1)),add(raw(w),num(-1)))
            c+=2
    print('terminal triple identities rerun:',c,flush=True)
    words=[w for n in range(1,6) for w in product((1,2),repeat=n) if w[-1]==2]
    c=0
    for g in range(2,8):
        for u in words:
            for rev in words:
                v=rev[::-1]
                x=raw(u+(1,)*g+v);y=raw(u+(1,)*(g+3)+v)
                assert eq(y,add(x,num(-1))),(u,g,v)
                c+=1
    print('internal gap exact identities:',c,flush=True)
    assert not eq(raw((2,2,1,1,1,1,2,2)),add(raw((2,2,1,2,2)),num(-1)))
    print('gap-one counterexample:',1,flush=True)
    c=0
    for n in range(8):
        for w in product((0,1,2),repeat=n):check_compress(w);c+=1
    print('all compression identities width 0..7:',c,flush=True)
    rng=Random(1729); c=0
    for _ in range(240):
        w=tuple(rng.choices((0,1,2),weights=(1,5,2),k=rng.randint(8,22)))
        check_compress(w);c+=1
    print('random compression identities width 8..22:',c,flush=True)
    c=0
    for n in range(7):
        for w in product((0,1,2),repeat=n):
            v,q=compress(w);g=raw(w)
            for e in (0,1):
                a,b=threshold(v,e)
                for k in range(-1,7):
                    assert profile_out(g,k,e)==(k>=q+a,k>=q+b),(w,k,e,a,b,q)
                    c+=1
    print('integer/star context direct Conway comparisons:',c,flush=True)
    c=0
    for _ in range(180):
        w=tuple(rng.choices((0,1,2),weights=(2,4,3),k=rng.randint(7,20)))
        v,q=compress(w);g=raw(w)
        for e in (0,1):
            a,b=threshold(v,e)
            for k in sorted(set((q+a-1,q+a,q+b-1,q+b))):
                assert profile_out(g,k,e)==(k>=q+a,k>=q+b),(w,k,e)
                c+=1
        threshold.cache_clear();moves.cache_clear()
    print('random integer/star boundary comparisons:',c,flush=True)
    A=(1,2,2,2,2,2,2,2,1);B=(1,2,2,2,1,2,2,2,2);C=(2,2,2)
    assert threshold(A)+threshold(A,1)==threshold(B)+threshold(B,1)==(1,2,1,2)
    assert profile_out(raw(A+(0,)+C),2,1)==(True,True)
    assert profile_out(raw(B+(0,)+C),2,1)==(True,False)
    print('four-threshold noncongruence witness: L vs N at +2+star',flush=True)

if __name__=='__main__':main()
