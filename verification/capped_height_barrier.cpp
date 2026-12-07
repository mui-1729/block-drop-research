#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>
#include <limits>
#include <stdexcept>
#include <string>
using namespace std;
// Bit 0: Left wins with Left to move; bit 1: Left wins with Right to move.
// In capped mode, digit K denotes every integer >= K. In exact mode, K is exact.
int main(int argc,char** argv){
 int w=argc>1?stoi(argv[1]):5,K=argc>2?stoi(argv[2]):10;
 bool exact=argc>3 && string(argv[3])=="exact";
 if(w<1||K<3) throw invalid_argument("w>=1, K>=3 required");
 size_t B=K+1,n=1;vector<size_t> p(w);
 for(int i=0;i<w;i++){p[i]=n;if(n>numeric_limits<size_t>::max()/B)throw overflow_error("state count");n*=B;}
 vector<uint8_t> win(n,0);vector<int>a(w);vector<size_t> failed(K+1,0);
 int minbad=-1;size_t witness=0;size_t count=0;
 for(size_t id=0;id<n;id++){
   size_t z=id;int mincoord=K;for(int i=0;i<w;i++){a[i]=z%B;z/=B;mincoord=min(mincoord,a[i]);}
   // Every successor either has smaller id or equals id (only under saturation).
   bool l0=false,l1=false,r0=true,r1=false;
   for(int len=1;len<=3;len++){
     int cost=4-len;
     for(int i=0;i+len<=w;i++){
       int m=K;size_t coef=0,removed=0;
       for(int j=i;j<i+len;j++){m=min(m,a[j]);coef+=p[j];removed+=a[j]*p[j];}
       if(m<cost)continue;
       size_t base=id-removed; int lo=m-cost,hi=(!exact&&m==K)?K:lo;
       bool l_ok=true,r_ok=true,self=false;
       for(int v=lo;v<=hi;v++){
         size_t dest=base+v*coef;
         if(dest==id){self=true;continue;}
         if(dest>id)throw logic_error("invalid successor order");
         if(!(win[dest]&2))l_ok=false;
         if(!(win[dest]&1))r_ok=false;
       }
       if(len!=3&&l_ok){if(self)l1=true;else l0=true;}
       if(len!=1){r0=r0&&r_ok;r1=r1||self;}
     }
   }
   // Greatest fixed point of the two Boolean equations. Concrete moves always
   // decrease the sum, so even a self-loop in the abstraction is sound.
   bool l=true,r=true;
   for(;;){bool nl=l0||(l1&&r),nr=r0&&(!r1||l);if(nl==l&&nr==r)break;l=nl;r=nr;}
   win[id]=l+2*r;count+=int(l)+int(r);
   if(win[id]!=3){for(int m=0;m<=mincoord;m++)failed[m]++;if(mincoord>minbad){minbad=mincoord;witness=id;}}
 }
 cout<<"w="<<w<<" K="<<K<<" mode="<<(exact?"exact":"capped")<<" abstract vectors="<<n<<" certified turn-states="<<count<<"\n";
 cout<<"threshold: uncertified vectors\n";for(int m=0;m<=K;m++)cout<<m<<":"<<failed[m]<<" ";cout<<"\n";
 if(minbad<K)cout<<"Barrier upper bound: "<<minbad+1<<"\n";else cout<<"No barrier certified at this cap.\n";
 if(minbad>=0){cout<<"largest-minimum uncertified vector: (";size_t z=witness;for(int i=0;i<w;i++){if(i)cout<<",";cout<<z%B;z/=B;}cout<<") flags="<<int(win[witness])<<"\n";}
}
