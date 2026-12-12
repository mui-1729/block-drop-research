"""Independent raw play vs interval and nonrecursive low-strip evaluation."""
from functools import cache
from itertools import product
from random import Random

LABELS={'0':('P','N'),'s':('N','P'),'B':('R','N'),'F':('N','R'),'C':('N','N'),'A':('R','R')}
INV={v:k for k,v in LABELS.items()}
@cache
def moves(w,p):
    o=set()
    for i in range(len(w)-1):
        if w[i:i+2]==(2,2):o.add(w[:i]+(0,0)+w[i+2:])
    if p:
        for i in range(len(w)-2):
            m=min(w[i:i+3])
            if m:o.add(w[:i]+(m-1,)*3+w[i+3:])
    return o
@cache
def win(w,p):return any(not win(v,1-p) for v in moves(w,p))
def out(w):return {(0,0):'P',(1,1):'N',(0,1):'R',(1,0):'L'}[win(w,0),win(w,1)]
def profile(w):return out(w),out(w+(0,2,2))
def op(a,b):
    if a=='0':return b
    if b=='0':return a
    if a=='A' or b=='A':return 'A'
    if a==b=='s':return '0'
    if a=='s':return {'B':'F','F':'B','C':'C'}[b]
    if b=='s':return op(b,a)
    return 'A'
def outcome(l,r):
    assert not(l and not r)
    return 'N' if l else 'R' if r else 'P'
@cache
def interval(w):
    if not w:return '0'
    if 0 in w:
        i=w.index(0)
        return op(interval(w[:i]),interval(w[i+1:]))
    l=set();r=set()
    for i in range(len(w)-1):
        if w[i:i+2]==(2,2):l.add(op(interval(w[:i]),interval(w[i+2:])))
    r.update(l)
    for i in range(len(w)-2):
        if w[i:i+3]==(2,2,2):r.add('A')
        else:r.add(op(interval(w[:i]),interval(w[i+3:])))
    a=outcome('0'in l, bool(r & {'0','B','A'}))
    b=outcome(a=='P' or 's'in l,a!='N' or bool(r & {'s','F','A'}))
    return INV[a,b]
def canonical(w):
    return tuple(1 if x==2 and (i==0 or w[i-1]!=2) and (i==len(w)-1 or w[i+1]!=2) else x for i,x in enumerate(w))
@cache
def neutral(w):
    if len(w)>8:return None
    w=canonical(w)
    if len(w)<=2 and w!=(2,2):return '0'
    if w.count(2)==2:
        a=w.index(2);b=len(w)-a-2
        if w[a:a+2]==(2,2) and a<=2 and b<=2 and (a,b)!=(2,2):return 's'
    if w.count(2)==4:
        a=w.index(2);b=len(w)-a-6
        if 0<=a<=1 and 0<=b<=1 and w[a:a+6]==(2,2,1,1,2,2):return '0'
    return None
def component(w):
    if len(w)>18:return 'A'
    t=neutral(w)
    if t is not None:return t
    bits=set()
    for i in range(len(w)-1):
        if w[i:i+2]==(2,2):
            a,b=neutral(w[:i]),neutral(w[i+2:])
            if a is not None and b is not None:bits.add(op(a,b))
    return {frozenset():'A',frozenset('0'):'F',frozenset('s'):'B',frozenset(('0','s')):'C'}[frozenset(bits)]
def closed(w):
    ans='0';j=0
    for i in range(len(w)+1):
        if i==len(w) or not w[i]:
            ans=op(ans,component(w[j:i]));j=i+1
    return ans
def raw_check(fn,alphabet,max_n):
    c=0
    for n in range(max_n+1):
        for w in product(alphabet,repeat=n):
            assert LABELS[fn(w)]==profile(w),(w,fn(w),profile(w))
            c+=1
        win.cache_clear();moves.cache_clear()
    return c
def random_check(fn,seed,count,max_n):
    rng=Random(seed)
    for _ in range(count):
        w=tuple(rng.randrange(3) for _ in range(rng.randint(8,max_n)))
        assert LABELS[fn(w)]==profile(w),(w,fn(w),profile(w))
        win.cache_clear();moves.cache_clear()
    return count
def main():
    print('interval/raw positive words <=10:',raw_check(interval,(1,2),10))
    print('interval/raw all vectors <=7:',raw_check(interval,(0,1,2),7))
    print('interval/raw random width 8..25:',random_check(interval,1729,400,25))
    count=0
    for n in range(13):
        for w in product((1,2),repeat=n):
            assert closed(w)==interval(w),(w,closed(w),interval(w))
            count+=1
    print('closed/interval positive words <=12:',count)
    print('closed/raw all vectors <=7:',raw_check(closed,(0,1,2),7))
    print('closed/raw random width 8..28:',random_check(closed,813,500,28))
    z=(1,2,2,1,1,2,2,1);w=z+(2,2)+z
    assert closed(w)==interval(w)=='F';assert LABELS['F']==profile(w)
    print('sharp length-18 F witness:',w)
if __name__=='__main__':main()
