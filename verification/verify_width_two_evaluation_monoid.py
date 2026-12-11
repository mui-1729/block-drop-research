from functools import lru_cache
from itertools import combinations_with_replacement

def label(a, b):
    m, M = sorted((a,b))
    if m <= 1: return '0' if M <= 2 else 'A'
    if m == 2: return 's' if M <= 4 else 'F'
    if m == 3: return 'F'
    if m in (4,9): return 'B'
    if m == 5: return '0' if M <= 6 else 'A'
    if m == 7: return 's' if M == 7 else 'F'
    return 'A'

def evaluation(parts):
    lab = [label(*p) for p in parts]
    e = sum(c in ('s','F') for c in lab)%2
    cnt = sum(c in ('A','B','F') for c in lab)
    if cnt == 0: return 'N' if e else 'P'
    if e == 0 or cnt >= 2 or 'A' in lab: return 'L'
    return 'N'

def canonical(parts):
    return tuple(sorted(tuple(sorted(p)) for p in parts if max(p)>0))

@lru_cache(None)
def win(parts,turn):
    for i,(a,b) in enumerate(parts):
        moves=[]
        if a>=2: moves.append((a-2,a-2))
        if turn==0:
            if a>=3: moves.append((a-3,b))
            if b>=3: moves.append((a,b-3))
        for p in moves:
            if not win(canonical(parts[:i]+(p,)+parts[i+1:]),1-turn):
                return True
    return False

def outcome(parts):
    p=canonical(parts)
    return {(True,True):'N',(False,False):'P',(True,False):'L',(False,True):'R'}[win(p,0),win(p,1)]

if __name__=='__main__':
    local=0; sums=0
    for a in range(51):
        for b in range(a,51):
            assert outcome(((a,b),))==evaluation(((a,b),)),(a,b)
            local+=1
    small=[(a,b) for a in range(10) for b in range(a,10)]
    for ps in combinations_with_replacement(small,2):
        assert outcome(ps)==evaluation(ps),(ps,outcome(ps),evaluation(ps))
        sums+=1
    small=[(a,b) for a in range(8) for b in range(a,8)]
    for ps in combinations_with_replacement(small,3):
        assert outcome(ps)==evaluation(ps),(ps,outcome(ps),evaluation(ps))
        sums+=1
    print(f'local={local}, sums={sums}, mismatches=0; {win.cache_info()}')
