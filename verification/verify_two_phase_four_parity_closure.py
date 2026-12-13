from functools import lru_cache

# Independent occupied-cell masks, bottom bit 0.
def mask(s): return tuple((1 << int(x))-1 for x in s)
@lru_cache(None)
def moves(b,L):
    out={}
    for k,h,n in ([(1,3,'V')] if L else [(3,1,'H')])+[(2,2,'S')]:
        for i in range(5-k):
            t=max(v.bit_length() for v in b[i:i+k])
            if t+h<=4:
                m=((1<<h)-1)<<t
                out[n+str(i+1)]=b[:i]+tuple(v|m for v in b[i:i+k])+b[i+k:]
    return out
@lru_cache(None)
def clear(b):
    a=b[0]&b[1]&b[2]&b[3]
    d=[a | (15 if v==15 else 0) for v in b]
    return tuple((1<<(v&~m).bit_count())-1 for v,m in zip(b,d)) if any(d) else None
@lru_cache(None)
def step(b,r):
    while r and (c:=clear(b)) is not None: b=c; r-=1
    return b,r
@lru_cache(None)
def W(b,r,L):
    vals=(W(*step(e,r),not L) for e in moves(b,L).values())
    return any(vals) if L else all(vals)
def P(s,r):return W(mask(s),r,True)
def Q(s,r):return W(mask(s),r,False)

def exits(s,L,expected):
    b=mask(s); m=moves(b,L)
    assert set(m)==set(expected),(s,m,expected)
    for name,out in expected.items():
        c=clear(m[name]);assert c==mask(out) and clear(c) is None,(s,name,c,out)
    return len(expected)
def reply(s,L,first,expected):
    b=moves(mask(s),L)[first];assert clear(b) is None
    m=moves(b,not L)
    for name,out in expected.items():
        c=clear(m[name]); assert c==mask(out) and clear(c) is None,(s,first,name,c,out)
    return len(expected)

n=0
n+=exits('2202',True,{'V3':'0010','S1':'0002','S2':'2022','S3':'2220'})
n+=exits('2032',True,{'V2':'0110','S1':'0232'})
n+=exits('0232',False,{'H1':'1302','H2':'0303','S1':'2032'})
n+=exits('0203',False,{'H1':'0202','H2':'0310','S1':'2003','S2':'0023'})
n+=reply('0110',False,'H1',{'V4':'0112','S1':'3020','S2':'1000','S3':'1202'})
assert set(moves(moves(mask('0110'),False)['H1'],True))=={'V4','S1','S2','S3'}
n+=reply('0202',True,'V1',{'H2':'2202'})
n+=reply('0202',True,'V3',{'S1':'2032'})
for name,out in {'S1':'2002','S2':'0022','S3':'0220'}.items():
    c=clear(moves(mask('0202'),True)[name]);assert c==mask(out) and clear(c) is None;n+=1
assert set(moves(mask('0202'),True))=={'V1','V3','S1','S2','S3'}
n+=reply('0023',True,'V1',{'S2':'2102'})
n+=reply('0023',True,'V2',{'H1':'1033'})
for name,out in {'S1':'0001','S2':'0203'}.items():
    c=clear(moves(mask('0023'),True)[name]);assert c==mask(out) and clear(c) is None;n+=1
assert set(moves(mask('0023'),True))=={'V1','V2','S1','S2'}
# Previously proved transfer relations used in closure.
n+=exits('2003',False,{'H1':'2002','H2':'2110','S1':'0203','S2':'0001'})
n+=reply('2110',True,'S3',{'H1':'3202','H2':'2203','S1':'0221'})
n+=exits('0221',True,{'V1':'2110','V4':'0220','S1':'2021','S2':'0001','S3':'0203'})
n+=exits('1202',True,{'V1':'0202','V3':'0121','S1':'3002','S2':'1022','S3':'1220'})
print('local exit checks',n)
for s,L in [('2002',True),('1033',True),('0303',True),('0203',False),('2102',True),('0001',False)]:
    assert not W(mask(s),0,L),(s,L)
assert not P('0023',1) and not Q('0203',2) and not Q('0232',1)
print('base checks',9)
count=0; imp=0
for r in range(33):
    for s,L,cond in [('2202',True,r>=1),('0203',False,r%2==0),('0110',False,r%2==1),('0232',False,r%2==1),('2032',True,r>=2 and r%2==0),('0202',True,r>=3 and r%2==1),('2003',False,True),('1202',True,r>=1),('1202',False,True),('2110',True,r>=2 and r%2==0)]:
        if cond:
            assert not W(mask(s),r,L),(s,L,r)
            assert not W(mask(s[::-1]),r,L),(s[::-1],L,r)
            count+=2
    if r>=1:
        s=r-1
        assert P('2032',r)==(Q('0110',s) or Q('0232',s));imp+=1
        assert not Q('0232',r) or P('2032',s);imp+=1
        assert not Q('0110',r) or Q('0203',s);imp+=1
        assert not P('0202',r) or P('2202',s) or P('2032',s);imp+=1
        assert not Q('0203',r) or P('0202',s);imp+=1
        assert P('1202',r)==Q('2003',s);imp+=1
    if r>=3:
        assert not Q('2003',r) or Q('0203',r-3);imp+=1
print('direct parity and symmetry checks',count,'implication/equality checks',imp,'memoized W',W.cache_info().currsize)
