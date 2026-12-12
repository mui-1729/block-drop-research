// g++ -O3 -std=c++17 verify_two_phase_immediate_clear_endpoints.cpp -o verify
// ./verify 4 > endpoints4.txt
// ./verify 5 > endpoints5.txt
#define main recognition_main
#include "verify_two_phase_square_multiwidth_recognition.cpp"
#undef main
int main(int argc,char**argv){
 assert(argc==2);n=atoi(argv[1]);assert(n==4||n==5);init();for(int c=0;c<nc;c++)zv(c);
 vector<optional<pair<int,int>>> num(prof.size());
 for(int i=0;i<(int)prof.size();i++)for(int k=0;k<K;k++){
  auto c=prof[i][k];if(c.a==c.b&&c.ai&&c.bi){assert(!num[i]);num[i]=pair(c.a,k);}
 }
 long long stable=0,both=0,im=0,dominant=0,hot=0,cold=0,number=0,up=0,star=0,coldzero=0;
 map<tuple<int,int,int,int>,long long> freq;map<tuple<int,int,int,int>,U> example;
 for(U b=0;b<(1u<<(n*n));b++){
  if(del(b))continue;stable++;
  auto &ms=ml[code(b)];int p=0;for(auto m:ms)p|=m.p;
  if(p!=3)continue;both++;
  vector<ID>L,R;bool ok=true;
  for(auto m:ms){U e=b|m.bits;U d=del(e);if(!d){ok=false;break;}
   ID z=zv(code(compact(e&~d)));if(m.p&1)L.push_back(z);if(m.p&2)R.push_back(z);
  }
  if(!ok)continue;im++;
  auto best=[&](vector<ID>&v,bool left)->optional<pair<int,int>>{
   for(ID z:v){if(!num[z])continue;auto [q,k]=*num[z];bool yes=true;
    for(ID w:v){auto c=prof[w][k];if(!(left?leq(c,q):geq(c,q))){yes=false;break;}}
    if(yes)return num[z];}return {};
  };
  auto a=best(L,true),c=best(R,false);if(!a||!c)continue;
  dominant++;auto [x,u]=*a;auto [y,v]=*c;auto t=tuple(x,u,y,v);freq[t]++;example[t]=b;
  if(x>y)hot++;else if(x<y)number++;else{cold++;if(u==0&&v==0)star++;else if(u&&v)coldzero++;else up++;}
 }
 cout<<"n "<<n<<" stable "<<stable<<" both "<<both<<" all immediate "<<im<<" dominant "<<dominant<<" hot "<<hot<<" numbergap "<<number<<" equalcenter "<<cold<<" star "<<star<<" up/down "<<up<<" zero "<<coldzero<<endl;
 if(n==4)assert(stable==41503&&both==10877&&im==4333&&dominant==80&&hot==8&&number==0&&cold==72&&star==42&&up==0&&coldzero==30&&freq.size()==8);
 else assert(stable==14089479&&both==5066815&&im==2516302&&dominant==41889&&hot==2225&&number==2425&&cold==37239&&star==30679&&up==0&&coldzero==6560&&freq.size()==35);
 for(auto [t,c]:freq){auto [x,u,y,v]=t;U b=example[t];cout<<x<<" "<<u<<" | "<<y<<" "<<v<<" count "<<c<<" example";for(int i=0;i<n;i++)cout<<" "<<((b>>(n*i))&mask);cout<<endl;}
}
