// Exact 7x7 partizan-game certificate for every clear budget.
// C++17. Bits 0 and 1 of val encode left victory with L/R to move.
#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
constexpr int W=7,H=7,N=1<<21,CN=1<<14;
int p[7];
vector<unsigned char> val(N);
vector<U> lines,col,cb(CN);
unordered_map<U,int> ci;
int id0(U b){
    int id=0;
    for(int i=0;i<W;i++){
        U q=b&col[i];
        int top=q?(63-__builtin_clzll(q))/W+1:0;
        id+=(H-top)*p[i];
    }
    return id;
}
bool v0(U b,int t){return (val[id0(b)]>>t)&1;}
vector<array<U,3>> moves(U b,int t){
    int a[W];
    for(int i=0;i<W;i++){
        U q=b&col[i];
        a[i]=q?(63-__builtin_clzll(q))/W+1:0;
    }
    vector<array<U,3>> out;
    for(int k=1;k<=3;k++){
        if((t==0&&k==3)||(t==1&&k==1))continue;
        int c=4-k;
        for(int i=0;i+k<=W;i++){
            int y=*max_element(a+i,a+i+k);
            if(y+c>H)continue;
            U v=b;
            for(int j=y;j<y+c;j++)v|=((1ull<<k)-1)<<(W*j+i);
            array<U,3>s={v,~0ull,~0ull};
            for(int u=1;u<=2;u++){
                U rm=0;
                for(U l:lines)if((v&l)==l)rm|=l;
                if(!rm)break;
                v&=~rm;
                U z=0;
                for(int q=0;q<W;q++){
                    int n=__builtin_popcountll(v&col[q]);
                    for(int j=0;j<n;j++)z|=1ull<<(W*j+q);
                }
                v=z;s[u]=v;
            }
            if(s[2]!=~0ull)for(U l:lines)assert((v&l)!=l);
            out.push_back(s);
        }
    }
    return out;
}
pair<U,int> play(array<U,3> s,int r){
    int u=0;
    while(u<2&&u<r&&s[u+1]!=~0ull)u++;
    return {s[u],r-u};
}
int main(){
    for(int i=0;i<W;i++){
        p[i]=1<<(3*i);U c=0;
        for(int j=0;j<H;j++)c|=1ull<<(W*j+i);
        col.push_back(c);
    }
    for(int j=0;j<H;j++)for(int i=0;i<=W-4;i++)lines.push_back(15ull<<(W*j+i));
    for(int i=0;i<W;i++)for(int j=0;j<=H-4;j++){
        U l=0;for(int q=0;q<4;q++)l|=1ull<<(W*(j+q)+i);
        lines.push_back(l);
    }
    for(int id=0;id<N;id++){
        int a[W];for(int i=0;i<W;i++)a[i]=(id>>(3*i))&7;
        bool L=false,R=true;
        for(int k=1;k<=3;k++){
            int c=4-k;
            for(int i=0;i+k<=W;i++){
                int m=*min_element(a+i,a+i+k)-c;
                if(m<0)continue;
                int z=id;for(int j=i;j<i+k;j++)z+=(m-a[j])*p[j];
                if(k<3&&(val[z]&2))L=true;
                if(k>1&&!(val[z]&1))R=false;
            }
        }
        val[id]=L+2*R;
    }
    cout<<"empty r0 flags="<<(int)val.back()<<endl;
    assert(val.back()==3);
    for(int i=0;i<CN;i++){
        U b=0;
        for(int j=0;j<W;j++)for(int y=0;y<((i>>(2*j))&3);y++)b|=1ull<<(W*y+j);
        cb[i]=b;ci[b]=i;
    }
    vector<vector<vector<int>>> rules(CN);
    for(int i=0;i<CN;i++){
        U b=cb[i];
        for(auto s:moves(b,1))for(int r=1;r<=5;r++){
            auto [q,k]=play(s,r);
            if(!k){if(!v0(q,0))rules[i].push_back({});continue;}
            vector<int> opts;bool done=false;
            for(auto t:moves(q,0)){
                auto [u,v]=play(t,k);
                if(!v){if(v0(u,1)){done=true;break;}}
                else{auto it=ci.find(u);if(it!=ci.end())opts.push_back(it->second);}
            }
            if(!done){
                sort(opts.begin(),opts.end());
                opts.erase(unique(opts.begin(),opts.end()),opts.end());
                rules[i].push_back(move(opts));
            }
        }
    }
    vector<char> good(CN,1);int count=CN;
    for(int i=0;i<CN;i++)for(U l:lines)if((cb[i]&l)==l){good[i]=0;count--;break;}
    cout<<"stable C "<<count<<endl;assert(count==7312);
    for(int iter=0;;iter++){
        int gone=0;
        for(int i=0;i<CN;i++)if(good[i]){
            for(auto &opts:rules[i])if(none_of(opts.begin(),opts.end(),[&](int j){return good[j];})){
                good[i]=0;gone++;break;
            }
        }
        count-=gone;
        cout<<"iter "<<iter<<" good "<<count<<" empty R "<<(int)good[0]<<endl;
        if(!gone)break;
    }
    assert(count==6477&&good[0]);
    for(int r=0;r<=3;r++){
        auto [first,k]=play(moves(0,0).front(),r);
        assert(!k?v0(first,1):(ci.count(first)&&good[ci[first]]));
        cout<<"empty L r "<<r<<" V0 verified"<<endl;
    }
}
