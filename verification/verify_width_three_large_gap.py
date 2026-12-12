from verify_width_three_central_period_four import game,number,rel,N
from fractions import Fraction as F
from collections import Counter
if __name__=='__main__':
    positions=Counter();checks=Counter()
    for m in (8,11,12,15,16,19,20,23):
        cut=18 if m%4==0 else 15
        for i in range(cut,cut+13):
            for j in range(cut,cut+17):
                g=game((m,m+i,m+j));positions[m%4]+=1
                for x in [F(-1),F(-1,1024),F(0),F(1,1024),F(1,2),F(1023,1024),F(1),F(1025,1024),F(2)]:
                    want=('>' if x<=1 else '<') if m%4==0 else ('>' if x<0 else '?' if x<=1 else '<')
                    assert rel(g,number(x))==want,(m,i,j,x,want);checks[m%4]+=1
    print('positions by residue:',dict(sorted(positions.items())),flush=True)
    print('comparisons by residue:',dict(sorted(checks.items())),flush=True)
    print('sharpness witness m=8,g=17:',rel(game((8,25,25)),number(1)),flush=True)
    assert rel(game((8,25,25)),number(1))=='?'
    print('all checks passed; nodes:',len(N),flush=True)
