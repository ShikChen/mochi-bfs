// Exercise every multirank table on actual BFS layers, with full coordinates.
#include <queue>
#include <random>
#include <map>
#include <set>
#include <utility>
#include <cassert>
#include <iostream>
#define RELAY_AUDIT
using Pt=std::pair<int,int>;
static Pt here;
static std::map<Pt,unsigned long long> paid;
static Pt offset(Pt p,int x,int y){return {p.first+x,p.second+y};}
static void audit_cell(int x,int y,unsigned long long bits){
    if(bits)paid[offset(here,x,y)]|=bits;
}
#include "upper.cpp"

int main(){
    load();
    assert(relay::size);
    mt19937 gen(1787);
    int tested=0;
    long long targets=0,all=0;
    for(int it=0;it<240;it++){
        constexpr int n=26;
        int d[n][n],rate=62+gen()%38;
        for(auto& row:d)for(int &z:row)z=int(gen()%100)<rate?-1:-2;
        int x0=gen()%n,y0=gen()%n;
        d[x0][y0]=0;
        queue<Pt> fifo;
        fifo.push({x0,y0});
        int far=0;
        while(!fifo.empty()){
            auto [i,j]=fifo.front();fifo.pop();
            for(Pt step:{Pt{1,0},Pt{-1,0},Pt{0,1},Pt{0,-1}}){
                int a=i+step.first,b=j+step.second;
                if(0<=a&&a<n&&0<=b&&b<n&&d[a][b]==-1){
                    far=d[a][b]=d[i][j]+1;fifo.push({a,b});
                }
            }
        }
        if(far<16)continue;
        int D=16+gen()%(far-15);
        // Remove every vertex which is not on a shortest path to this layer.
        // The local test uses presence of a child as a witness of exact age.
        bool alive[n][n]={};
        for(int r=D;r>=0;r--)for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(d[i][j]==r){
            if(r==D)alive[i][j]=true;
            for(Pt step:{Pt{1,0},Pt{-1,0},Pt{0,1},Pt{0,-1}}){
                int a=i+step.first,b=j+step.second;
                if(0<=a&&a<n&&0<=b&&b<n&&d[a][b]==r+1&&alive[a][b])alive[i][j]=true;
            }
        }
        map<Pt,int> age;
        map<Pt,unsigned> tie;
        set<Pt> demand;
        for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(alive[i][j]){
            Pt p={i+j,i-j};
            int t=age[p]=D-d[i][j];
            if(!t){demand.insert(p);targets++;}
            if(t>=3&&(t&1)){
                tie[p]=gen();
                for(int k=0;k<4;k++)
                    demand.insert(offset(p,relay::cx[k],relay::cy[k]));
            }
        }
        paid.clear();
        auto read_age=[&](Pt p){auto q=age.find(p);return q==age.end()?-1:q->second;};
        for(auto [q,t]:age)if((t&1)&&t>=5){
            here=q;
            int g=0;
            for(int i=0;i<8;i++){
                Pt p=offset(q,relay::xx[i],relay::yy[i]);
                int b=read_age(p);
                if(b>t||(b==t&&make_pair(tie[p],p)<make_pair(tie[q],q)))g|=1<<i;
            }
            for(int h=5;h<=13&&h<=t;h+=2){
                int m=0,r=0,a=0;
                for(int i=0;i<8;i++){
                    int b=read_age(offset(q,relay::xx[i],relay::yy[i]));
                    if(b>=h-2)m|=1<<i;
                    if(b>=h)r|=1<<i;
                }
                for(int k=0;k<4;k++)if(read_age(offset(q,relay::cx[k],relay::cy[k]))==h-1)
                    a|=1<<k;
                assert((a!=0)==(h==t));
                relay::eval(h,m,r,g,a);
            }
        }
        for(Pt f:demand)assert(paid[f]==(1ULL<<relay::size)-1);
        all+=demand.size();tested++;
    }
    assert(tested>=150);
    cout<<"BFS boards "<<tested<<" targets "<<targets<<" union "<<all
        <<" table-cell checks "<<all*relay::size<<endl;
}
