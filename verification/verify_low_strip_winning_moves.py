"""All winning moves in linear time for low-height zero-clear positions."""
from verify_low_strip_universal import closed,component,op,win,moves
from itertools import product
from random import Random

def winning_moves(w,p):
    # A move is (kind, zero-based first column). p=0 Left, p=1 Right.
    runs=[];i=0
    while i<len(w):
        if not w[i]:i+=1;continue
        j=i+1
        while j<len(w) and w[j]:j+=1
        runs.append((i,j));i=j
    def sub(i,j):
        return 'A' if j-i>=19 else component(w[i:j])
    ls=[sub(i,j) for i,j in runs]
    pre=['0'];post=['0']*(len(runs)+1)
    for t in ls:pre.append(op(pre[-1],t))
    for k in range(len(runs)-1,-1,-1):post[k]=op(ls[k],post[k+1])
    targets={'0','B','A'} if p else {'0'}
    ans=set()
    for k,(i,j) in enumerate(runs):
        outside=op(pre[k],post[k+1])
        for s in range(i,j-1):
            if w[s:s+2]==(2,2):
                child=op(outside,op(sub(i,s),sub(s+2,j)))
                if child in targets:ans.add(('S',s))
        if p:
            for s in range(i,j-2):
                child='A' if w[s:s+3]==(2,2,2) else op(outside,op(sub(i,s),sub(s+3,j)))
                if child in targets:ans.add(('H',s))
    return ans

def raw_winning_moves(w,p):
    ans=set()
    for i in range(len(w)-1):
        if w[i:i+2]==(2,2) and not win(w[:i]+(0,0)+w[i+2:],1-p):ans.add(('S',i))
    if p:
        for i in range(len(w)-2):
            m=min(w[i:i+3]);v=w[:i]+(m-1,)*3+w[i+3:]
            if m and not win(v,1-p):ans.add(('H',i))
    return ans

def main():
    c=0
    for n in range(9):
        for w in product((0,1,2),repeat=n):
            for p in (0,1):
                assert winning_moves(w,p)==raw_winning_moves(w,p),(w,p)
                c+=1
        win.cache_clear();moves.cache_clear()
    print('all vectors width 0..8, both turns, exact winning move sets:',c,flush=True)
    rng=Random(419)
    for _ in range(400):
        w=tuple(rng.randrange(3) for _ in range(rng.randint(9,30)))
        for p in (0,1):assert winning_moves(w,p)==raw_winning_moves(w,p),(w,p)
        win.cache_clear();moves.cache_clear()
    print('random width 9..30, both turns, exact winning move sets: 800',flush=True)
if __name__=='__main__':main()
