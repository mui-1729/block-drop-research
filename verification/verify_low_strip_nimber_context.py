"""Exact checks: low strips with arbitrary nimbers and positive integer reserve.
No predicted label or threshold is used by the raw Conway comparison.
"""
from functools import cache
from itertools import product
from random import Random
from verify_low_strip_internal_gap import raw, num, le, add, form, moves, compress, Z

@cache
def nim(m):
    return form([nim(i) for i in range(m)],[nim(i) for i in range(m)])

def matching(w):
    s=j=0
    while j<len(w):
        if w[j:j+2]==(2,2):s+=1;j+=2
        else:j+=1
    return s

def canonical(w):
    return tuple(1 if x==2 and (i==0 or w[i-1]!=2) and (i==len(w)-1 or w[i+1]!=2) else x for i,x in enumerate(w))

@cache
def neutral(w):
    if len(w)>8:return None
    w=canonical(w)
    if all(x==1 for x in w) and len(w)<=2:return 0
    if w.count(2)==2:
        a=w.index(2);b=len(w)-a-2
        if w[a:a+2]==(2,2) and a<=2 and b<=2 and (a,b)!=(2,2):return 1
    if w.count(2)==4:
        a=w.index(2);b=len(w)-a-6
        if 0<=a<=1 and 0<=b<=1 and w[a:a+6]==(2,2,1,1,2,2):return 0
    return None

def component(w):
    if len(w)>18:return 'A'
    t=neutral(w)
    if t is not None:return 's' if t else '0'
    bits=set()
    for i in range(len(w)-1):
        if w[i:i+2]==(2,2):
            a,b=neutral(w[:i]),neutral(w[i+2:])
            if a is not None and b is not None:bits.add(a^b)
    return {frozenset():'A',frozenset((0,)):'F',frozenset((1,)):'B',frozenset((0,1)):'C'}[frozenset(bits)]

def op(a,b):
    if a=='0':return b
    if b=='0':return a
    if a=='A' or b=='A':return 'A'
    if a==b=='s':return '0'
    if a=='s':return {'B':'F','F':'B','C':'C'}[b]
    if b=='s':return op(b,a)
    return 'A'

def low_label(w):
    ans='0';i=0
    for j in range(len(w)+1):
        if j==len(w) or w[j]==0:
            ans=op(ans,component(w[i:j]));i=j+1
    return ans

def canon_label(t,m):
    if t=='0':return ('N',m)
    if t=='s':return ('N',m^1)
    if t=='B':return ('B',m)
    if t=='F':return ('B',m^1)
    if t=='C':return ('C',m>>1)
    return ('A',0)

def comp_label(x,y):
    a,i=x;b,j=y
    if a!='N' and b!='N':return ('A',0)
    if b=='N' and a!='N':return comp_label(y,x)
    if b=='N':return ('N',i^j)
    if b=='B':return ('B',i^j)
    if b=='C':return ('C',(i>>1)^j)
    return ('A',0)

def label_out(t):
    a,i=t
    if a=='N':return 'P' if i==0 else 'N'
    if a=='B':return 'N' if i==1 else 'R'
    if a=='C':return 'N' if i==0 else 'R'
    return 'R'

def raw_out(g,k,m):
    g=add(g,nim(m));x=num(-k)
    return not le(g,x),le(x,g)

def outcome(ab):return {(True,True):'L',(True,False):'N',(False,True):'P',(False,False):'R'}[ab]

@cache
def thresholds(w,m):
    # Saturate the nimber argument by the S-matching bound, not by its integer size.
    cap=matching(w)+1
    if m>cap:return thresholds(w,cap)
    prior=[thresholds(w,j) for j in range(m)]
    b=max([0]+[a for a,_ in prior]+[thresholds(z,m)[0] for z in moves(w,1)])
    a=min([b+1]+[b0 for _,b0 in prior]+[thresholds(z,m)[1] for z in moves(w,0)])
    return a,b

def check(w,ms):
    g=raw(w);t=low_label(w);v,q=compress(w);s=matching(v)
    for m in ms:
        assert outcome(raw_out(g,0,m))==label_out(canon_label(t,m)),(w,m,t,'zero')
        a,b=thresholds(v,m)
        for k in set((q+a-1,q+a,q+b-1,q+b)):
            assert raw_out(g,k,m)==(k>=q+a,k>=q+b),(w,m,k,a,b,q)
        if m>s:assert a<=b,(w,m,'shifted nimber cap')
    return len(ms)

def main():
    c=0
    for n in range(7):
        for w in product((0,1,2),repeat=n):c+=check(w,range(7))
    print('all 0/1/2 vectors through width 6, nimber 0..6, each with zero-context and threshold boundaries:',c,flush=True)
    c=0
    for n in range(7,10):
        for w in product((1,2),repeat=n):c+=check(w,(0,1,2,3,matching(w)+1,matching(w)+2))
    print('all positive words width 7..9, six nimber contexts each:',c,flush=True)
    rng=Random(1729);c=0
    for _ in range(100):
        w=tuple(rng.choices((0,1,2),weights=(3,3,4),k=rng.randint(8,18)))
        c+=check(w,(0,1,2,3,matching(w)+1,matching(w)+3))
    print('random words width 8..18, six nimber contexts each:',c,flush=True)
    reps={'0':(1,),'s':(2,2),'B':(2,2,1,2,2),'F':(2,2,2),'C':(2,2,2,2),'A':(1,1,1)}
    c=0
    for t,u,m,j in product(reps,reps,range(4),range(4)):
        x=canon_label(t,m);y=canon_label(u,j)
        g=add(raw(reps[t]),raw(reps[u]));h=m^j
        assert label_out(comp_label(x,y))==outcome(raw_out(g,0,h)),(t,u,m,j)
        c+=1
    print('all six representatives and nimber 0..3 pair compositions:',c,flush=True)
    # The finite symbolic signatures are distinguished by pure nimber contexts.
    ls={canon_label(t,m) for t,m in product(reps,range(8))}
    signatures={tuple(label_out(comp_label(l,('N',m))) for m in range(8)) for l in ls}
    assert len(ls)==len(signatures)==21,(len(ls),len(signatures))
    print('distinct mixed-context labels for nimbers 0..7:',len(ls),flush=True)
    # Large nimber cap: arithmetic only, no huge nimber construction.
    for w in ((2,)*10,(1,2,2,1,1,2,2,1),(2,2,0,2,2,2,0,1,1,1)):
        assert thresholds(w,10**100)==thresholds(w,matching(w)+1)
    print('large symbolic nimber saturation: 3 cases',flush=True)
if __name__=='__main__':main()
