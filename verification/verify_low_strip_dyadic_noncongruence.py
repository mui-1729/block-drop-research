"""A full numeric+nimber profile collision, plus explicitly finite conjecture checks."""
from itertools import product
from verify_low_strip_dyadic_profile import *

def main():
    x=tuple(map(int,'122222221'));y=tuple(map(int,'122212222'));z=(2,2,2)
    expected=(F(-1),False,F(-1),False)
    c=d=0
    cap=max(matching(x),matching(y))+1
    for w in (x,y):
        for m in range(cap+1):
            h=add(raw(w),nim(m))
            p=abstract_profile(h)
            assert p==exact_profile(w,m)==expected,(w,m,p)
            d+=check_profile(h,p);c+=1
    print('full numeric-nimber profile collision: raw profiles',c,'direct numeric comparisons',d,'cap',cap,flush=True)
    # The saturation theorem extends the preceding equal profiles to every nimber.
    a=add(raw(x+(0,)+z),nim(1));b=add(raw(y+(0,)+z),nim(1))
    q=dyad(F(-2))
    assert (le(q,a),le(a,q))==(True,False)
    assert (le(q,b),le(b,q))==(False,False)
    print('adding 222 then +2+star distinguishes L from N',flush=True)
    # These are finite checks of additional open conjectures, not general proofs.
    cnt=0;bad=[];nonint=[]
    for n in range(13):
        for w in product((1,2),repeat=n):
            ref=exact_profile(w,2)
            for m in range(matching(w)+2):
                p=exact_profile(w,m);cnt+=1
                if p[0].denominator!=1 or p[2].denominator!=1:nonint.append((w,m,p))
                if m>=2 and p!=ref:bad.append((w,m,p,ref))
    print('exploratory exact-profile recurrence: positive words width 0..12, profile count',cnt,flush=True)
    print('noninteger endpoints:',len(nonint),'m>=2 differing from m=2:',len(bad),flush=True)
    if nonint:print('first noninteger endpoint:',nonint[0],flush=True)
    if bad:print('first failure of m=2 saturation:',bad[0],flush=True)
if __name__=='__main__':main()
