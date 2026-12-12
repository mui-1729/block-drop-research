"""Check the extension of the uniform compact negative families."""
from verify_two_phase_four_low_compact_induction import *

C2=sym('0103 0310 0332 2330')
P2=sym('0332 2330')
P2pos=sym('0121 1021 0222 2022 3302')
P2all=P2|P2pos
baseQ=Q|sym('1013')
baseP=Pall|Ppos

def select(z,d):
    for s,m in d.items():
        y=word(s)
        if z==y: return m
        if z==y[::-1]: return reflect(m)
    raise AssertionError(z)

def cert2(r):
    cnt=0
    for z in C2:
        n=select(z,{'0103':'S1','0310':'S3','0332':'H1','2330':'H2'})
        b,j=step(dict(moves(mask(z),False))[n],r)
        if j<r:
            assert tuple(v.bit_count() for v in b) in Pall
            assert not W(b,j,True)
            cnt+=1
        else:
            for _,e in moves(b,True):
                c,k=step(e,r)
                assert k<r and tuple(v.bit_count() for v in c) in baseQ
                assert not W(c,k,False)
                cnt+=1
    for z in P2all:
        for m,e in moves(mask(z),True):
            b,j=step(e,r)
            if j<r:
                assert tuple(v.bit_count() for v in b) in baseQ|C2
                assert not W(b,j,False)
                cnt+=1
                continue
            n=select(z,{'0121':'H1','1021':'H2'})
            c,k=step(dict(moves(b,False))[n],r)
            if k<r:
                assert tuple(v.bit_count() for v in c) in Pall
                assert not W(c,k,True)
            else:
                assert not moves(c,True)
            cnt+=1
    for z in sym('3302'):
        if r==1:
            for _,e in moves(mask(z),False):
                b,j=step(e,r)
                assert j==0 and W(b,0,True)
                cnt+=1
        else:
            m=select(z,{'3302':'S3'})
            b,j=step(dict(moves(mask(z),False))[m],r)
            assert j==r-1 and tuple(v.bit_count() for v in b) in Ppos
            assert not W(b,j,True)
            cnt+=1
    return cnt

if __name__=='__main__':
    print('certificate new',[(r,cert2(r)) for r in (1,2,3)])
    n=0
    for r in range(18):
        for z in C2:
            assert not W(mask(z),r,False)
            n+=1
        for z in P2all:
            assert W(mask(z),r,True)==(r==0 and z in P2pos)
            n+=1
        for z in sym('3302'):
            assert W(mask(z),r,False)==(r==1)
            n+=1
    print('direct',n)
    print('bits',len(baseQ|C2|sym('3302')),len(baseP|P2all))
    for z in sym('1202'):
        for r in range(1,18):
            assert W(mask(z),r,True)==W(mask(word('2003')),r-1,False)
    for r in range(18):
        assert not W(mask(word('2003')),r,False)
    print('1202 equality 34 cases; Q2003 finite observation 18 cases')
