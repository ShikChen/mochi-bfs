// g++ -O3 -std=c++17 barrier.cpp -o barrier
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Keep assertions.
#endif
constexpr int H=1791, W=2303, S=W+2, N=(H+2)*S;
using U=uint64_t;
constexpr int dirs[4]={1,-1,S,-S};
unsigned char a[N],mx[N],dist0[N];
int h=8;
int cap=200000;
int nodes;
long long calls,uncertain,total;
U target[N];
vector<U> avoid_set[64];
int current[10];
int pc(U m){return __builtin_popcountll(m);}
void add_requirement(int id,U cost){
    auto &v=avoid_set[id];
    for(U old:v)if(!(old&~cost))return;
    int j=0;
    for(U old:v)if(cost&~old)v[j++]=old;
    v.resize(j);v.push_back(cost);
}
void walk(int id,int p,int t,U cost){
    // For h=7 allow an arbitrary continuation on leaving the tile.
    // For h=8 use a single tile surrounded by walls.
    if(a[p]==255 || t==h){
        add_requirement(id,cost);
        return;
    }
    for(int d:dirs){
        int q=p+d;
        if(a[q]==255){if(h==7){add_requirement(id,cost);return;}continue;}
        if(dist0[q]>h-t-1)continue;
        if(t+1==h){
            if(a[q]!=h)continue;
        }else if(a[q]>=h||mx[q]>(t+2==h?h:h-1))continue;
        bool bad=false;
        for(int i=0;i<t;i++){
            int gap=abs(q-current[i]);
            if(!gap||gap==1||gap==S){bad=true;break;}
        }
        if(bad)continue;
        current[t+1]=q;
        U c=cost;
        if(t+1>=3)for(int e:dirs)c|=target[q+e];
        walk(id,q,t+1,c);
    }
}
void prepare(){
    fill_n(mx,N,0);fill_n(dist0,N,99);
    vector<int> q;
    for(int p=0;p<N;p++){
        if(a[p]==h||(h==7&&a[p]==255)){q.push_back(p);dist0[p]=0;}
        if(a[p]!=255)for(int d:dirs)if(a[p+d]!=255)mx[p]=max(mx[p],a[p+d]);
    }
    for(int i=0;i<int(q.size());i++){
        int p=q[i],t=dist0[p];if(t==h)continue;
        for(int d:dirs){
            int u=p+d;
            if(u<0||u>=N||dist0[u]<=h||a[u]>=h||mx[u]>(t==0?h:h-1))continue;
            dist0[u]=t+1;q.push_back(u);
        }
    }
}
// Returns a bound on max(need, optimum). For each retained bit at
// least one of its forbidden sets must be disjoint from the retained bits.
int solve(U m,int need){
    int b=pc(m);
    if(b<=need || ++nodes>cap)return max(b,need);
    int best=-1000000,id=-1;
    for(U s=m;s;s&=s-1){
        int i=__builtin_ctzll(s);
        int least=64;U common=m;
        for(U r:avoid_set[i]){
            U v=r&m;
            if(!v){least=0;break;}
            least=min(least,pc(v));common&=v;
        }
        if(!least)continue;
        int merit=least*50+pc(common)*120-int(avoid_set[i].size());
        if(merit>best)best=merit,id=i;
    }
    if(id<0)return b;
    if(need>=b-1)return need;
    int ans=solve(m^(U(1)<<id),need);
    if(ans>=b-1)return ans;
    for(U r:avoid_set[id]){
        if(pc(m&~r)>ans)ans=solve(m&~r,ans);
        if(ans>=b-1)break;
    }
    return ans;
}
map<string,int> memo;
int block(int y,int x,int w,int l){
    assert(w*l<=128&&w>0&&l>0);
    string sig;
    sig+=char(w);sig+=char(l);sig+=char((x+y)&1);
    for(int r=y-h;r<y+l+h;r++){
        int lo=max(0,x-h),hi=min(W+2,x+w+h);
        if(r<0||r>=H+2)sig.append(w+2*h,char(255));
        else{
            sig.append(lo-(x-h),char(255));
            sig.append((char*)(a+r*S+lo),hi-lo);
            sig.append(x+w+h-hi,char(255));
        }
    }
    auto slot=memo.emplace(move(sig),-1).first;
    if(slot->second>=0)return slot->second;
    int n=0,pos[64];
    for(int i=y;i<y+l;i++)for(int j=x;j<x+w;j++){
        int p=i*S+j;
        if(((i+j)&1)&&a[p]<h&&mx[p]<h&&dist0[p]<=h){
            assert(n<64);pos[n]=p;target[p]=U(1)<<n++;
        }
    }
    U m=0;
    for(int i=0;i<n;i++){
        int p=pos[i];avoid_set[i].clear();current[0]=p;walk(i,p,0,0);
        if(!avoid_set[i].empty())m|=U(1)<<i;
    }
    for(int i=0;i<n;i++)target[pos[i]]=0;
    nodes=0;int ans=solve(m,0);calls+=nodes;uncertain+=nodes>cap;
    return slot->second=ans;
}
int measure(int off,int vy){
    int sum=0;
    for(int y=1-vy;y<=H;y+=14){
        int best=INT_MAX;
        for(int j=0;j<9;j++)if(off>>j&1){
            int u=0;
            for(int x=1-j;x<=W;x+=9){
                int r=max(1,y),c=max(1,x);
                u+=block(r,c,min(x+9,W+1)-c,min(y+14,H+1)-r);
            }
            best=min(best,u);
        }
        sum+=best;
    }
    return sum;
}
int main(int argc,char**argv){
    assert(argc==2);h=atoi(argv[1]);cap=h==7?90000:180000;int off=h==7?1:128,vy=h==7?7:0;
    assert(h==7||h==8);
    string key;
    int largest=0,count=0;
    while(cin>>key){
        cin.get();cin.read((char*)a,N);assert(cin);
        for(int p=0;p<N;p++){
            if(!((p/S)%(H+1))||!((p%S)%(W+1)))assert(a[p]==255);
            else{assert(a[p]!=255);a[p]=a[p]<h?0:min(h+1,(int)a[p]);}
        }
        prepare();
        int v=measure(off,vy);
        largest=max(largest,v);count++;
        cout<<key<<" bound "<<v<<" density "<<setprecision(10)<<v/(1792.*2304)<<" unique "<<memo.size()<<" truncated "<<uncertain<<" nodes "<<calls<<" time "<<clock()/1e6<<endl;
    }
    assert(count>0);
    cout<<"cases "<<count<<" max "<<largest<<" truncated "<<uncertain<<endl;
    if(h==7){
        // An odd tile contains (H*W-1)/2 potential target-colour cells.
        // Even after assembly the separating rows and columns can
        // supply at most (H+W+2)/2 additional targets per tile.
        assert(count==288 && largest==800800);
        int u=largest+(H+W+2)/2;
        cout<<"with separators "<<u<<" / "<<(H+1)*(W+1)<<endl;
        assert(5*u<(H+1)*(W+1));
    }else{
        cout<<"single "<<largest<<" / "<<H*W<<endl;
        assert(count==1 && largest==822490 && 5*largest<H*W);
    }
}
