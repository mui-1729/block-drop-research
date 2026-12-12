"""Independent cell-set ordinary-play verification of the epoch strength bounds."""
from functools import lru_cache
from random import Random
from verify_two_phase_square_multiwidth_examples import kids

def stable(B):
    n=len(B)
    return not any(v&(v>>1)&(v>>2)&(v>>3) for v in B) and not any(B[i]&B[i+1]&B[i+2]&B[i+3] for i in range(n-3))

@lru_cache(None)
def tag(B):
    n=len(B); f=0 if n==5 else 1; opts=[[],[]];top=[v.bit_length() for v in B]
    for p in range(2):
        for w in (1+p,2+p):
            for i in range(n-w+1):
                a=max(top[i:i+w]);h=4-w
                if a+h>n:continue
                C=B[:i]+tuple(x|(((1<<h)-1)<<a) for x in B[i:i+w])+B[i+w:]
                opts[p].append((True,True) if not stable(C) else tag(C))
    return bool(opts[0] and opts[1] and all(x[0] for row in opts for x in row)),any(x[1] for x in opts[f]) and all(x[1] for x in opts[1-f])

@lru_cache(None)
def win(B,r,m,k,p):
    n=len(B); f=0 if n==5 else 1
    vals=[win(C,j,m,k,1-p) for C,j in kids(B,r,p)]
    if m:vals.append(win(B,r,m-1,k^int(p==f),1-p))
    vals.extend(win(B,r,m,l,1-p) for l in range(k))
    return (any if p==0 else all)(vals)

if __name__=='__main__':
    rng=Random(1729)
    for n in (4,5):
        sets=[[],[]]
        while any(len(s)<4 for s in sets):
            B=tuple(rng.randrange(1<<n) for i in range(n))
            if not stable(B):continue
            e,p=tag(B)
            if not p:continue
            s=sets[int(e)]
            if len(s)<4 and B not in s:s.append(B)
        count=0
        for B in sets[0]+sets[1]:
            for m in (0,2):
                r=(max(15,12+m) if n==4 else max(6,5+m+m//5))+2
                for k in range(4):
                    for p in range(2):
                        assert win(B,r,m,k,p)==(n==5),(B,r,m,k,p)
                        count+=1
        assert count==128
        print(n,'checks',count,'cache',win.cache_info(),'E and P examples',sets,flush=True)
        win.cache_clear();kids.cache_clear();tag.cache_clear()
