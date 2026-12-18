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
const int W=3072, H=3072, N=W*H, step[4]={1,-1,W,-W};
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
const int K=20000,INF=10000000;
struct Net{
 int head[K],to[9*K],nxt[9*K],c[9*K],n,e,lv[K],q[K],cur[K];
 int newv(){assert(n<K);head[n]=-1;return n++;}
 void init(){n=e=0;newv();newv();}
 void add(int u,int v,int w=INF){assert(e+2<=9*K);
  to[e]=v;nxt[e]=head[u];head[u]=e;c[e++]=w;
  to[e]=u;nxt[e]=head[v];head[v]=e;c[e++]=0;
 }
 bool bfs(){
  fill_n(lv,n,-1);lv[0]=0;q[0]=0;
  for(int i=0,z=1;i<z;i++){
   int u=q[i];cur[u]=head[u];
   for(int j=head[u];j!=-1;j=nxt[j])if(c[j]&&lv[to[j]]<0){
    int v=to[j];q[z++]=v;lv[v]=lv[u]+1;
   }
  }
  return lv[1]>=0;
 }
 int dfs(int u,int f){
  if(u==1)return f;
  int ret=0;
  for(int &j=cur[u];j!=-1;j=nxt[j])if(c[j]&&lv[to[j]]==lv[u]+1){
   int t=dfs(to[j],min(c[j],f-ret));
   ret+=t;c[j]-=t;c[j^1]+=t;
   if(ret==f)break;
  }
  return ret;
 }
 int run(){int f=0;while(bfs())f+=dfs(0,INF);return f;}
}net;
int ar[20000],br[20000],id[20000],nchanged;
mt19937 rng(1156831);


int ia[K],ib[K];
int splice(int x,int y,int x1,int y1,int sx,int sy,int rx,int ry,int shift=0){
 int R=2*rx+1,n=R*(2*ry+1),sz=0;
 assert(n<=K/2);
 net.init();
 int ds[]={-1,1,-R,R};
 for(int i=-ry,p=0;i<=ry;i++)for(int j=-rx;j<=rx;j++,p++){
  ar[p]=A[(y+i)*W+x+j]; br[p]=A[y1*W+x1+i*sy+j*sx];
  if(ar[p]==br[p]){
   id[p]=0; ia[p]=0;ib[p]=1;
  }else{
   id[p]=1;ia[p]=ar[p]<0?1:net.newv();ib[p]=br[p]<0?0:net.newv();
   if(ia[p]!=1&&ib[p]!=0)net.add(ia[p],ib[p]);
   if(abs(i)==ry||abs(j)==rx||max(ar[p],br[p])>=shift||!allowed[(y+i)*W+x+j]){
     if(ia[p]!=1)net.add(0,ia[p]);
     if(ib[p])net.add(0,ib[p]);
   }
   if(ar[p]==0)net.add(0,ia[p],1);
   if(br[p]==0)net.add(ib[p],1,1);
  }
 }
 for(int p=0;p<n;p++){
  bool wall=p<R||p>=n-R||p%R==0||(p+1)%R==0;
  if(!id[p] && ar[p]<0)continue;
  if(!id[p]&&!id[p-R*(p>=R)]&&!id[p+R*(p<n-R)]&&!id[p+(p+1<n)]&&!id[p-(p>0)])continue;
  int pa=-1,pb=-1;bool fa=ar[p]<0,fb=br[p]<0;
  if(wall||ar[p]==TI[::R]){if(ar[p]==TI[::R])fa=true;
   int ap=(y+p/R-ry)*W+x+p%R-rx;
   if((p<R&&A[ap-W]==ar[p]+1)||(p>=n-R&&A[ap+W]==ar[p]+1)
     ||(p%R==0&&A[ap-1]==ar[p]+1)||((p+1)%R==0&&A[ap+1]==ar[p]+1))fa=true;
   if(!id[p]&&fa)continue;
  }
  for(int d:ds){
   int q=p+d;
   if(q<0||q>=n||(d==1&&q%R==0)||(d==-1&&p%R==0))continue;
   if(id[p]&&ar[p]>=0&&br[q]>=0&&abs(ar[p]-br[q])!=1)net.add(ia[p],ib[q]);
   if(!fa&&ar[q]==ar[p]+1){if(!id[q])fa=true;else if(pa<0||rnd(2))pa=ia[q];}
   if(!fb&&br[q]==br[p]+1){if(!id[q])fb=true;else if(pb<0||rnd(2))pb=ib[q];}
  }
  if(id[p]){
   if(!fa){assert(pa>=0);net.add(ia[p],pa);}
   if(!fb)net.add(pb>=0?pb:0,ib[p]);
  }else if(!fa&&!fb) {
    assert(pa>0);
    net.add(pb>0?pb:0,pa);
  }
 }
 net.run();
 int gain=0;
 for(int p=0;p<n;p++)if(id[p]&&net.lv[ia[p]]<0){
   int v=net.lv[ib[p]]<0?br[p]:-1;
   if(v==ar[p])continue;
   assert(p>=R&&p<n-R&&p%R&&(p+1)%R);
   gain+=(v==0)-(ar[p]==0);
   A[(y+p/R-ry)*W+x+p%R-rx]=v;nchanged++;
 }
 assert(gain>=0);
 return gain;
}

void out(string name){
 int ans=verify();dump(name);
 ofstream o(name+".dat");o<<H0<<" "<<H1<<" "<<TI[R]<<" "<<ans<<endl;
 for(int u=-H0;u<=H0;u++){
  for(int v=-H1+(u&1);v<=H1;v+=2)o<<(A[g(u,v)]<0?'.':'#');o<<"\n";
 }
}
void readfile(string name){
 ifstream f(name+".dat");
 R=10;
 int ans;f>>H0>>H1>>TI[R]>>ans;
 assert(f);
 S=g(-H0,0);
 fill_n(A,N,-1);fill_n(allowed,N,false);
 area=H0*H1*2;
 for(int u=-H0;u<=H0;u++){
  for(int v=-H1+(u&1);v<=H1;v+=2){
   int p=g(u,v);
   char c;f>>c;if(c=='#')A[p]=-2;
   allowed[p]=abs(u)<=H0-3&&abs(v)<=H1-3;
  }
 }
 vector<int>q{S};A[S]=TI[R];
 for(int i=0;i<q.size();i++)for(int d:step){
  int z=q[i]+d;if(A[z]==-2)q.push_back(z),A[z]=A[q[i]]-1;
 }
 assert(verify()==ans);
}
int main(int argc,char**argv){
 initialize();readfile(argv[1]);seed=atoi(argv[3]);rng.seed(seed);
 int n=atoi(argv[4]);P=H0/n;Q=H1/n;
 int u0=-(TI[R]%2^((P^(Q*0)^0)&0)); // derive offset from low-level junctions below
 int t0=atoi(argv[5]);
 vector<int>cnt(2*P);
 for(int p=W;p<N-W;p++)if(A[p]==t0){
    int x=p%W-W/2,y=p/W-H/2;
    cnt[(x+y+2*H0)%(2*P)]++;
 }
 u0=max_element(cnt.begin(),cnt.end())-cnt.begin()-P;
 if(abs(u0)>1)u0=0;
 if(argc>9)u0=atoi(argv[9]);
 cerr<<"origin "<<u0<<" P "<<P<<" Q "<<Q<<" initial "<<verify()<<" total "<<area<<endl;
 int prev=verify();
 for(int r=0;r<atoi(argv[6]);r++){
   int gain=0;nchanged=0;
   for(int k=0;k<atoi(argv[7]);k++){
     int su=rnd(2)?1:-1,sv=rnd(2)?1:-1;
     int i=(1+rnd(2*n-1))-n,j=(1+rnd(2*n-1))-n;
     int mod=2<<rnd(4);
     if((argc>10&&rnd(100)<atoi(argv[10]))){
       int z=rnd(4),dist=1+rnd(5);if(rnd(2)){
         if(z<2)i=(z==0?1:-1)*(n-dist);else j=(z==2?1:-1)*(n-dist);
       }else {
         int r=rnd(8),q= r<4?0:(r==4?n/2:r==5?-n/2:n/4*(rnd(7)-3));
         int v=rnd(11)-5;
         if(z<2)i=q+v;else j=q+v;
       }
     }
     if(mod>=n)mod=n/2;
     int x=su*i+mod*(rnd(2*n/mod)-n/mod),y=sv*j+mod*(rnd(2*n/mod)-n/mod);
     while(x>=n)x-=2*n;while(x<=-n)x+=2*n;
     while(y>=n)y-=2*n;while(y<=-n)y+=2*n;
     if(x==su*i&&y==sv*j&&su==1&&sv==1)continue;
     int u=P*i+u0,v=Q*j;
     int u1=P*x+u0,v1=Q*y;
     if((u+v)&1)u++,u1+=su;
     int z=g(u,v),z1=g(u1,v1);
     int a=14+rnd(17),b=14+rnd(17);
     int sx=su==sv?su:su*W,sy=su==sv?su*W:su;
     gain+=splice(z%W,z/W,z1%W,z1/W,sx,sy,a,b,20+rnd(35));
   }
   int now=verify();assert(now==prev+gain);int raw=now;
   if(atoi(argv[8])&&r%3==0)now=scorecheck(12,1,atoi(argv[8]),1);
   cerr<<"round "<<r<<" "<<now<<" gain "<<gain<<" SA "<<now-raw<<" changed "<<nchanged<<" ratio "<<1.*now/area<<" time "<<clock()/1e6<<endl;
   prev=now;
   out(argv[2]);
 }
}
