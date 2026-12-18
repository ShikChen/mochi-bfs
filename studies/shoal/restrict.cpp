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
int cnt,high,limit,focus,mode;
int distance_to_focus(int v){
    return max(abs(v%21-focus%21),abs(v/21-focus/21));
}
int priority(int v){
    int dist=distance_to_focus(v);
    return dist*1000+v;
}
Domains answer;
vector<Face> affected;
int sibling[N],opposite[N];
struct Choice{Face f;int anchor,ok;};
bool search(Domains d){
 ++cnt;
 if(cnt>limit)return true; // unresolved cases are kept
 while(true){
    bool changed=false;
    // Each group of two possible roots has one common distance-19 centre.
    for(int v:live)if(d[v]==512&&sibling[v]){
        int u=sibling[v];
        if(d[u]&~513){d[u]&=513;changed=true;}
        u=opposite[v];if(u&&d[u]&512){d[u]&=511;changed=true;}
    }
    // Affected old centres must be retained unless touching a chosen root.
    for(auto f:affected){
        int total=0,root=0;bool can_score=true,ready=false;
        for(int v:f){
            if(d[v]&512){total++;root=v;}
            if(d[v]==512)ready=true;
            if(!(d[v]&3))can_score=false;
        }
        if(!ready){
            if(!total){
                for(int v:f)if(d[v]&~3){d[v]&=3;changed=true;}
            }else if(!can_score&&total==1){
                d[root]=512;changed=true;
            }
        }
    }
    for(int v:live)if(!d[v])return false;
    if(changed)continue;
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
    changed=false;
    for(int v:live){
       if(!can[v])return false;
       if(can[v]!=d[v]){d[v]=can[v];changed=true;}
    }
    if(changed)continue;
    int best=20,rank=1000000;Choice options[20];
    auto test=[&](const auto &list,int k,int pos){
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
        int r=(n==1?0:1000+distance_to_focus(pos)*(mode==0?30:8)+n+(k==0&&pos!=focus?10:0));
        if(r<rank){
            rank=r;
            best=n;
            for(int i=0;i<n;i++)options[i]=moves[i];
            high=goal;
        }
        return true;
    };
    for(auto &f:need)if(!test(array<Face,1>{f},0,f[0]))return false;
    for(auto &f:affected){
        bool open=false;
        for(int v:f)if(d[v]&512)open=true;
        if(!open&&!test(array<Face,1>{f},0,f[0]))return false;
    }
    for(int v:live)if(!(d[v]&1)&&d[v]!=512){
        assert(__builtin_popcount(d[v])==1);
        if(!test(incident[v],__builtin_ctz(d[v]),v))return false;
    }
    if(best==20){
        // Require a decision on any remaining optional root before accepting.
        for(int v:live)if((d[v]&512)&&d[v]!=512){
            Domains w=d;w[v]&=511;if(search(w))return true;
            d[v]=512;return search(d);
        }
        answer=d;return true;
    }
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
 int na;cin>>na;
 for(int a=0;a<na;a++){cin>>i>>j;affected.push_back(face(i,j));}
 for(int sign:{-1,1}){
   int r=sign==1?14:16;
   for(int s:{-2,2}){
      int a=key(r+s,sign*6),b=key(r+s,sign*4);
      sibling[a]=b;sibling[b]=a;opposite[b]=key(r-s,sign*4);
   }
 }
 while(cin>>n>>m){
    Domains d=init;need.clear();cnt=0;
    assert(n==10);int side,mask;cin>>side>>mask;
    // First two roots are required, the next eight are allowed to be roots.
    for(int h=0;h<n;h++){cin>>i>>j;int v=key(i,j);assert(d[v]==511);d[v]=h<2?512:1023;}
    if(side>=0)for(int a=0;a<2;a++){int v=key(14-2*side,(2*side-1)*(6-2*a));assert(d[v]==1023);d[v]=(mask>>a&1)?512:511;}
    while(m--){
        cin>>i>>j;auto f=face(i,j);
        if(need.empty())focus=f[0];need.push_back(f);for(int v:f){d[v]&=3;assert(d[v]);}
    }
    bool possible=true;
    int work=0;
    // Change the order of the same constraints until impossibility is proved.
    // Exhausting a node budget never rejects a placement.
    int solved=0;
    for(mode=0;mode<2;mode++){
        cnt=0;limit=mode?800:120;
        possible=search(d);
        work+=cnt;
        if(cnt<=limit){solved=1;break;}
    }
    cout<<(possible?(solved?1:2):0)<<" "<<work;
    if(possible&&solved){
       for(int v:live)if(!(answer[v]&1)){
           assert(__builtin_popcount(answer[v])==1);
           cout<<" "<<v<<" "<<__builtin_ctz(answer[v]);
       }
    }
    cout<<"\n";
 }
}
