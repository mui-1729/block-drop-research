from verify_four_resource_multiple_of_three import F,C,product,Random,four_formula,baseline
N=[]
@C(None)
def node(l,r):
    i=len(N);N.append((l,r));return i

def form(l=(),r=()):return node(tuple(sorted(set(l))),tuple(sorted(set(r))))
z=form()
@C(None)
def number(x):
    x=F(x)
    if not x:return z
    if x.denominator==1:return form([number(x-1)]) if x>0 else form([],[number(x+1)])
    d=F(1,x.denominator);return form([number(x-d)],[number(x+d)])
@C(None)
def le(g,h):return not any(le(h,v) for v in N[g][0]) and not any(le(v,g) for v in N[h][1])
@C(None)
def game(h):
    if h>h[::-1]:return game(h[::-1])
    left=[];right=[]
    for i,x in enumerate(h):
        if x>=3:left.append(game(h[:i]+(x-3,)+h[i+1:]))
    for k in (2,3):
        for i in range(len(h)-k+1):
            m=min(h[i:i+k]);d=4-k
            if m>=d:
                v=game(h[:i]+(m-d,)*k+h[i+k:]);right.append(v)
                if k==2:left.append(v)
    return form(left,right)

def main():
    n=0
    for p in ((1,3,7,9),(1,3,8,10),(2,4,8,10),(2,4,7,9)):
        for vals in ((1,1,1,1),(1,1,3,3),(2,2,2,2),(1,2,2,3),(3,2,1,3),(1,3,2,2)):
            a=tuple(dict(zip(p,vals)).get(i,0) for i in range(12))
            q=four_formula(a);g=game(tuple(3*x+1 for x in a));v=number(q)
            assert le(g,v) and le(v,g),(a,q);n+=1
    print('physical Conway equality checks:',n,'nodes:',len(N),'order cache:',le.cache_info())

if __name__=='__main__':main()
