#include "logic.h"
// In the mixed-radix indices below we store the earlier (smaller i) cells
// in the least significant bits. For every attainable activation pattern,
// keep its best score, including the proposed local cost of its new tips.
using Scores=array<unsigned char,12>;
int cost[4]={0,1,2,2};
struct In {U key; Scores s;};
struct Row{unsigned key;Scores s;};
constexpr int H=1<<22;
int table[H];
vector<Row> rows;
// Keep scores offset by one on EACH side so that zero points remain feasible.
int limit=131+2, rough[2]={};
int peak[7][1<<18];
vector<int> bucket[1<<18];
int upper[12][12];
long long steps[2],hits;
void add(int z,int f,const Scores &s,int delta){
    unsigned k=(z<<12)|f;
    int i=(k*0x9e3779b9u)>>10;
    while(table[i] && rows[table[i]-1].key!=k)i=(i+1)&(H-1);
    if(!table[i]){
        assert(rows.size()<3*H/4);
        bucket[z].push_back(rows.size());
        rows.push_back({k,{}});table[i]=rows.size();
    }
    auto &p=rows[table[i]-1].s;
    for(int j=0;j<12;j++)if(s[j])p[j]=max<int>(p[j],s[j]+delta);
}
int cap(int i){return i==15?0:min(5,8-max(3,i-9));}
int maximum(const Scores&v){return *max_element(v.begin(),v.end());}
int freefaces(U k,int side){
    int r=0;
    for(int i=9-side;i<=14;i++,k>>=5)r+=((k>>2)&7)<2&&((k>>7)&7)<2;
    return r;
}
template<bool right>void complete(const In &b){
    // A boundary site already knows which incident faces have supplied its
    // predecessor and its uniquely supported successor on the outer side.
    constexpr int start=right?8:9;
    int a[16]={},flag[16]={},bound[17]={};
    U h=b.key;
    for(int i=start;i<=14;i++,h>>=5)a[i]=(h>>2)&7,flag[i]=h&3;
    for(int i=15;i>start;i--)bound[i]=bound[i+1]+(a[i-1]<2&&a[i]<2);
    int base=maximum(b.s);
    auto dfs=[&](auto&&self,int i,int prev,int done,int own,int labels,int flags,int gain)->void{
        ++steps[right];
        int other=right?peak[i-9][labels]:rough[1];
        if(base+gain+bound[i]+other<limit)return;
        for(int k=0;k<=cap(i);k++){
            int z=labels;
            if(i<15)z|=k<<(3*(i-9));
            if(right&&i<15&&!peak[i-8][z])continue;
            Face f=match(a[i-1],prev,a[i],k);
            if((own|f.flags(a[i-1]))!=3)continue;
            int sf=flags;
            if(i>=10)sf|=(done|f.flags(prev))<<(2*(i-10));
            int n=gain+f.score;
            if(i<15){
                int od=flag[i]|f.flags(a[i]);
                if(!od)continue;
                self(self,i+1,k,f.flags(k),od,z,sf,n);
            }else if(base+n+other>=limit){
                if constexpr(right){
                    for(int j:bucket[z]){
                        auto &p=rows[j];
                        if(((p.key&4095)|sf)!=4095)continue;
                        ++hits;
                        for(int x=0;x<12;x++)if(p.s[x])
                          for(int y=0;y<12;y++)if(b.s[y])
                            upper[x][y]=max(upper[x][y],p.s[x]+b.s[y]+n);
                    }
                }else add(z,sf,b.s,n);
            }
        }
    };
    // Site (16,0) has just one usable incident face. In a minimal solution
    // it cannot have both required roles. No scoring face exists at (17,-1).
    if(right)dfs(dfs,9,0,3,flag[8],0,0,0);
    else for(int k=0;k<=cap(9);k++)dfs(dfs,10,k,0,flag[9],k,0,0);
}
vector<In> load(string dir,int s,int kind){
    vector<In> v;
    for(int b=0;b<4;b++){
        ifstream f(dir+"/side"+to_string(s)+to_string(b),ios::binary);
        assert(f);U k;Pack val;
        while(f.read((char*)&k,8)){
            f.read((char*)&val,4);assert(f);
            Scores z{};
            for(int a=0;a<4;a++)if(lane(val,a)){
                assert(a<2||b<2);
                int ix=(b==3?10:4*b)+a;
                if(kind<2)z[ix]=lane(val,a)+(kind?1:((a!=0)+cost[b]));
                else if((kind==4 && ((a==0)!=(b==0)) && a<=2 && b<=2) ||
                        (kind!=4 && !a && !b))z[ix]=lane(val,a);
            }
            if(!maximum(z))continue;
            rough[s]=max(rough[s],maximum(z)+freefaces(k,s));
            v.push_back({k,z});
        }
    }
    sort(v.begin(),v.end(),[](const In &x,const In &y){return x.key<y.key;});
    int n=0;
    for(auto t:v){
        if(n&&v[n-1].key==t.key){
            for(int j=0;j<12;j++)v[n-1].s[j]=max(v[n-1].s[j],t.s[j]);
        }else v[n++]=t;
    }
    v.resize(n);return v;
}
int main(int argc,char**argv){
    assert(argc==5);int l=atoi(argv[3]),r=atoi(argv[4]);
    bool single=l>=2;
    assert(single==(r>=2));
    if(single)limit=75+2;
    auto right=load(argv[2],1,r);
    auto left=load(argv[1],0,l);
    cout<<"edges "<<left.size()<<" "<<right.size()<<" crude "<<(rough[0]-1)<<" "<<(rough[1]-1)<<endl;
    rows.reserve(1<<21);
    for(auto &z:left)complete<false>(z);
    for(auto &p:rows){
        int v=maximum(p.s),z=p.key>>12;
        for(int t=0;t<=6;t++){
            auto &u=peak[t][z&((1<<(3*t))-1)];u=max(u,v);
        }
    }
    cout<<"left "<<steps[0]<<" records "<<rows.size()<<endl;
    for(auto &z:right)complete<true>(z);
    cout<<"right "<<steps[1]<<" matches "<<hits<<endl;
    int targets=0;
    for(int i=0;i<12;i++)for(int j=0;j<12;j++){
        assert(upper[i][j]<=limit);
        bool equals=upper[i][j]==limit;
        if(!single)assert(equals==((!l||i==4)&&(!r||j==4)));
        else assert(equals==(l==2&&r==4&&j==4&&i==0));
        targets+=equals;
    }
    cout<<"verified limit "<<(limit-2)<<", entries attaining limit "<<targets<<endl;
}
