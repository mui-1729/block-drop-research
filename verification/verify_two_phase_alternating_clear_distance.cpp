// g++ -O3 -std=c++17 verify_two_phase_alternating_clear_distance.cpp -o verify
// ./verify 4
// ./verify 5
#include<bits/stdc++.h>
using namespace std;using U=uint32_t;
int n,mask,top[32],powh[5],numCodes;
struct M{U bits;int p;};
vector<M> ml[7776];
vector<uint8_t>stable,dist[2];
int code(U b){
    int c=0;for(int i=0;i<n;i++)c+=powh[i]*top[(b>>(n*i))&mask];
    return c;
}
bool isstable(U b){
    for(int i=0;i<n;i++){
        int x=(b>>(n*i))&mask;if(x&(x>>1)&(x>>2)&(x>>3))return false;
    }
    U d=b&(b>>n)&(b>>(2*n))&(b>>(3*n));
    return !(d&((1u<<(n*(n-3)))-1));
}
void init(){
    mask=(1<<n)-1;numCodes=1;
    for(int i=0;i<n;i++){powh[i]=numCodes;numCodes*=n+1;}
    for(int i=0;i<=mask;i++)top[i]=i?32-__builtin_clz(i):0;
    for(int c=0;c<numCodes;c++){
        int x=c,t[5];for(int i=0;i<n;i++){t[i]=x%(n+1);x/=n+1;}
        for(int w=1;w<=3;w++)for(int i=0;i+w<=n;i++){
            int a=*max_element(t+i,t+i+w),d=4-w;
            if(a+d>n)continue;U m=0;
            for(int j=i;j<i+w;j++)m|=((1<<d)-1)<<(a+n*j);
            ml[c].push_back({m,w==1?1:w==2?3:2});
        }
    }
}
int d(U b,int p){
    auto &v=dist[p][b];if(v!=255)return v;
    int best=100;auto &ms=ml[code(b)];
    for(auto m:ms)if(m.p&(1<<p))if(!stable[b|m.bits])return v=1;
    for(auto m:ms)if(m.p&(1<<p)){
        int x=d(b|m.bits,1-p);
        if(x<100)best=min(best,x+1);
        if(best==2)break;
    }
    return v=best;
}
int main(int argc,char**argv){
    assert(argc==2);n=atoi(argv[1]);assert(n==4||n==5);init();
    U size=1u<<(n*n);stable.resize(size);
    for(U b=0;b<size;b++)stable[b]=isstable(b);
    for(auto &v:dist)v.assign(size,255);
    map<int,long long> counts[3];
    for(U b=0;b<size;b++)if(stable[b]){
        int a=d(b,0),c=d(b,1);
        counts[0][a]++;counts[1][c]++;counts[2][min(a,c)]++;
    }
    for(int i=0;i<3;i++){
        cout<<(i==0?"L":i==1?"R":"min")<<' ';
        for(auto [k,v]:counts[i])cout<<k<<':'<<v<<' ';
        cout<<endl;
    }
    if(n==4){
        assert((counts[0]==map<int,long long>{{1,16910},{2,1205},{100,23388}}));
        assert((counts[1]==map<int,long long>{{1,10868},{2,945},{100,29690}}));
        assert((counts[2]==map<int,long long>{{1,19777},{2,402},{100,21324}}));
    }else{
        assert((counts[0]==map<int,long long>{{1,8053706},{2,259682},{3,384},{100,5775707}}));
        assert((counts[1]==map<int,long long>{{1,5359103},{2,257953},{3,400},{100,8472023}}));
        assert((counts[2]==map<int,long long>{{1,9034926},{2,35554},{3,440},{100,5018559}}));
    }
}
