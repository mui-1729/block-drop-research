// g++ -O3 -std=c++17 verify_two_phase_epoch_up_strength.cpp -o verify
// ./verify 4; ./verify 5
#define main recognition_main
#include "verify_two_phase_square_multiwidth_recognition.cpp"
#undef main
vector<int8_t> mem,gm;vector<uint8_t> stable;
// Bit 0: E (all pre-clear nodes have both sides).
// Bit 1: P (one F option and all U options qualify).
int mark(U b){
 int8_t &z=mem[b];if(z!=-1)return z;auto &ms=ml[code(b)];
 int sides=0;bool all=true,exists=false,forall=true;int f=n==5?1:2,u=3-f;
 for(auto m:ms){sides|=m.p;U e=b|m.bits;int d=stable[e]?mark(e):3;
  all&=bool(d&1);if(m.p&f)exists|=bool(d&2);if(m.p&u)forall&=bool(d&2);
 }
 return z=int(sides==3&&all)+2*int(exists&&forall);
}
bool goodE(U b){
 int8_t &z=gm[b];if(z!=-1)return z;int sides=0;
 for(auto m:ml[code(b)]){
  sides|=m.p;U e=b|m.bits;
  if(stable[e]){if(!goodE(e))return z=0;}
  else{
   while(auto d=del(e))e=compact(e&~d);
   bool three=false,two=false;
   for(int i=0;i<n;i++){int x=top[(e>>(n*i))&mask];three|=x==3;two|=x==2;}
   if(!three&&two)return z=0;
  }
 }return z=(sides==3);
}
int main(int argc,char**argv){
 assert(argc==2);n=atoi(argv[1]);assert(n==4||n==5);init();
 int sz=1<<(n*n);stable.resize(sz);mem.assign(sz,-1);gm.assign(sz,-1);
 for(U b=0;b<(U)sz;b++)stable[b]=!del(b);
 long long ct[4]={},im=0,eg=0;set<U>S,D;vector<U>todo;
 for(int c=0;c<nc;c++){U b=fromcode(c);if(stable[b])S.insert(b),D.insert(b),todo.push_back(b);}
 for(size_t i=0;i<todo.size();i++)for(auto m:ml[code(todo[i])]){
  U e=todo[i]|m.bits;if(stable[e]&&D.insert(e).second)todo.push_back(e);
 }
 for(U b=0;b<(U)sz;b++)if(stable[b]){
  int x=mark(b);ct[x]++;
  if(x&1){bool a=true;for(auto m:ml[code(b)])a&=!stable[b|m.bits];im+=a;}
  if(n==4&&goodE(b)){assert(x&1);eg++;}
 }
 int cS[4]={},cD[4]={};for(U b:S)cS[mark(b)]++;for(U b:D)cD[mark(b)]++;
 cout<<n<<" all ";for(auto x:ct)cout<<x<<" ";cout<<" immediate "<<im<<" S ";
 for(auto x:cS)cout<<x<<" ";cout<<" D ";for(auto x:cD)cout<<x<<" ";cout<<" goodE "<<eg<<endl;
 if(n==4)assert(ct[0]==32216&&!ct[1]&&ct[2]==4403&&ct[3]==4884&&im==4333&&eg==1218&&cS[2]==54&&cS[3]==121&&cD[2]==152&&cD[3]==243);
 else assert(ct[0]==7201877&&!ct[1]&&ct[2]==3677772&&ct[3]==3209830&&im==2516302&&cS[0]==185&&cS[3]==434&&cD[2]==136&&cD[3]==2368);
}
