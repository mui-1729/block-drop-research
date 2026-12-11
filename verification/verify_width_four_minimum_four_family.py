"""Finite minimax check for the conjectured family F_R(4,k,k,k)."""
from functools import lru_cache
from math import inf

def moves(x, side):
    specs=(("S",2),("H",3)) if side=="R" else (("V",1),("S",2))
    out={}
    for name,w in specs:
        for i in range(len(x)-w+1):
            h=min(x[i:i+w])-(4-w)
            if h>=0:
                out[name+str(i+1)]=x[:i]+(h,)*w+x[i+w:]
    return out

@lru_cache(None)
def F(x):
    rm=moves(x,"R")
    return max((
        min((int(l.startswith("S"))+F(z)
             for l,z in moves(y,"L").items()),default=inf)
        for y in rm.values()
    ),default=0)

def conjecture(k):
    if k in (4,5,8,9):
        return 1
    if k==6:
        return inf
    if k==7:
        return 2
    return 3 if k%4==2 else 2

def main():
    for k in range(4,201):
        got=F((4,k,k,k))
        want=conjecture(k)
        assert got==want,(k,got,want)
    print("PASS: k=4..200; states cached:",F.cache_info().currsize)
    print("NOTE: finite check only; the all-k formula remains a conjecture.")

if __name__=="__main__":
    main()
