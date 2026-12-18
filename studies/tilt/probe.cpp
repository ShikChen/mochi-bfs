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
#include <tuple>
#define FOCUS_AUDIT
static std::map<Pt,unsigned long long> target_fee;
static void record_focus(int x,int y,unsigned long long bits){
    if(bits)target_fee[offset(here,x,y)]|=bits;
}
#include "upper.cpp"

int main(){
    load();matchcost::init();
    prepare();budgets();
    static bool seen[3][16][rim::states];
    for(int h=0;h<rim::n;h++)for(int i=0;i<16;i++)
        for(int k=0;k<rim::states;k++)seen[h][i][k]=rim::H[h].seen[i][k];
    long long centers=0,projections=0,envelopeCount=0;
    assert(relay::size);
    mt19937 gen(1787);
    int tested=0;
    long long targets=0;
    for(int it=0;it<1200;it++){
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
        // Remove dispensable parents, starting just before the target layer.
        int parents[n][n]={};
        auto adj=[&](int x,int y,int r,auto fun){
            for(Pt step:{Pt{1,0},Pt{-1,0},Pt{0,1},Pt{0,-1}}){
                int i=x+step.first,j=y+step.second;
                if(0<=i&&i<n&&0<=j&&j<n&&alive[i][j]&&d[i][j]==r)fun(i,j);
            }
        };
        for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(alive[i][j])
            adj(i,j,d[i][j]-1,[&](int,int){parents[i][j]++;});
        for(int r=D-1;r>=0;r--)for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(alive[i][j]&&d[i][j]==r){
            bool needed=false;
            adj(i,j,r+1,[&](int u,int v){if(parents[u][v]==1)needed=true;});
            if(!needed){
                alive[i][j]=false;
                adj(i,j,r+1,[&](int u,int v){--parents[u][v];});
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
        paid.clear();target_fee.clear();
        set<Pt> frames;
        auto read_age=[&](Pt p){auto q=age.find(p);return q==age.end()?-1:q->second;};
        I subtotal=0,real=0;
        for(auto [q,t]:age)if((t&1)&&t>=3){
            int m=0,r=0,l=0;
            for(int i=0;i<8;i++){
                int u=read_age(offset(q,relay::xx[i],relay::yy[i]));
                m|=(u>=3)<<i;
                r|=(u>=5)<<i;
                l|=(u>=7)<<i;
            }
            if(D-t<2)continue; // only the exceptional bounded region
            centers++;
            subtotal+=rim::supply(m,r,l,t==3?0:t==5?1:2);
            for(int i=0;i<4;i++)for(int j=0;j<4;j++)
                frames.insert(offset(q,-2*i,-2*j));
        }
        for(auto top:frames){
            int z=0;
            int values[16];
            bool exceptional=false;
            for(int k=0;k<16;k++){
                int t=values[k]=read_age(offset(top,2*(k/4),2*(k%4)));
                if(t>=3){z|=1<<k;exceptional|=D-t<2;}
            }
            I cur=0;
            for(int h=0;h<rim::n;h++){
                auto &tab=rim::H[h];
                for(int i=0;i<16;i++)if(values[i]>=3&&D-values[i]>=2){
                    int key=0;
                    // Rebuild the word directly from the entire BFS board.
                    for(int u=1;u>=-1;u--)for(int v=1;v>=-1;v--){
                        int x=i/4+u,y=i%4+v;
                        key*=3;
                        if(x<0||x>=4||y<0||y>=4)continue;
                        int a=values[4*x+y];
                        if(a>=3)key+=1+(min(a,7)==tab.type);
                    }
                    assert(seen[h][i][key]);
                    projections++;
                    cur+=tab.price[i][key];
                }
            }
            real+=cur;
            if(!exceptional){
                assert(cur<=rim::cost(z));
                envelopeCount++;
            }
        }
        assert(subtotal==real);
        tested++;
    }
    cout<<"minimal boards "<<tested<<" centers "<<centers<<" projections "<<projections<<" checked windows "<<envelopeCount<<endl;
}
