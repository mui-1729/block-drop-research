// Reproduce high-budget strict order, canonical forms and context checks.
// g++ -O3 -std=c++17 verify_two_phase_nimber_square_obstruction.cpp -o verify && ./verify
#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;
int rev(int b){return ((b&15)<<12)|((b&240)<<4)|((b>>4)&240)|(b>>12);}
int canon(int b){return min(b,rev(b));}
int top(int v){return v?32-__builtin_clz(v):0;}
int clearb(int b){
    int d=0;
    for(int i=0;i<4;i++)if(((b>>(4*i))&15)==15)d|=15<<(4*i);
    int a=(b&(b>>4)&(b>>8)&(b>>12))&15;
    d|=a*0x1111;
    if(!d)return -1;
    int c=0;
    for(int i=0;i<4;i++)c|=((1<<__builtin_popcount(((b&~d)>>(4*i))&15))-1)<<(4*i);
    return c;
}
struct Node{vector<U> c[2];};
vector<Node> nodes;
unordered_map<U,U> ids;
U get(int b,int r){
    if(!r){
        int c=0;
        for(int i=0;i<4;i++)c|=((1<<top((b>>(4*i))&15))-1)<<(4*i);
        b=c;
    }
    b=canon(b);U key=b+(r<<16);
    auto it=ids.find(key);if(it!=ids.end())return it->second;
    U id=nodes.size();ids[key]=id;nodes.emplace_back();
    for(int p=0;p<2;p++){
        vector<U> ch;
        for(int w=1+p;w<=2+p;w++)for(int i=0;i+w<=4;i++){
            int h=4-w,t=0;
            for(int j=i;j<i+w;j++)t=max(t,top((b>>(4*j))&15));
            if(t+h>4)continue;
            int e=b;
            for(int j=i;j<i+w;j++)e|=((1<<h)-1)<<(t+4*j);
            int rr=r;
            while(rr){int c=clearb(e);if(c<0)break;e=c;rr--;}
            ch.push_back(get(e,rr));
        }
        sort(ch.begin(),ch.end());ch.erase(unique(ch.begin(),ch.end()),ch.end());
        nodes[id].c[p]=move(ch);
    }
    return id;
}
vector<uint8_t> memo;
size_t N,calls=0;
bool le(U a,U b){
    if(a==b)return true;
    size_t key=(size_t)a*N+b;auto m=memo[key];
    if(m)return m==2;
    calls++;
    for(U c:nodes[a].c[0])if(le(b,c)){memo[key]=1;return false;}
    for(U c:nodes[b].c[1])if(le(c,a)){memo[key]=1;return false;}
    memo[key]=2;return true;
}
// Canonicalize by domination and reversible option bypassing.
map<pair<vector<U>,vector<U>>,U> intern;
vector<U> cf;
U mk(vector<U>a,vector<U>b){
    auto k=make_pair(a,b);auto it=intern.find(k);
    if(it!=intern.end())return it->second;
    U id=nodes.size();assert(id<N);nodes.emplace_back();
    nodes[id].c[0]=move(a);nodes[id].c[1]=move(b);intern[k]=id;return id;
}
void prune(vector<U>&a,int p){
    sort(a.begin(),a.end());a.erase(unique(a.begin(),a.end()),a.end());
    for(size_t i=0;i<a.size();){
        bool bad=false;
        for(size_t j=0;j<a.size();j++)
            if(i!=j&&(p?le(a[j],a[i]):le(a[i],a[j]))){bad=true;break;}
        if(bad)a.erase(a.begin()+i);else i++;
    }
}
U reduce(U orig,vector<U> a,vector<U> b){
    vector<U> c[2]={move(a),move(b)};
    for(int p=0;p<2;p++)while(true){
        prune(c[p],p);bool changed=false;
        for(size_t i=0;i<c[p].size()&&!changed;i++)
            for(U j:nodes[c[p][i]].c[1-p])if(p?le(orig,j):le(j,orig)){
                c[p].erase(c[p].begin()+i);
                for(U k:nodes[j].c[p])c[p].push_back(k);
                changed=true;break;
            }
        if(!changed)break;
    }
    return mk(c[0],c[1]);
}
U canonical(U a){
    if(cf[a]!=UINT32_MAX)return cf[a];
    vector<U> c[2];
    for(int p=0;p<2;p++)for(U b:nodes[a].c[p])c[p].push_back(canonical(b));
    return cf[a]=reduce(a,move(c[0]),move(c[1]));
}
map<U,int> bd;
int birth(U a){
    if(bd.count(a))return bd[a];
    int b=0;for(int p=0;p<2;p++)for(U c:nodes[a].c[p])b=max(b,birth(c)+1);
    return bd[a]=b;
}
void visit(U a,set<U>&out){
    if(!out.insert(a).second)return;
    for(int p=0;p<2;p++)for(U c:nodes[a].c[p])visit(c,out);
}
// Direct outcome recurrence with m up components, a nimber k,
// and optionally one signed H_S. Left-winning bit.
int K=8,M=14,sgn=1;
vector<int> S;
vector<uint8_t> wmem;
bool W(U a,int m,int k,int h,int p){
    size_t key=((((size_t)a*(M+1)+m)*K+k)*2+h)*2+p;
    int z=wmem[key];if(z)return z==2;
    bool target=p==0,ans=!target;
    auto test=[&](U b,int mm,int kk,int hh){return W(b,mm,kk,hh,1-p)==target;};
    for(U b:nodes[a].c[p])if(test(b,m,k,h)){ans=target;goto done;}
    if(m&&test(a,m-1,k^p,h)){ans=target;goto done;}
    for(int j=0;j<k;j++)if(test(a,m,j,h)){ans=target;goto done;}
    if(h){
        if((p==0)==(sgn==1)){if(test(a,m,k,0)){ans=target;goto done;}}
        else for(int j:S)if(test(a,m,k^j,0)){ans=target;goto done;}
    }
    done:wmem[key]=1+ans;return ans;
}
int main(){
    U a=get(0x1000,15),b=get(0x0100,15);
    size_t orig=nodes.size();assert(orig==3577);
    N=orig*2+100;memo.resize(N*N);
    assert(!le(a,b)&&le(b,a));
    cout<<"strict order, comparisons "<<calls<<endl;
    assert(calls==4620035);
    cf.resize(orig,UINT32_MAX);
    U ca=canonical(a),cb=canonical(b);
    assert(le(a,ca)&&le(ca,a)&&le(b,cb)&&le(cb,b));
    assert(!le(ca,cb)&&le(cb,ca));
    set<U> sa,sb;visit(ca,sa);visit(cb,sb);
    assert(birth(ca)==35&&birth(cb)==37&&sa.size()==474&&sb.size()==582);
    cout<<"canonical birthdays "<<birth(ca)<<","<<birth(cb)
        <<"; DAG sizes "<<sa.size()<<","<<sb.size()<<endl;
    wmem.resize(orig*(M+1)*K*4);
    vector<int> expected={6,6,7,5,6,5,6,5,6,5,6,5,6,5,6,5};
    for(U x:{a,b}){
        vector<int> t;
        for(int k=0;k<8;k++)for(int p:{1,0}){
            int z=-1;for(int m=0;m<=M;m++)if(!W(x,m,k,0,p))z=m;
            assert(W(x,M,k,0,p));t.push_back(z);
        }
        assert(t==expected);
    }
    cout<<"identical threshold signature, all checked"<<endl;
    int checked=0;
    for(int mask=0;mask<128;mask++){
        if(mask&&__builtin_popcount(mask)<2)continue;
        S.clear();for(int j=1;j<8;j++)if(mask>>(j-1)&1)S.push_back(j);
        for(int sign:{1,-1}){
            sgn=sign;fill(wmem.begin(),wmem.end(),0);
            for(int m=0;m<=M;m++)for(int k=0;k<K;k++)for(int p=0;p<2;p++){
                bool x=W(a,m,k,mask!=0,p),y=W(b,m,k,mask!=0,p);
                assert(x==y);checked++;
            }
        }
    }
    assert(checked==58080);
    cout<<"no distinction in "<<checked<<" context-turn conditions"<<endl;
}
