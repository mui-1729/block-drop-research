from itertools import product
from random import Random
from fractions import Fraction as F
from verify_four_resource_multiple_of_three import baseline
from verify_packing_defect import supports

def maximum(a,weights,cover=False):
    D=[0]+[-10**9]*len(a)
    for i in range(1,len(a)+1):
        if not cover or not a[i-1]:D[i]=D[i-1]
        if i>=3:D[i]=max(D[i],D[i-3]+weights[i-3])
    return D[-1]

def residue_matching(a,labels):
    starts=[i for i in range(len(a)-2) if len({labels[j] for j in range(i,i+3) if a[j]})==2]
    r=len(a)%3
    best=[];p=0;prev=[None]*3
    for i in starts:
        while p<len(best) and starts[p]+3<=i:
            u=starts[p]%3;prev[u]=best[p] if prev[u] is None else max(prev[u],best[p]);p+=1
        v=i%3
        best.append(max([1]+[prev[u]+int(u<=v) for u in range(3) if prev[u] is not None]))
    return len(a)//3+max([0]+[b-int(i%3>r) for b,i in zip(best,starts)])

def weights(a):return [max(1,sum(bool(x) for x in a[i:i+3])) for i in range(len(a)-2)]

def bounds(a):
    tot=sum(a);sums=[sum(a[i:i+3]) for i in range(len(a)-2)]
    U=tot-maximum(a,sums)
    H=tot-maximum(a,[x+1 for x in sums])
    Q=tot-maximum(a,[F(x)+F(1,2**x) for x in sums])
    return H,U,Q

def run():
    n=nr=nc=im=0
    for w in range(3,22):
        c=0;im0=0
        for a in supports(w):
            W=weights(a);v=maximum(a,W);covered=maximum(a,W,True)
            assert v==residue_matching(a,tuple(range(w))),(a,v);nr+=1
            lab=tuple(i//3 for i in range(w));W2=[max(1,len({lab[j] for j in range(i,i+3) if a[j]})) for i in range(w-2)]
            assert maximum(a,W2)==residue_matching(a,lab);nr+=1
            if covered>=0:assert covered==v,(a,covered,v);nc+=1
            else:im+=1;im0+=1
            if sum(a)<=w//3 or w%3==0:assert covered>=0,a;n+=1
            c+=1
        print('width',w,'supports',c,'no full cover',im0,flush=True)
    print('residue checks',nr,'optimal cover checks',nc,'guaranteed existence checks',n,'no full cover',im,flush=True)
    dense=0
    for w in range(3,14):
        for a in product((0,1),repeat=w):
            W=weights(a);v=maximum(a,W);covered=maximum(a,W,True)
            if covered>=0:assert covered==v,(a,v,covered);dense+=1
    print('abstract dense full-cover checks',dense,flush=True)
    rng=Random(291);nb=ni=0;ncov=0;nnot=0
    for w in range(3,13):
        for _ in range(45):
            a0=rng.choice(list(supports(w)))
            if not any(a0):continue
            a=tuple(rng.randint(1,3) if v else 0 for v in a0)
            H,U,Q=bounds(a);g=baseline(a)
            assert U-w//3<=H<=g<=Q<=U,(a,H,U,Q,g);nb+=1
            W=weights(a);v=maximum(a,W);cover=maximum(a,W,True)>=0
            if cover:
                b=sum(bool(x) for x in a);K=b-v;eps=sum((F(1,2**x) for x in a if x),F(0))
                assert K-eps<=g<K,(a,g,K,eps);ncov+=1
                if eps<=1:assert K-1<=g<K;ni+=1
            else:
                assert U>0;nnot+=1
    ns=0
    for a0 in ((1,0,0,1),(1,0,0,2),(1,0,1,0,1),(1,0,0,1,0,0,1),(1,0,0,1,0,1,0,0),(0,1,0,1,0,1,0,1,0,1,0)):
        _,U0,_=bounds(a0)
        for scale in range(1,5):
            a=tuple(scale*x for x in a0);H,U,Q=bounds(a);g=baseline(a)
            assert U==scale*U0 and U-len(a)//3<=g<=U,(a,g,U);ns+=1
        print('scale sample',a0,'slope',U0,'value at scale 4',g,flush=True)
    print('matching sandwich checks',nb,'cover enclosures',ncov,'floor checks',ni,'noncover slope checks',nnot,'scale tests',ns,flush=True)
    print('total conditions',nr+nc+n+dense+nb+ncov+ni+nnot+ns,flush=True)
if __name__=='__main__':run()
