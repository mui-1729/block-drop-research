from itertools import product
from random import Random
from fractions import Fraction as F
from verify_four_resource_multiple_of_three import baseline,partition

def crossing_starts(a):
    return [i for i in range(len(a)-2) if i%3 and a[i] and a[i+2]]

def defect(a):
    starts=crossing_starts(a)
    best=[];p=0;prior=[None,None,None]
    for i in starts:
        while p<len(best) and starts[p]+3<=i:
            u=starts[p]%3
            prior[u]=best[p] if prior[u] is None else max(prior[u],best[p]);p+=1
        v=i%3
        best.append(max([0]+[prior[u]+int(u<=v) for u in (1,2) if prior[u] is not None]))
    return max(best,default=0)

def weighted(a,cover=False):
    D=[0]+[-10**9]*len(a)
    for i in range(1,len(a)+1):
        if not cover or not a[i-1]:D[i]=D[i-1]
        if i>=3:
            groups={j//3 for j in range(i-3,i) if a[j]}
            D[i]=max(D[i],D[i-3]+max(1,len(groups)))
    return D[-1]

def supports(w):
    def rec(prefix):
        if len(prefix)==w:
            yield tuple(prefix);return
        yield from rec(prefix+[0])
        if not prefix or not prefix[-1]:yield from rec(prefix+[1])
    return rec([])

def run():
    n=nc=zero=positive=0
    for w in (3,6,9,12,15,18,21):
        count=cover=0
        for a in supports(w):
            mu=defect(a);v=weighted(a)
            assert v==w//3+mu,(a,mu,v);count+=1
            edges=crossing_starts(a)
            good=any(j-i>=3 and i%3<=j%3 for k,i in enumerate(edges) for j in edges[k+1:])
            assert (mu>0)==good,(a,mu,edges)
            if len({i//3 for i,x in enumerate(a) if x})==sum(a):
                assert weighted(a,True)==v,(a,v,weighted(a,True));cover+=1
                zero+=mu==0;positive+=mu>0
        n+=count;nc+=cover
        print('width',w,'defect/geometry',count,'full cover',cover,flush=True)
    print('geometry supports',n,'cover supports',nc,'cover by defect',zero,positive,flush=True)
    rng=Random(20261213);n2=0;n3=0;stats={}
    for w in (9,12,15,18,21):
        pool=[a for a in supports(w) if len({i//3 for i,x in enumerate(a) if x})==sum(a) and 1<=sum(a)<=5]
        for _ in range(25):
            a0=rng.choice(pool);b=sum(a0);h=(b-1).bit_length()
            a=tuple(rng.randint(max(1,h),max(1,h)+1) if v else 0 for v in a0)
            mu=defect(a);K=b-w//3-mu;g=baseline(a)
            assert K-1<=g<K,(a,g,K,mu);n2+=1
            stats[mu]=stats.get(mu,0)+1
        pool=[a for a in supports(w) if defect(a)==0 and sum(a)<=5]
        for _ in range(20):
            a0=rng.choice(pool);a=tuple(rng.randint(1,3) if v else 0 for v in a0)
            assert baseline(a)==partition(a),(a,baseline(a),partition(a));n3+=1
    for p,w in (((1,3,7,9,12),15),((1,3,7,9,13),15),((1,3,7,9,13,15),18),((1,3,7,9,13,15),21)):
        b=len(p);a=tuple(3 if i in p else 0 for i in range(w));K=b-w//3-defect(a);g=baseline(a)
        assert K-1<=g<K,(a,g,K);n2+=1;stats[defect(a)]=stats.get(defect(a),0)+1
        print('multi-pair high-resource example',w,p,'defect',defect(a),'value',g,'floor',K-1,flush=True)
    print('integer floor checks',n2,'by defect',stats,'exact partition checks',n3,flush=True)
    print('total conditions',2*n+nc+n2+n3,flush=True)
if __name__=='__main__':run()
