"""Check full clear-free square classification and exact values.
Run python verification/verify_two_phase_square_clear_free_complete.py
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from random import Random
from collections import Counter
from verify_two_phase_one_shot_two_placement import footprints,intersect,put,stable,one,cluster

@lru_cache(None)
def free(B,h):
    if not stable(B):return False
    return all(free(put(B,a),h) for a in footprints(tuple(x.bit_length() for x in B),h))

def classify(B,h):
    assert len(B)==h and h in (4,5) and stable(B)
    t=tuple(x.bit_length() for x in B);fs=footprints(t,h)
    if one(t,h,fs):
        if any(not stable(put(B,a)) for a in fs):return None
        if any(not intersect(a,b) and not stable(put(put(B,a),b)) for a in fs for b in fs):return None
        assert cluster(fs)
        unseen=set(range(len(fs)));z=e=0
        while unseen:
            i=unseen.pop();group={i};todo=[i]
            while todo:
                j=todo.pop()
                for k in list(unseen):
                    if intersect(fs[j],fs[k]):
                        group.add(k);unseen.remove(k);todo.append(k)
            L=any(fs[j][1]<3 for j in group);R=any(fs[j][1]>1 for j in group)
            if L and R:e^=1
            else:z+=1 if L else -1
        return F(z),e
    if h!=5:return None
    vs=[a for a in fs if a[1]==1];hs=[a for a in fs if a[1]==3]
    if any(a[1]==2 for a in fs) or len(hs)!=3 or any(a[-1]!=5 for a in hs) or any(a[3] for a in vs):return None
    E=[a[0] for a in vs]
    if any(b-a==1 for a,b in zip(E,E[1:])):return None
    C=B
    for a in vs:C=put(C,a)
    if not stable(C) or any(not stable(put(C,a)) for a in hs):return None
    m=len(E)
    if m<=1:return -F(1,2**m),0
    if m==2:return (F(-1,4) if E[-1]-E[0]<=2 else F(0)),0
    assert E==[0,2,4]
    return F(1,2),0

@lru_cache(None)
def compare(B,h,q,e,p):
    # Left-winning bit for the no-clear board + (-q) + e*.
    vals=[compare(put(B,a),h,q,e,1-p)
          for a in footprints(tuple(x.bit_length() for x in B),h)
          if a[1]!=(3 if p==0 else 1)]
    if e:vals.append(compare(B,h,q,0,1-p))
    if q.denominator==1:
        if (p==0 and q<0) or (p==1 and q>0):
            vals.append(compare(B,h,q+(1 if p==0 else -1),e,1-p))
    else:
        vals.append(compare(B,h,q+F(1 if p==0 else -1,q.denominator),e,1-p))
    return (any if p==0 else all)(vals)

def check(Bs,h):
    ct=Counter();nonA=Counter()
    for B in Bs:
        if not stable(B):continue
        ct['stable']+=1;pred=classify(B,h)
        assert (pred is not None)==free(B,h),(B,pred)
        if pred is None:continue
        ct['safe']+=1
        q,e=pred
        assert not compare(B,h,q,e,0) and compare(B,h,q,e,1),(B,pred)
        ct['exact comparisons']+=2
        t=tuple(x.bit_length() for x in B)
        if not one(t,h,footprints(t,h)):
            ct['safe non A']+=1;nonA[pred]+=1
    print(h,ct,nonA,flush=True)
    free.cache_clear();compare.cache_clear()
    return ct

if __name__=='__main__':
    assert check(product(range(16),repeat=4),4)=={'stable':41503,'safe':21164,'exact comparisons':42328}
    rng=Random(1729)
    assert check((tuple(rng.randrange(32) for _ in range(5)) for _ in range(100000)),5)=={'stable':42210,'safe':14865,'safe non A':32,'exact comparisons':29730}
    examples=[((8,4,8,4,8),F(-1)),((8,8,0,8,8),F(-1,2)),
              ((0,8,0,8,4),F(-1,4)),((0,8,8,8,0),F(0)),
              ((0,8,0,8,0),F(1,2))]
    for B,q in examples:
        assert classify(B,5)==(q,0) and free(B,5)
        assert not compare(B,5,q,0,0) and compare(B,5,q,0,1)
        print('example',B,q,flush=True)
