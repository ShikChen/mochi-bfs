// Test whether the required centres can all be supported by paths from L20.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
constexpr int N=16*21;
using Domains=array<int,N>;
using Face=array<int,4>;
Face face(int i,int j){
    int v=(i/2)*21+(j+19)/2;
    return {v,v+1,v+21,v+22};
}
int key(int i,int j){return i/2*21+(j+20)/2;}
vector<Face> faces,need;
vector<int> live;
vector<Face> incident[N];
int cnt,high,limit;
struct Choice{Face f;int anchor,ok;};
bool search(Domains d){
 ++cnt;
 if(cnt>limit)return true; // unresolved cases are kept
 while(true){
    // Relaxed reachability for each positive label, respecting fixed neighbours.
    int can[N]={};
    for(int v:live)can[v]=d[v]&(1|512);
    for(int k=8;k>=1;k--){
        int b=1<<k,a=2*b,allowed=1|a|b;
        for(auto &f:faces){
            int z=0;
            for(int v:f){if(!(d[v]&allowed)){z=0;break;}z|=can[v];}
            if(z&a)for(int v:f)can[v]|=d[v]&b;
        }
    }
    bool changed=false;
    for(int v:live){
       if(!can[v])return false;
       if(can[v]!=d[v]){d[v]=can[v];changed=true;}
    }
    if(changed)continue;
    int best=20;Choice options[20];
    auto test=[&](const auto &list,int k){
        Choice moves[16];int n=0;
        int goal=2<<k,allowed=1|goal|(k?goal/2:0);
        for(auto &f:list){
            bool possible=true,ready=true,found=false;
            for(int v:f){
                possible&=bool(d[v]&allowed);
                ready&=!(d[v]&~allowed);
                found|=d[v]==goal;
            }
            if(!possible)continue;
            if(ready&&found)return true;
            for(int v:f)if(d[v]&goal)moves[n++]={f,v,allowed};
        }
        if(!n)return false;
        if(n<best){
            best=n;
            for(int i=0;i<n;i++)options[i]=moves[i];
            high=goal;
        }
        return true;
    };
    for(auto &f:need)if(!test(array<Face,1>{f},0))return false;
    for(int v:live)if(!(d[v]&1)&&d[v]!=512){
        assert(__builtin_popcount(d[v])==1);
        if(!test(incident[v],__builtin_ctz(d[v])))return false;
    }
    if(best==20)return true;
    int next=high;
    for(int i=0;i<best;i++){
        auto t=options[i];
        Domains w=d;
        w[t.anchor]=next;
        for(int v:t.f)w[v]&=t.ok;
        if(best==1){d=w;break;}
        if(search(w))return true;
    }
    if(best>1)return false;
 }
}
int main(){
 Domains init;init.fill(1);
 for(int i=2;i<30;i+=2)for(int j=-18;j<=18;j+=2)if(i>2||j>2)init[key(i,j)]=511;
 int i,j,n,m;
 for(int z=0;z<11;z++){cin>>i>>j;init[key(i,j)]=0;}
 for(int x=1;x<30;x+=2)for(int y=-19;y<20;y+=2)if(x>1||y>2){
    auto f=face(x,y);bool ok=true;
    for(int v:f)if(!init[v])ok=false;
    if(ok){faces.push_back(f);for(int v:f)incident[v].push_back(f);}
 }
 for(int v=0;v<N;v++)if(init[v]==511)live.push_back(v);
 while(cin>>n>>m){
    Domains d=init;need.clear();cnt=0;
    assert(n==10);
    // First two roots are required, the next eight are allowed to be roots.
    for(int h=0;h<n;h++){cin>>i>>j;int v=key(i,j);assert(d[v]==511);d[v]=h<2?512:1023;}
    while(m--){
        cin>>i>>j;auto f=face(i,j);
        need.push_back(f);for(int v:f){d[v]&=3;assert(d[v]);}
    }
    bool possible=true;
    int work=0;
    // Change the order of the same constraints until impossibility is proved.
    // Exhausting a node budget never rejects a placement.
    for(int pass=0;pass<10;pass++){
        auto priority=[&](int x){
            int r=x/21,c=x%21;
            switch(pass%5){
                case 0:return x;
                case 1:return -x;
                case 2:return r-16*c;
                case 3:return 16*c-r;
                default:return c>10?r-16*c:-x+1024;
            }
        };
        sort(need.begin(),need.end(),[&](const Face&a,const Face&b){return priority(a[0])<priority(b[0]);});
        sort(live.begin(),live.end(),[&](int a,int b){return priority(a)<priority(b);});
        cnt=0;limit=pass<5?50:500;
        possible=search(d);
        work+=cnt;
        if(cnt<=limit)break;
    }
    cout<<possible<<" "<<work<<"\n";
 }
}
