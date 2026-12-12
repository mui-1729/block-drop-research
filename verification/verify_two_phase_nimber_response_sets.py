"""Independent finite check of the set-response comparison theorem."""
from functools import lru_cache

@lru_cache(None)
def win(S,T,k,p):
    # Left-win bit in H_S-H_T+*k; empty tuple is absent component.
    vals=[]
    if p==0:
        if S: vals.append(win((),T,k,1))
        if T: vals.extend(win(S,(),k^t,1) for t in T)
    else:
        if S: vals.extend(win((),T,k^s,0) for s in S)
        if T: vals.append(win(S,(),k,0))
    vals.extend(win(S,T,j,1-p) for j in range(k))
    return (any if p==0 else all)(vals)

def predicted(S,T,k):
    s,t=set(S),set(T)
    left=not {j^k for j in t}<=s
    right=not {i^k for i in s}<=t
    if len(s)!=len(t):return left,not right
    eq=[j for j in range(8) if {i^j for i in s}==t]
    if eq and k==min(eq):return False,True
    return True,False

if __name__=='__main__':
    sets=[tuple(j for j in range(1,8) if mask>>(j-1)&1) for mask in range(1,128)]
    count=0
    for S in sets:
        for T in sets:
            for k in range(8):
                got=win(S,T,k,0),win(S,T,k,1)
                assert got==predicted(S,T,k),(S,T,k,got,predicted(S,T,k))
                count+=2
    print('set-pair comparisons',count,'mismatch 0',flush=True)
