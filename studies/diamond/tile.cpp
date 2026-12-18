#ifdef NDEBUG
#error Keep assert checks enabled.
#endif
#include<bits/stdc++.h>
using namespace std;
struct Tile{
 int a,b,d,t;
 vector<pair<int,int>> q;
 void load(istream& f){
  f>>a>>b>>d>>t;assert(f);
  for(int u=-a;u<=a;u++){
   string s;f>>s;assert(f&&int(s.size())==b+1-(u&1));
   int v=-b+(u&1);
   for(char c:s){
    if(c=='#')q.emplace_back(u,v);
    else assert(c=='.');
    v+=2;
   }
  }
 }
 void verify(int k){
  assert(!(a%2)&&!(b%2)&&a>=6&&b>=6);
  int m=(a+b)/2+2,w=2*m+1;
  vector<char> board(w*w,0);
  int outer=0;
  for(auto [u,v]:q){
   assert(abs(u)<=a&&abs(v)<=b&&((u-v)%2)==0);
   int x=m+(u+v)/2,y=m+(u-v)/2;
   int p=y*w+x;assert(!board[p]);board[p]=1;
   if(abs(u)>a-3||abs(v)>b-3){
    assert((u==-a&&v==0)||(u==-a+1&&v==-1)||(u==-a+2&&v==0));outer++;
   }
  }
  assert(outer==3);
  int start=(m-a/2)*(w+1);
  vector<int> order{start};board[start]=0;int dist=0,last=0,peak=0;
  for(int i=0;i<order.size();dist++){
   int end=order.size();last=end-i;peak=max(last,peak);
   for(;i<end;i++)for(int delta:{1,-1,w,-w}){
    int r=order[i]+delta;
    if(board[r]){order.push_back(r);board[r]=0;}
   }
  }
  cout<<k<<" "<<a<<" "<<b<<" cells "<<q.size()<<" reachable "<<order.size()<<" distance "<<dist-1<<" last "<<last<<" peak "<<peak<<" nominal "<<2*a*b<<" fiveT-minus-area "<<5*last-2*a*b<<" density "<<setprecision(12)<<last/(2.*a*b)<<endl;
  assert(order.size()==q.size()&&last==t&&dist==d+1);
 }
 void grow(){
  vector<pair<int,int>>z;
  for(auto [u,v]:q)if(u!=-a){z.emplace_back(v,u+a);z.emplace_back(v,-u-a);}
  for(int i=-b;i<=-2;i++)z.emplace_back(i,-(i&1));
  d+=b-2;t*=2;
  q.swap(z);a*=2;swap(a,b);
 }
};
int main(int argc,char**argv){
 Tile z;z.load(cin);
 for(int i=0;i<=atoi(argv[1]);i++){
  if(i)z.grow();
  z.verify(i);
 }
}
