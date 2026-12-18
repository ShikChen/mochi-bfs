#include<bits/stdc++.h>
#include<immintrin.h>
using namespace std;
using U=uint64_t;
using B=__m256i;
inline B touch(B a){
 B flip=_mm256_permute2x128_si256(a,a,1);
 B n=_mm256_alignr_epi8(flip,a,2);
 B s=_mm256_alignr_epi8(a,flip,14);
 return (_mm256_slli_epi16(a,1)|_mm256_srli_epi16(a,1))|
 (n&_mm256_set_epi64x(0x0000FFFFFFFFFFFFLL,-1,-1,-1))|(s&_mm256_set_epi64x(-1,-1,-1,0xFFFFFFFFFFFF0000LL));
}
inline B bit(int i){B a={};a[i>>6]=1ULL<<(i&63);return a;}
inline bool has(B a,int i){return (a[i>>6]>>(i&63))&1;}
inline int pc(B a){return __builtin_popcountll(a[0])+__builtin_popcountll(a[1])+__builtin_popcountll(a[2])+__builtin_popcountll(a[3]);}
inline bool nonempty(B a){return !_mm256_testz_si256(a,a);}
U seed=123;
inline U gen(){seed^=seed<<7;seed^=seed>>9;return seed;}
inline int rnd(int n){return uint32_t(gen())*1ull*n>>32;}
#include<bits/stdc++.h>
using namespace std;
const int W=1680, H=1680, N=W*H, step[4]={1,-1,W,-W};
short A[N];
int custom[25];int L[25],Bshift[25],TI[25],R,k0,H0,H1,S,CF,bad,collide,last,ort;
bool allowed[N];
inline int g(int u,int v){
 assert((u-v)%2==0);
 int y=H/2+(u-v)/2,x=W/2+(u+v)/2;
 assert(y>0&&x>0&&y<H-1&&x<W-1);
 return y*W+x;
}
void add(int u,int v,int t){
 int p=g(u,v);
 if(A[p]>=0)collide++;
 A[p]=t;
 for(int d:step)if(A[p+d]>=0&&abs(A[p+d]-t)!=1)bad++;
}
void tree(int u,int v,int k,int d){
 if(k==0)return;
 for(int i:{-1,1}){
   int t=TI[k],b=Bshift[k],n=L[k]-Bshift[k-1];
   int x=u,y=v;
   for(int z=1;z<=n;z++){
    int f=z<=b?d:((z-b)%2?1:-1)*(ort==0?d:ort==1?-d:ort==2?i:-i);
    if(k%2)x+=i,y+=f;else y+=i,x+=f;
    add(x,y,--t);
   }
   assert(t==TI[k-1]);
   tree(x,y,k-1,i);
 }
}
int q0[N];
int n0,blocked,early,front,room,area,P,Q;
bool setup(int a,int b,int levels,int k,int m,int flag,int lastshift,int rule){
 P=a;Q=b;R=levels; k0=k;CF=m;ort=flag; TI[0]=k;Bshift[0]=lastshift;
 bad=collide=0;
 fill_n(A,N,-1);
 for(int j=1;j<=R;j++){
   L[j]=(j%2?P:Q)<<((j-1)/2);
   int len=L[j]-Bshift[j-1];
   int shift=rule==1?m:rule==2?int((j%2?Q:P)*m/100.*(1<<((j-1)/2))+.5):int(len*m/100.+.5);
   if(rule==3)shift=min(shift,2+(j-1)*2);
   shift=clamp(shift,2,max(2,len-1));if((shift-len)&1)shift--;
   if(shift<2)shift+=2;
   if(shift>len)return false;
   if(custom[j]){shift=custom[j];if(shift>len||shift<2||((len-shift)&1))return false;} Bshift[j]=shift;TI[j]=TI[j-1]+len;
 }
 H0=P*(1<<((R+1)/2));H1=Q*(1<<(R/2));
 area=2*H0*H1;
 if(H0+H1>=W-8)return false;
 int u=0,v=0;
 if(R%2)v=-Bshift[R];else u=-Bshift[R];
 S=g(u-((u-v)&1),v);u-=((u-v)&1);
 add(u,v,TI[R]);tree(u,v,R,1);
 if(bad||collide)return false;
 if(R%2!=0)return false;
 // Bring a single signal to the split on the u-axis.
 int ex=TI[R]+H0+u;
 for(int j=-H0;j<u;j++)add(j,j%2,ex-H0-j);
 if(bad||collide)return false;
 TI[R]=ex;S=g(-H0,0);
 
 int x0=0,y0=0;
 for(int p=0;p<N;p++)if(A[p]>=0){
    int y=p/W-H/2,x=p%W-W/2;
    int q=x+y,r=x-y;
    if((abs(q)>H0-3||abs(r)>H1-3)&& !(q<=-H0+2&&q>=-H0&&r==q%2))A[p]=-1;
 }
 vector<int>q{S};vector<bool>seen(N);seen[S]=1;
 for(int i=0;i<q.size();i++)for(int d:step)if(!seen[q[i]+d]&&A[q[i]+d]>=0&&A[q[i]+d]==A[q[i]]-1)seen[q[i]+d]=1,q.push_back(q[i]+d);
 for(int i=0;i<N;i++)if(!seen[i])A[i]=-1;
 
 blocked=early=front=room=n0=0;
 fill_n(allowed,N,0);
 for(int i=-H0;i<H0;i++)for(int j=-H1;j<H1;j++)if(!((x0+i+y0+j)&1)){
   int p=g(x0+i,y0+j);
   allowed[p]=abs(i)<=H0-3&&abs(j)<=H1-3;
   int mx=-1;for(int d:step)mx=max(mx,int(A[p+d]));
   bool white=(((p/W+p%W+S/W+S%W+TI[R])&1)==0);
   if(A[p]>=k){
     early++;if(A[p]==k)front++;
     if(white)blocked++;
   }else if(mx>=k){
     if(white)blocked++;
   }else if(white)room++;
 }
 return front>=(1<<R)*.93;
}
void dump(string file){
 ofstream f(file,ios::binary);f.write((char*)A,sizeof A);f.write((char*)allowed,sizeof allowed);
}
const int M=52;
B bits[256], mut[256][14],inner[256];
struct Search{
 B cand[M], outside[M], required[M], start, init, use, orig[M], levels[M], possible;
 int h,ini,loc;
 int flips[256],k;
 bool movable(int p){return p/W>=loc/W&&p/W<loc/W+16&&p%W>=loc%W&&p%W<loc%W+16;}
 void setup(int pos,int high){
   loc=pos;h=high;
   memset(cand,0,sizeof cand);memset(outside,0,sizeof outside);memset(required,0,sizeof required);
   memset(orig,0,sizeof orig);
   start=use=init=possible=B{};k=ini=0;
   for(int i=0;i<256;i++){
    int p=loc+(i>>4)*W+i%16,t=A[p];
    B b=bits[i];if(!allowed[p])continue;
    if(t>=h){if(t==h)start|=b;continue;}
    if(t>=0)orig[t]|=b;
    if(t>=3)init|=b;
    if(t==0)ini++;
    int mn=0,mx=h-1;
    for(int d:step){
     int q=p+d,v=A[q];if(v<0)continue;
     if(movable(q)){if(v>h)mx=-1;continue;}
     mn=max(mn,v-1);mx=min(mx,v+1);
     if(v>=1&&v<=h)outside[v-1]|=b;
     bool needs=v+1==t;
     if(needs)for(int e:step)if(e!=-d&&A[q+e]==t)needs=false;
     if(needs){required[t]|=b;mn=mx=t;}
    }
    for(int j=mn;j<=mx;j++)cand[j]|=b;
   }
   B a=start;
   for(int t=h-1;t>=3;t--){
    a=(touch(a)|outside[t])&cand[t];possible|=a;
   }
   B req={};
   for(int t=h-1;t>=0;t--)req|=required[t];
   possible&=~req;
   for(int i=0;i<256;i++)if(has(possible,i))flips[k++]=i;
 }
 template<bool save=false> inline int score(B mask){
   B p=start,u={},bad={};
   for(int t=h-1;t>=3;t--){
     B f=touch(p)|outside[t];
     p=f&cand[t]&mask&~u;
     u|=f; bad|=required[t]&~p;
     if(save)levels[t]=p;
   }
   for(int t=2;t>=0;t--){
     B f=touch(p)|outside[t];
     p=f&cand[t]&~u;
     u|=f;bad|=required[t]&~p;
     if(save)levels[t]=p;
   }
   if(nonempty(bad))return -1;
   return pc(p);
 }
 int flush(B b,int best,bool ties){
   if(best==ini&&!ties)return 0;
   assert(score<true>(b)==best);
   for(int i=0;i<256;i++){
    int p=loc+(i>>4)*W+i%16;if(A[p]>=h)continue;
    A[p]=-1;
    for(int t=h-1;t>=0;t--)if(has(levels[t],i)){A[p]=t;break;}
   }
   return best-ini;
 }
 int optimize(int steps,int kind){
   if(!k)return 0;
   B opt=init;
   int best=score(init);
   if(best<ini){cerr<<"bad "<<ini<<" "<<best<<" "<<loc<<endl;abort();}
   B m=init^(possible& B{(long long)gen(),(long long)gen(),(long long)gen(),(long long)gen()} &~init &~(orig[2]|orig[1]|orig[0]));
   m=init;
   int cur=best;
   double heat=(kind==0?.18:kind==1?.40:kind==2?.64:1.0);
   double prob[10]={};
   for(int j=0;j<steps;j++){
      if((j&63)==0)for(int i=1;i<10;i++)prob[i]=4294967296.*exp(-i/(.03+heat*(steps-j)/steps));
      int x=flips[rnd(k)],style=rnd(16);
      B b=m^bits[x];
      if(style>=8&&style<13)b^=bits[flips[rnd(k)]];
      if(style>=13)b^=mut[x][rnd(14)]&possible;
      int z=score(b);
      if(z<0)continue;
      if(z>=cur||(cur-z<10&&(uint32_t)gen()<prob[cur-z])){
        cur=z;m=b;
        if(z>best||(z==best&&rnd(6)==0))best=z,opt=b;
      }
   }
   return flush(opt,best,rnd(3)==0);
 }
};
void load(string s){ifstream f(s,ios::binary);f.read((char*)A,sizeof A);assert(f);}
void save(string s){ofstream f(s,ios::binary);f.write((char*)A,sizeof A);}
int verify(){
 int z=0;
 for(int p=W+1;p<N-W;p++)if(A[p]>=0){
   z+=!A[p];
   bool pa=A[p]==TI[R]&&p==S;
   for(int d:step){int a=A[p+d];assert(a<0||abs(a-A[p])==1);pa|=a==A[p]+1;}
   if(!pa){cerr<<"no parent "<<p<<" "<<A[p]<<endl;abort();}
 }
 return z;
}
void initialize(){
 for(int i=0;i<256;i++)bits[i]=bit(i);
 for(int i=0;i<256;i++){
   B a=touch(bit(i));
   for(int j=0;j<256;j++)assert(has(a,j)==(abs(i/16-j/16)+abs(i%16-j%16)==1));
   for(int j=0;j<14;j++){
    B b=j>=8?touch(a)|a:a;
    mut[i][j]=b & B{(long long)gen(),(long long)gen(),(long long)gen(),(long long)gen()};
   }
 }
}

int scorecheck(int h,int num,int iter,int mode){
 Search m;
 int rad=(H0+H1)/2+6;
 int ans=count(A,A+N,0);
 for(int rep=0;rep<num;rep++){
  int rise=0;
  int jump=rep==0?11:9;
  vector<int> v;
  for(int i=H/2-rad-6+rnd(jump);i<H/2+rad;i+=jump)for(int j=W/2-rad-6+rnd(jump);j<W/2+rad;j+=jump){
    int p=i*W+j;
    if(!allowed[p]&&!allowed[p+15]&&!allowed[p+15*W]&&!allowed[p+15*W+15]&&!allowed[p+8*W+8])continue;
    v.push_back(p);
  }
  for(int i=v.size()-1;i>0;i--)swap(v[i],v[rnd(i+1)]);
  for(int p:v){
    int cutoff=h;
    if(rep&&mode)cutoff=max(7,h+(rnd(13)-4));
    m.setup(p,cutoff);rise+=m.optimize(iter,rnd(4));
  }
  ans+=rise;assert(verify()==ans);
 }
 return ans;
}
int main(int argc,char**argv){
 initialize();
 int n=atoi(argv[1]),reps=atoi(argv[2]),I=atoi(argv[3]),mode=atoi(argv[4]),a,b,m,o,ls,rule,h;
 while(cin>>a>>b>>m>>o>>ls>>rule>>h){
  seed=argc>6?atoi(argv[6]):334725;for(int j=1;j<=5;j++)cin>>custom[j];
  if(!setup(a,b,n,h,m,o,ls,rule))continue;
  int ans=scorecheck(h,reps,I,mode);
  cout<<a<<" "<<b<<" "<<m<<" "<<o<<" "<<ls<<" "<<rule<<" "<<h<<" "<<ans<<" "<<area<<" "<<1.*ans/area<<" "<<TI[n]<<" "<<double(blocked)/area<<" "<<clock()/1e6;for(int j=1;j<=5;j++)cout<<" "<<custom[j];cout<<endl;
  if(argc>5){
     string name=argv[5];dump(name);
     ofstream out(name+".dat");out<<H0<<" "<<H1<<" "<<TI[R]<<" "<<ans<<endl;
     for(int u=-H0;u<=H0;u++){
      for(int v=-H1+(u&1);v<=H1;v+=2)out<<(A[g(u,v)]<0?'.':'#');out<<"\n";
     }
   }
 }
}
