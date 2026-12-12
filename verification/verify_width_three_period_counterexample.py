from verify_width_three_central_period_four import game, form, number, N, rel, z
from functools import lru_cache

@lru_cache(None)
def negate(g):
    return form([negate(v) for v in N[g][1]], [negate(v) for v in N[g][0]])

@lru_cache(None)
def add(g,h):
    if g>h:return add(h,g)
    if g==z:return h
    return form([add(v,h) for v in N[g][0]]+[add(g,v) for v in N[h][0]],
                [add(v,h) for v in N[g][1]]+[add(g,v) for v in N[h][1]])

if __name__=='__main__':
    star=form([z],[z]); up=form([z],[star]); q=form([z],[up]); nq=negate(q)
    a=game((9,9,9)); b=game((13,13,13))
    g2=game((16,16)); d=game((1,1,1))
    # A real, independent context: (16,16) and (1,1,1), separated by a full column.
    context=add(g2,d)
    tests=[('G(1,1,1) = -1',d,number(-1),'='),
           ('G(9,9,9) = -Q',a,nq,'='),
           ('G(13,13,13) > -Q',b,nq,'>'),
           ('G(16,16) = 1+Q',g2,add(number(1),q),'='),
           ('context = Q',context,q,'='),
           ('G(9,9,9) vs -context',a,negate(context),'='),
           ('G(13,13,13) vs -context',b,negate(context),'>'),
           ('G(9,9,9) < G(13,13,13)',a,b,'<')]
    for name,g,h,expected in tests:
        got=rel(g,h)
        print(name,':',got,flush=True)
        assert got==expected,(name,got,expected)
    print('8 exact checks passed; first composite P, second composite L; nodes:',len(N),flush=True)
