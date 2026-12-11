from itertools import product

def moves(x, right):
    for w,h in (((2,2),(3,1)) if right else ((1,3),(2,2))):
        for i in range(len(x)-w+1):
            k=min(x[i:i+w])-h
            if k>=0:
                yield (w,i),x[:i]+(k,)*w+x[i+w:]

def play(x,right,w,i):
    return dict(moves(x,right))[w,i]

def main():
    count=0
    for a,d in product(range(4,41),repeat=2):
        for i,j,k in ((0,1,0),(1,2,3)):
            x=play((a,4,4,d),True,3,i)
            x=play(x,False,1,j)
            for _,y in moves(x,True):
                z=play(y,False,1,k)
                assert not list(moves(z,True))
                count+=1
    assert count==2738
    print(count)
if __name__=='__main__': main()
