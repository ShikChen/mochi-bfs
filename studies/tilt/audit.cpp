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
    long long links=0;
    assert(relay::size);
    mt19937 gen(1787);
    int tested=0;
    long long targets=0,all=0;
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
        int countC=0;
        set<Pt> frames;
        map<tuple<Pt,Pt,int>,int> tags;
        long long sumin=0;
        auto read_age=[&](Pt p){auto q=age.find(p);return q==age.end()?-1:q->second;};
        for(auto [q,t]:age)if((t&1)&&t>=3){
            here=q;
            int g=0;
            for(int i=0;i<8;i++){
                Pt p=offset(q,relay::xx[i],relay::yy[i]);
                int b=read_age(p);
                if(b>t||(b==t&&make_pair(tie[p],p)<make_pair(tie[q],q)))g|=1<<i;
            }
            int m3=0,r5=0,l7=0,a4=0,b6=0;
            for(int i=0;i<8;i++){
                int b=read_age(offset(q,relay::xx[i],relay::yy[i]));
                if(b>=3)m3|=1<<i;
                if(b>=5)r5|=1<<i;
                if(b>=7)l7|=1<<i;
            }
            for(int k=0;k<4;k++){
                int agew=read_age(offset(q,relay::cx[k],relay::cy[k]));
                if(agew==4)a4|=1<<k;
                if(agew==6)b6|=1<<k;
            }
            int lev=t==3?0:t==5?1:2;
            countC+=added(g);
            focus::eval(m3,r5,l7,g,lev,a4,b6);
            sumin+=matchcost::supply(m3,r5,l7,g,lev,a4,b6);
            sumin+=quad::supply(m3,r5,l7,g,lev,a4,b6);
            sumin+=rim::supply(m3,r5,l7,lev);
            for(int u=0;u<4;u++)for(int v=0;v<4;v++)frames.insert(offset(q,-2*u,-2*v));
            for(int i=0;i<8;i++)if(m3>>i&1){
                Pt p=offset(q,relay::xx[i],relay::yy[i]);
                for(int f=0;f<8;f++){
                    auto [x,y]=matchcost::symmetry(relay::xx[i]/2,relay::yy[i]/2,f);
                    if(x*y<0 || x==0) continue;
                    int d=abs(y),e=x<0;
                    auto arr=matchcost::black[f],w=matchcost::white[f];
                    int tag=matchcost::code(d,e,arr[m3],arr[r5],arr[l7],arr[g],lev+1,w[a4],w[b6]);
                    auto key=make_tuple(e?p:q,e?q:p,f);
                    if(!tags.count(key))tags[key]=tag;
                    else{assert(tags.at(key)==tag);tags.erase(key);links++;}
                }
            }
            for(int i:{-2,-4})for(int j:{-2,-4})frames.insert(offset(q,i,j));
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
        long long fee4=0;
        for(auto top:frames){
            int z=0;
            for(int i=0;i<4;i++)for(int j=0;j<4;j++)
                if(read_age(offset(top,2*i,2*j))>=3)z|=at(i,j);
            fee4+=matchcost::cost4(z);
            fee4+=4*quad::cost(z);
            fee4+=4*rim::cost(z);
        }
        assert(4*sumin<=fee4 && tags.empty());
        int found=0;
        for(Pt f:demand)if(read_age(f)==0){
            assert(target_fee[f]==(1ULL<<focus::n)-1);
            found++;
        }
        assert(countC+found==(int)demand.size());
        for(Pt f:demand)assert(paid[f]==(1ULL<<relay::size)-1);
        all+=demand.size();tested++;
    }
    assert(tested>=900);
    cout<<"matched endpoint codes "<<links<<" target checks "<<targets*focus::n<<endl;
    cout<<"BFS boards "<<tested<<" targets "<<targets<<" union "<<all
        <<" table-cell checks "<<all*relay::size<<endl;
}
