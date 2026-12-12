"""Independent legal-move recursion and finite checks of local induction rules.
The proof uses geometry and strong induction, not the computed win bits.
Run: python verification/verify_two_phase_four_low_compact_induction.py
"""
from functools import lru_cache
from itertools import product

@lru_cache(None)
def moves(b,L):
    out=[]
    for k,h,s in ([(1,3,'V')] if L else [(3,1,'H')])+[(2,2,'S')]:
        for i in range(5-k):
            t=max(v.bit_length() for v in b[i:i+k])
            if t+h<=4:
                m=((1<<h)-1)<<t
                out.append((s+str(i+1),b[:i]+tuple(v|m for v in b[i:i+k])+b[i+k:]))
    return out

@lru_cache(None)
def clear(b):
    d=[15 if v==15 else 0 for v in b]
    m=b[0]&b[1]&b[2]&b[3]
    d=[v|m for v in d]
    return tuple((1<<(v&~m).bit_count())-1 for v,m in zip(b,d)) if any(d) else None

def step(e,r):
    j=r
    while j and (c:=clear(e)) is not None:
        e=c
        j-=1
    return e,j

@lru_cache(None)
def W(b,r,L):
    for _,e in moves(b,L):
        f,j=step(e,r)
        if W(f,j,not L)==L:
            return L
    return not L

def mask(z): return tuple((1<<v)-1 for v in z)
def word(s): return tuple(map(int,s))
def sym(ss): return {y for s in ss.split() for y in (word(s),word(s)[::-1])}

zs=[z for z in product(range(4),repeat=4) if 0 in z]
Qlow={z for z in zs if max(z)==2 or (max(z)==1 and sum(z) in (1,3))}
Qhigh=sym('1030 0013 1003 0303 2030 3201 3210')
Pall=sym('1002 1012 2012 1303 1013 0323 2303')
Ppos=sym('2201 2210')
Q=Qlow|Qhigh

def reflect(m):
    return m[0]+str({'V':5,'S':4,'H':3}[m[0]]-int(m[1]))

def qchoice(z,r):
    if max(z)==2:
        if z in sym('2110'):
            return 'S2'
        for j,n in [(0,'H2'),(3,'H1')]:
            w=z[1:] if j==0 else z[:3]
            if max(w)==2 and (z[j]!=0 or 0 in w):
                return n
        raise AssertionError(z)
    choices={'0001':'S1','0010':'S1','0111':'H2','1011':'S1',
             '1030':'S1','0013':'S2','1003':'S1','0303':'H1','2030':'H2',
             '3201':'S3' if r==1 else 'H2','3210':'S2' if r==1 else 'H2'}
    for s,m in choices.items():
        y=word(s)
        if z==y: return m
        if z==y[::-1]: return reflect(m)
    raise AssertionError(z)

def preply(z,m):
    choices={'1002':{'V2':'H1','V3':'H1','S1':'H2'},
             '1012':{'S1':'H2','S2':'H2'},
             '1013':{'S1':'H1','S2':'H1'}}
    for s,d in choices.items():
        y=word(s)
        if z==y: return d[m]
        if z==y[::-1]: return reflect(d[reflect(m)])
    raise AssertionError((z,m))

def chk(b,r,L):
    z=tuple(v.bit_count() for v in b)
    assert b==mask(z)
    if r==0:
        assert not W(b,0,L),(z,L)
    elif L:
        assert z in Pall|Ppos,(z,r,L)
    else:
        assert z in Q,(z,r,L)

def cert(r):
    count=0
    for z in Q:
        b=mask(z)
        e=dict(moves(b,False))[qchoice(z,r)]
        f,j=step(e,r)
        if j<r:
            chk(f,j,True)
            count+=1
            continue
        for _,g in moves(f,True):
            h,k=step(g,r)
            assert k<r,(z,g)
            chk(h,k,False)
            count+=1
    for z in Pall|Ppos:
        b=mask(z)
        for m,e in moves(b,True):
            f,j=step(e,r)
            if j<r:
                chk(f,j,False)
                count+=1
                continue
            g=dict(moves(f,False))[preply(z,m)]
            h,k=step(g,r)
            if k<r:
                chk(h,k,True)
            else:
                assert not moves(h,True),(z,m,h)
            count+=1
    return count

if __name__=='__main__':
    print('families',len(Qlow),len(Qhigh),len(Pall),len(Ppos))
    assert all(not W(mask(z),0,False) for z in Q)
    assert all(not W(mask(z),0,True) for z in Pall)
    print('certificate',[(r,cert(r)) for r in (1,2,3)])
    n=0
    for r in range(18):
        for z in Q:
            assert not W(mask(z),r,False),(z,r)
            n+=1
        for z in Pall|(Ppos if r else set()):
            assert not W(mask(z),r,True),(z,r)
            n+=1
    print('independent direct',n)
    for z in sym('1013'):
        assert not W(mask(z),0,False)
        for r in range(1,18):
            m='H1' if z==word('1013') else 'H2'
            b,j=step(dict(moves(mask(z),False))[m],r)
            assert j==r-1 and tuple(v.bit_count() for v in b) in Pall
            assert not W(mask(z),r,False)
    print('1013 and reflection: 36 additional right-turn checks, 34 transition checks')
