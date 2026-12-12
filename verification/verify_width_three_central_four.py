from verify_width_three_low_columns import C,F,z,s,minus,one,num,G,eq,lt,le, Fraction,N
# Import runs earlier verification too, so this file is standalone only with sibling verifier.
c=d=0
for a in range(4,51):
    for b in range(a,81):
        t=(a-4)//3+(b-4)//3; g=G((a,4,b))
        if t<=1:q=t;positive=False
        elif a<=5:q=1;positive=True
        else:q=2;positive=t>=3
        assert (lt(num(q),g) if positive else eq(num(q),g)),(a,b,t,q,positive)
        c+=1
        for j in range(10):
            assert lt(g,num(Fraction(q)+Fraction(1,2**j))),(a,b,j,q)
            d+=1
print('central-four center and sign:',c,'dyadic upper bounds:',d)
print('all assertions passed')
