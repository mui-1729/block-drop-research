from verify_decorated_switch_algebra import C,TS,KEYS,cold,toggle,edge
import random
@C(None)
def compact_edge(p,d,e,n):
    i0=max(i for i,b in enumerate(p) if b)
    def fails(p1,d1,e1,n1):
        if not any(p1):return cold(n1,d1,e1) in ('<','=')
        return compact_edge(p1,d1,e1^(sum(d1)%2),tuple(-a for a in n1))
    for i in range(i0,len(TS)):
        for b in ((d[i],) if p[i] else (0,1) if d[i] else ()):
            p1,d1,e1=toggle(p,d,e,i,b)
            if fails(p1,d1,e1,n):return False
    chosen={}
    for j,((t,b,k),a) in enumerate(zip(KEYS,n)):
        if a>0 and t>=TS[i0]:chosen[t,b]=j
    for (t,b),j in chosen.items():
        n1=list(n);n1[j]-=1
        p1,d1,e1=toggle(p,d,e,TS.index(t),b)
        if fails(p1,d1,e1,tuple(n1)):return False
    return True
if __name__=='__main__':
    rng=random.Random(271828);cnt=0
    for trial in range(1500):
        p=tuple(rng.randrange(2) for _ in TS)
        if not any(p):continue
        d=tuple(rng.randrange(2) for _ in TS);n=[0]*len(KEYS)
        for j in rng.sample(range(len(KEYS)),rng.randrange(0,6)):
            n[j]=rng.choice((-2,-1,1,2))
        n=tuple(n)
        for e in (0,1):
            assert edge(p,d,e,n)==compact_edge(p,d,e,n),(p,d,e,n)
            cnt+=1
    print('full versus dominated-move coefficient recursion:',cnt)
    print('original cache:',edge.cache_info(),'compact cache:',compact_edge.cache_info())
