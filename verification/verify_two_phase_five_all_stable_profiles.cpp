// g++ -O3 -std=c++17 verify_two_phase_five_all_stable_profiles.cpp -o verify
// ./verify cut_samples.tsv
// Exact integer scaled dyadics, 8 nimber coordinates, all stable masks.
// The sample file can be used by the independent Python comparison verifier.
#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;using ID=uint16_t;
constexpr int K=8,DEN=1<<16,INF=1<<29,SZ=1<<25;
int top[32],pc[32],pw[5]={1,6,36,216,1296};
struct Cut{
    int a,b;bool ai,bi;
    bool operator==(const Cut&x)const{return a==x.a&&b==x.b&&ai==x.ai&&bi==x.bi;}
};
using Prof=array<Cut,K>;
struct PH{
    size_t operator()(Prof const&p)const{
        size_t h=0;for(auto c:p){h=h*1000003+(uint32_t)c.a;h=h*1000003+(uint32_t)c.b;h=h*5+c.ai*2+c.bi;}return h;
    }
};
vector<Prof> prof;unordered_map<Prof,ID,PH> intern;
ID id(Prof p){
    auto it=intern.find(p);if(it!=intern.end())return it->second;
    assert(prof.size()<65535);
    for(auto c:p)assert(c.a>-INF&&c.a<INF&&c.b>-INF&&c.b<INF);
    ID i=prof.size();prof.push_back(p);intern.emplace(p,i);return i;
}
int fd(int a,int b){int q=a/b;return a<0&&a%b?q-1:q;}
int cd(int a,int b){return -fd(-a,b);}
Cut cut(int a,bool ai,int b,bool bi){
    if(a>b||(a==b&&!(ai&&bi)))return {a,b,ai,bi};
    if(a==b)return {a,a,true,true};
    for(int d=DEN;d>=1;d/=2){
        int lo=a==-INF?-INF:(ai?cd(a,d):fd(a,d)+1);
        int hi=b==INF?INF:(bi?fd(b,d):cd(b,d)-1);
        if(lo<=hi){int x=max(lo,min(0,hi))*d;return{x,x,true,true};}
    }
    assert(false);return{};
}
void left(int &a,bool &ai,Cut c){
    if(c.b>a){a=c.b;ai=!c.bi;}else if(c.b==a)ai&=!c.bi;
}
void right(int &b,bool &bi,Cut c){
    if(c.a<b){b=c.a;bi=!c.ai;}else if(c.a==b)bi&=!c.ai;
}
struct Key{array<ID,16>a{};bool operator==(Key const&x)const{return a==x.a;}};
struct KH{
    size_t operator()(Key const&k)const{size_t h=0;for(auto x:k.a)h=h*65599+x;return h;}
};
unordered_map<Key,ID,KH> cache;
ID calc(vector<ID>L,vector<ID>R){
    sort(L.begin(),L.end());L.erase(unique(L.begin(),L.end()),L.end());
    sort(R.begin(),R.end());R.erase(unique(R.begin(),R.end()),R.end());
    assert(L.size()<=9&&R.size()<=7);
    Key key;int j=0;for(ID x:L)key.a[j++]=x+1;j=9;for(ID x:R)key.a[j++]=x+1;
    auto it=cache.find(key);if(it!=cache.end())return it->second;
    Prof out;int a0=-INF,b0=INF;bool ai0=true,bi0=true;
    for(int k=0;k<K;k++){
        int a=a0,b=b0;bool ai=ai0,bi=bi0;
        for(ID x:L)left(a,ai,prof[x][k]);
        for(ID x:R)right(b,bi,prof[x][k]);
        out[k]=cut(a,ai,b,bi);
        left(a0,ai0,out[k]);right(b0,bi0,out[k]);
    }
    ID z=id(out);cache.emplace(key,z);return z;
}
U delete_mask(U b){
    U d=0;
    for(int i=0;i<5;i++){
        int x=(b>>(5*i))&31;int a=x&(x>>1)&(x>>2)&(x>>3);
        d|=(a|(a<<1)|(a<<2)|(a<<3))<<(5*i);
    }
    U z=b&(b>>5)&(b>>10)&(b>>15);
    for(int i=0;i<2;i++){U a=(z>>(5*i))&31;for(int j=i;j<i+4;j++)d|=a<<(5*j);}
    return d;
}
U compact(U b){
    U a=0;for(int i=0;i<5;i++)a|=((1u<<pc[(b>>(5*i))&31])-1)<<(5*i);return a;
}
int code(U b){int c=0;for(int i=0;i<5;i++)c+=pw[i]*top[(b>>(5*i))&31];return c;}
U fromcode(int c){
    U b=0;for(int i=0;i<5;i++){b|=((1u<<(c%6))-1)<<(5*i);c/=6;}return b;
}
struct Move{U mask;int p;int newc;};
vector<Move> ml[7776];
void init(){
    for(int i=0;i<32;i++){top[i]=i?32-__builtin_clz(i):0;pc[i]=__builtin_popcount(i);}
    for(int c=0;c<7776;c++){
        U b=fromcode(c);int t[5];for(int i=0;i<5;i++)t[i]=top[(b>>(5*i))&31];
        for(int w=1;w<=3;w++)for(int i=0;i+w<=5;i++){
            int a=*max_element(t+i,t+i+w),d=4-w;
            if(a+d>5)continue;U m=0;int c2=c;
            for(int j=i;j<i+w;j++){
                m|=((1<<d)-1)<<(a+5*j);c2+=(a+d-t[j])*pw[j];
            }
            ml[c].push_back({m,w==1?1:w==2?3:2,c2});
        }
    }
}
ID zero[7776];bool zdone[7776];
ID zv(int c){
    if(zdone[c])return zero[c];
    vector<ID>L,R;
    for(auto m:ml[c]){
        ID v=zv(m.newc);if(m.p&1)L.push_back(v);if(m.p&2)R.push_back(v);
    }
    zdone[c]=1;return zero[c]=calc(L,R);
}
vector<uint8_t> stable;vector<U> boards;vector<ID> val,previous;
vector<array<ID,7776>> layers;int r;
ID eval(U b){
    if(val[b]!=65535)return val[b];
    int c=code(b);vector<ID>L,R;
    for(auto m:ml[c]){
        U e=b|m.mask;ID z;
        if(stable[e])z=eval(e);
        else{
            U q=compact(e&~delete_mask(e));
            if(r==1)z=zv(code(q));
            else if(stable[q])z=layers[r-1][code(q)];
            else{
                U q2=compact(q&~delete_mask(q));assert(stable[q2]);
                z=r==2?zv(code(q2)):layers[r-2][code(q2)];
            }
        }
        if(m.p&1)L.push_back(z);if(m.p&2)R.push_back(z);
    }
    return val[b]=calc(L,R);
}
int tail(ID x){
    for(int k=0;k<K-1;k++){
        bool ok=true;for(int j=k+1;j<K;j++)if(!(prof[x][k]==prof[x][j]))ok=false;
        if(ok)return k;
    }
    return K;
}
void printcut(Cut c){cout<<'('<<c.a<<'/'<<DEN<<','<<c.ai<<','<<c.b<<'/'<<DEN<<','<<c.bi<<')';}
int main(int argc,char**argv){
    ofstream sample(argc>1?argv[1]:"cut_samples.tsv");assert(sample);
    mt19937 rng(1729);init();
    for(int c=0;c<7776;c++)zv(c);
    set<ID> seen,high;
    for(ID z:zero)seen.insert(z);
    cout<<"zero types "<<seen.size()<<endl;
    stable.resize(SZ);
    for(U b=0;b<SZ;b++)if(!delete_mask(b)){stable[b]=1;boards.push_back(b);}
    cout<<"stable "<<boards.size()<<endl;assert(boards.size()==14089479);
    vector<U>S;
    for(int c=0;c<7776;c++){U b=fromcode(c);if(stable[b])S.push_back(b);}
    assert(S.size()==619);
    set<U>closure(S.begin(),S.end());vector<U>todo(S);
    for(size_t i=0;i<todo.size();i++){
        U b=todo[i];for(auto m:ml[code(b)]){
            U e=b|m.mask;if(stable[e]&&closure.insert(e).second)todo.push_back(e);
        }
    }
    cout<<"D "<<todo.size()<<endl;assert(todo.size()==3993);
    set<ID>Dseen;for(ID z:zero)Dseen.insert(z);
    layers.push_back({});copy(zero,zero+7776,layers[0].begin());
    previous.resize(SZ,65535);
    for(r=1;r<=8;r++){
        val.assign(SZ,65535);set<ID>used,ds;array<long long,K+1>tc{};long long diff=0;
        for(U b:boards){ID z=eval(b);used.insert(z);tc[tail(z)]++;if(previous[b]!=z)diff++;}
        for(U b:todo){ds.insert(val[b]);Dseen.insert(val[b]);}
        layers.push_back({});for(U b:S)layers[r][code(b)]=val[b];
        seen.insert(used.begin(),used.end());
        assert((used.size()==vector<int>{0,671,582,312,157,63,30,25,25}[r]));
        assert((seen.size()==vector<int>{147,700,867,888,896,896,896,896,896}[r]));
        assert((diff==vector<long long>{0,14089479,5411335,5061509,3904906,1923090,683148,160513,7958}[r]));
        for(ID z:used)assert(tail(z)<=4);
        if(r>=6)for(U b:S)for(auto c:prof[val[b]])assert(c.a==0&&!c.ai&&c.b==0&&c.bi);
        for(int i=0;i<10;i++){
            U b=boards[rng()%boards.size()];int k=rng()%5;auto c=prof[val[b]][k];
            sample<<b<<' '<<r<<' '<<k<<' '<<c.a<<' '<<c.ai<<' '<<c.b<<' '<<c.bi<<'\n';
        }
        int exmax=-1;
        for(ID x:used)for(int k=0;k<K;k++){
            auto c=prof[x][k];if(c.a==c.b&&c.ai&&c.bi)exmax=max(exmax,k);
        }
        for(U b:boards){
            auto c=prof[val[b]][3];
            if(c.a==c.b&&c.ai&&c.bi){
                cout<<"exact nim3 witness r="<<r<<" B=";
                for(int i=0;i<5;i++)cout<<((b>>(5*i))&31)<<',';
                cout<<" number="<<c.a<<endl;
                sample<<b<<' '<<r<<" 3 "<<c.a<<" 1 "<<c.b<<" 1\n";break;
            }
        }
        cout<<"r "<<r<<" types "<<used.size()<<" all "<<seen.size()
            <<" D "<<ds.size()<<" Dall "<<Dseen.size()<<" changed "<<diff
            <<" max exact nim "<<exmax<<" tail";
        for(int k=0;k<=K;k++)if(tc[k])cout<<' '<<k<<':'<<tc[k];
        cout<<" cache "<<cache.size()<<endl;
        previous.swap(val);high=used;
    }
    set<pair<int,int>>ex;
    for(ID x:seen)for(int k=0;k<K;k++){
        auto c=prof[x][k];if(c.a==c.b&&c.ai&&c.bi)ex.emplace(c.a,k);
    }
    cout<<"all exact number+nim "<<ex.size()<<endl;
    for(auto [a,k]:ex)cout<<a<<'/'<<DEN<<" + *"<<k<<' ';cout<<endl;
    cout<<"high profiles "<<high.size()<<endl;
    for(ID x:high){
        cout<<x<<" tail "<<tail(x)<<' ';
        for(int k=0;k<4;k++)printcut(prof[x][k]);cout<<endl;
    }
    int m=0;for(ID x:seen)m=max(m,tail(x));
    cout<<"actual max tail all "<<m<<endl;
    assert(m==4&&ex.size()==43&&Dseen.size()==276&&high.size()==25);
    for(ID z:high)assert(tail(z)<=2);
}
