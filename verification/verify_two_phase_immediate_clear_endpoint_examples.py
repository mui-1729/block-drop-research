"""Check one independent root per endpoint tuple.
Run verify_two_phase_immediate_clear_endpoints.cpp first to produce
endpoints4.txt and endpoints5.txt, then run this script with those paths.
"""
from verify_two_phase_square_multiwidth_examples import win,kids,F
from math import ceil,floor
import sys

def simple(x,u,y,v):
    for j in range(100):
        d=1<<j;lo=ceil(x*d) if u else floor(x*d)+1;hi=floor(y*d) if v else ceil(y*d)-1
        if lo<=hi:return F(max(lo,min(0,hi)),d)
    raise AssertionError

def expected(x,u,y,v):
    if x>y:return (x+y)/2,(((x-y)/2,u^v),),u
    if x<y:return simple(x,u,y,v),(),0
    assert (u==0)==(v==0) # all enumerated equal-center types
    return x,(),int(u==0)

if __name__=='__main__':
    files=sys.argv[1:] or ['endpoints4.txt','endpoints5.txt']
    assert len(files)==2
    c=0
    for n,fn in zip((4,5),files):
        for line in open(fn):
            if line.startswith('n '):continue
            t=line.split();x,u,y,v=F(int(t[0]),65536),int(t[1]),F(int(t[3]),65536),int(t[4]);B=tuple(map(int,t[8:]))
            assert len(B)==n
            q,A,k=expected(x,u,y,v)
            for a,d in A:k^=d
            assert (win(B,1,A,-q,k,0),win(B,1,A,-q,k,1))==(False,True),(B,x,u,y,v)
            c+=2;win.cache_clear();kids.cache_clear()
    assert c==86
    print('one independent witness per endpoint tuple',c,'hand comparisons',flush=True)
