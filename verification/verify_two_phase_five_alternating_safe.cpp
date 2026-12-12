// g++ -O3 -std=c++17 verify_two_phase_five_alternating_safe.cpp -o verify
// ./verify alt5.tsv
#include <bits/stdc++.h>
using namespace std;using U=uint32_t;
int top[32];
struct M{U b;int p,w,i,t;};
bool stable(U b){
    for(int i=0;i<5;i++){
        int x=(b>>(5*i))&31;
        if(x&(x>>1)&(x>>2)&(x>>3))return false;
    }
    return !(b&(b>>5)&(b>>10)&(b>>15)&1023);
}
vector<M> moves(U b){
    int t[5];for(int i=0;i<5;i++)t[i]=top[(b>>(5*i))&31];
    vector<M> o;
    for(int w=1;w<=3;w++)for(int i=0;i+w<=5;i++){
        int a=*max_element(t+i,t+i+w),d=4-w;
        if(a+d>5)continue;
        U x=b;for(int j=i;j<i+w;j++)x|=((1<<d)-1)<<(a+5*j);
        o.push_back({x,w==1?1:w==2?3:2,w,i,a});
    }
    return o;
}
unordered_map<U,bool> memo[3];
bool alt(U b,int p){
    auto it=memo[p].find(b);
    if(it!=memo[p].end())return it->second;
    for(auto m:moves(b))if(m.p&p){
        if(!stable(m.b)||!alt(m.b,3-p))return memo[p][b]=false;
    }
    return memo[p][b]=true;
}
// Structural classifier, no alternating tree.
char classify(U b){
    int t[5],a[5];vector<int>E;
    for(int i=0;i<5;i++){
        a[i]=(b>>(5*i))&31;t[i]=top[a[i]];
        if(!t[i])E.push_back(i);
        if(t[i]==1||t[i]==2)return '-';
    }
    if(E.size()>=2){
        bool onlyV=true;
        for(int i=0;i<4;i++)if(max(t[i],t[i+1])<=3)onlyV=false;
        for(int i=0;i<3;i++)if(max({t[i],t[i+1],t[i+2]})<=4)onlyV=false;
        if(onlyV){
            U D=b;for(int i:E)D|=7u<<(5*i);
            if(!stable(D)){
                for(int i:E)if(!stable(b|(7u<<(5*i))))return '-';
                return 'V';
            }
        }
    }
    for(int i=0;i<3;i++){
        if(t[i]!=3||t[i+1]!=3||t[i+2]!=3)continue;
        if(a[i]&2||a[i+1]&2||a[i+2]&2)continue;
        bool yes=false;
        if(i==0)yes=t[3]==5&&!(a[3]&8)&&(t[4]==3||t[4]==4);
        if(i==2)yes=t[1]==5&&!(a[1]&8)&&(t[0]==3||t[0]==4);
        if(i==1)yes=t[0]==5&&t[4]==5&&!(a[0]&8)&&!(a[4]&8);
        if(yes)return 'H';
    }
    return '-';
}
int main(int argc,char**argv){
    for(int i=1;i<32;i++)top[i]=32-__builtin_clz(i);
    ofstream out(argc>1?argv[1]:"alt5.tsv");
    assert(out);
    map<char,int>counts;int stablecnt=0,skipped=0,cand=0;
    for(U b=0;b<(1u<<25);b++){
        if(!stable(b))continue;
        stablecnt++;
        char pred=classify(b),actual='-';bool ok=true;
        for(int i=0;i<5;i++){
            int t=top[(b>>(5*i))&31];if(t==1||t==2){ok=false;break;}
        }
        if(ok){
            auto ms=moves(b);bool vv=false,hh=false,cross=false;
            for(auto m:ms){
                if(!stable(m.b)){cross=true;break;}
                for(auto v:moves(m.b))if(!stable(v.b)){
                    if(m.p==1&&v.p==1)vv=true;
                    else if(m.p==2&&v.p==2)hh=true;
                    else{cross=true;break;}
                }
                if(cross)break;
            }
            if(!cross&&(vv||hh)){
                cand++;
                if(alt(b,1)&&alt(b,2)){assert(vv!=hh);actual=vv?'V':'H';}
            }
        }else skipped++;
        assert(pred==actual);
        if(actual!='-'){counts[actual]++;out<<b<<'\t'<<actual<<'\n';}
    }
    cout<<"stable="<<stablecnt<<" immediate-V rejection="<<skipped
        <<" same-side two-step candidates="<<cand
        <<" V="<<counts['V']<<" H="<<counts['H']<<endl;
    assert(stablecnt==14089479&&skipped==6659024&&cand==12431
           &&counts['V']==11235&&counts['H']==756);
}
