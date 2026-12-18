// Exhaustive frontier DP on even BFS distances. No seed boards are read.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U=uint64_t;
#ifdef NDEBUG
#error Assertions must be enabled
#endif
constexpr unsigned slots=1u<<23;
struct Table{
    vector<U> data=vector<U>(slots);
    vector<U> bits=vector<U>(slots/64);
    size_t count=0;
    void clear(){
        if(count>slots/15)fill(data.begin(),data.end(),0);
        for(unsigned i=0;i<slots/64;i++)if(bits[i]){
            if(count<=slots/15)for(U b=bits[i];b;b&=b-1)data[i*64+__builtin_ctzll(b)]=0;
            bits[i]=0;
        }
        count=0;
    }
    void add(U k,int n){
        assert(n>0&&n<256&&k<(U(1)<<55));
        unsigned j=unsigned((k*0x9e3779b97f4a7c15ULL)>>41);
        while(data[j] && (data[j]>>8)!=k)j=(j+1)&(slots-1);
        if(!data[j]){
            if(count>=slots*3/4) {cerr<<"limit"<<endl;exit(1);}
            bits[j>>6]|=1ULL<<(j&63);count++;
        }
        data[j]=max(data[j],(k<<8)+n);
    }
};
struct Cell{
    int fixed=0, flags=3, domain=1;
    int label(int code) const{return fixed<0?code>>2:fixed;}
};
struct Face{
    int up=0,down=0,score=0;
    int flags(int x)const{return !x?3:(int(x==up)+2*int(x==down));}
};
Face face(int a,int b,int c,int d){
    int hi=max({a,b,c,d});
    if(hi==0)return {};
    bool unique=(a==hi)+(b==hi)+(c==hi)+(d==hi)==1;
    if(hi==1)return {0,unique?1:0,1};
    int lo=min({a?a:99,b?b:99,c?c:99,d?d:99});
    if(lo!=hi-1)return {};
    return {lo,unique?hi:0,0};
}
// Columns 1-4 and the carried diagonal may have labels above 7.
// The padding column 10 need not be stored.
int pos(int j){return j<=4?6*(j-1):(j==11?49:5*(j-1)+4);}
int code(U key,int j){return j==0||j==10?3:(key>>pos(j))&(j<=4||j==11?63:31);}
U put(U key,int j,int v){
    if(!j||j==10)return key;
    U mask=j<=4||j==11?63:31;
    assert(U(v)<=mask);
    return (key&~(mask<<pos(j)))|(U(v)<<pos(j));
}
// For an assigned cell x, what can a given unprocessed face still provide?
// y,z,w are bitsets of possible values of its three other corners.
int promises(int x,int y,int z,int w){
    if(!x)return 3;
    int p=(1<<x),q=p<<1,t=p>>1;
    bool up=(y&(1|p|q))&&(z&(1|p|q))&&(w&(1|p|q))&&((y|z|w)&q);
    bool down=(y&(1|t))&&(z&(1|t))&&(w&(1|t))&&((y|z|w)&t);
    return up+2*down;
}
struct Filter{
    unsigned char last[12][12][12]={},side[12][12][12]={};
    bool feasible[4][4][4]={};
    void init(){
        for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)
            feasible[a][b][c]=((a|b|c)==3 && (a || (b&&c)));
    }
};
#include "strips.h"
void load(int id,int len){
    ifstream file(id==0?"B.txt":"A.txt");
    assert(file);
    for(auto &row:cost)for(auto&t:row)t.clear();
    int i,p,a,c,x,y,v;
    while(file>>i>>p>>a>>c>>x>>y>>v){
        assert(i>0&&i<=16&&p>=0&&p<4&&a>=0&&a<12&&c>=0&&c<12&&x>=0&&x<4&&y>=0&&y<4&&abs(v)<=320);
        cost[i][p].add(a,c,x,y,v);
    }
    for(int r=1;r<=len+1;r++)for(int side=0;side<4;side+=2){
        auto&L=cost[r][side];auto&R=cost[r][side+1];
        L.finish();R.finish();
        for(int a=0;a<12;a++)for(int b=0;b<12;b++)for(int c=0;c<12;c++)for(int d=0;d<12;d++){
            Face f=face(a,b,c,d);
            assert(L.S[a][c][f.flags(a)][f.flags(c)]+R.S[b][d][f.flags(b)][f.flags(d)]>=Scale*f.score);
        }
    }
}
void solve(int id,Table &A,Table &B,int widthB,bool discount=false){
    const int width=9, M=width+1;
    const int len=id==2?12:id?13:15;
    const int root=id==2?widthB/2-1:len/2;
    // Seek one more than the supplied lower witnesses. An empty table proves failure.
    const int targetC[]={53,54,54,54,52,50};
    const int goal=id==2?targetC[(widthB-8)/2]:(id?64:72);
    const int K=id==2?8:10;
    Cell g[18][12];
    bool ban[18][12]={};
    // The only required positive label is the one at (2,0).
    // Row y+1 is the diagonal coordinate 2*(y-root), column j is 2*j.
    for(int j=1;j<=width;j++)for(int y=0;y<len;y++){
        auto &p=g[y+1][j];
        if(j==1&&y<=root+1)p.fixed=y==root?K+1:0;
        else if(id!=2||j!=9)p={-1,0,1};
    }
    for(int i=1;i<=root+2;i++)ban[i][1]=true;
    if(!id&&!discount)ban[1][2]=true;
    if(id==2)for(int i=1;i<=len+1;i++)ban[i][10]=true;
    // A free site of label k needs a compatible site of label k+1.
    for(int k=K;k>=1;k--)for(int i=1;i<=len;i++)for(int j=1;j<=width;j++){
        auto &p=g[i][j];if(p.fixed>=0)continue;
        for(int a=i;a<=i+1;a++)for(int b=j;b<=j+1;b++)if(!ban[a][b]){
            bool ok=true,can=false;
            for(int x=a-1;x<=a;x++)for(int y=b-1;y<=b;y++){
                auto &q=g[x][y];
                if(q.fixed>0&&q.fixed!=k&&q.fixed!=k+1)ok=false;
                if((x!=i||y!=j)&&(q.fixed==k+1||((q.domain>>(k+1))&1)))can=true;
            }
            if(ok&&can)p.domain|=1<<(k);
        }
    }
    int rest[18][12]={},total=0;
    for(int i=len+1;i;i--)for(int j=M;j;j--){
        rest[i][j]=total;
        bool viable=!ban[i][j],one=false;
        for(int x=i-1;x<=i;x++)for(int y=j-1;y<=j;y++){
            auto &q=g[x][y];
            if(q.fixed>1)viable=false;
            if(q.fixed==1||(q.domain&2))one=true;
        }
        total+=viable&&one;
    }
    Look L[3];load(id,len);Strip t{len,g,ban,discount};
    for(int p=0;p<3;p++)L[p].build(t,p);
    A.clear(); A.add(0,1);
    size_t peak=0,visits=0;
    for(int i=0;i<=len+1&&A.count;i++)for(int j=0;j<=M;j++){
        bool estimate=i>=1&&i<=len;
        if(estimate&&j==0){
            for(int a=0;a<3;a++)L[a].init(t,a,i);
        }
        // At a strip boundary, do both transitions before merging states.
        int end=(j==3||j==6||j==9)?j+1:j;
        B.clear();
        Filter tables[11];
        int start=j;
        for(int j=start;j<=end;j++){
            auto &ok=tables[j];ok.init();
            auto dom=[&](int i,int j){auto &u=g[i][j];return u.fixed<0?u.domain:1<<u.fixed;};
            for(int x=1;x<=11;x++)for(int y=0;y<=11;y++){
                if(i&&j<M&&!ban[i][j+1])
                    for(int z=0;z<=11;z++)ok.last[x][y][z]=promises(x,1<<y,1<<z,dom(i,j+1));
                if(i&&i<=len&&j>=2){
                    if(!ban[i+1][j-1])ok.side[0][x][y]=promises(x,1<<y,dom(i+1,j-2),dom(i+1,j-1));
                    if(!ban[i+1][j])ok.side[1][x][y]=promises(x,1<<y,dom(i+1,j-1),dom(i+1,j));
                }
            }
        }
        auto walk=[&](auto&& self,U key,int val,int j)->void{
            auto&ok=tables[j];auto&s=g[i][j];
            int pa=code(key,M+1),pb=code(key,j),pc=j?code(key,j-1):3;
            int a=i&&j?g[i-1][j-1].label(pa):0,b=i?g[i-1][j].label(pb):0,c=j?g[i][j-1].label(pc):0;
            int e=i&&j<M?g[i-1][j+1].label(code(key,j+1)):0;
            int left=i&&j>=2&&i<=len?g[i][j-2].label(code(key,j-2)):0;
            for(int mask=s.domain;mask;mask&=mask-1){
                int u=__builtin_ctz(mask),d=s.fixed<0?u:s.fixed;
                int lb=pb,lc=pc,pd=4*u+(d?s.flags:3),value=val;
                U z=key;
                if(i&&j){
                    Face f=ban[i][j]?Face{}:face(a,b,c,d);
                    if(((pa|f.flags(a))&3)!=3)continue;
                    lb|=f.flags(b);lc|=f.flags(c);pd|=f.flags(d);value+=(discount&&i==1&&j==2 ? 0 : f.score);
                    if(value-1+rest[i][j]<goal)continue;
                    if(j==M&&(lb&3)!=3)continue;
                    if(i==len+1&&(lc&3)!=3)continue;
                    z=put(z,j-1,i==len+1?0:lc);
                }
                if(i&&j<M&&b&&(lb&3)!=3&&(!(lb&3)||((lb|ok.last[b][d][e])&3)!=3))continue;
                if(i&&i<=len&&j>=2&&c&&!ok.feasible[lc&3][ok.side[0][c][left]][ok.side[1][c][d]])continue;
                z=put(z,M+1,j==M?0:lb);
                z=put(z,j,pd);
                if(estimate && L[0].bound(z,0,j)+L[1].bound(z,3,j)+L[2].bound(z,6,j)+Scale*(value-1)<Scale*goal)continue;
                if(j==end)B.add(z,value);
                else self(self,z,value,j+1);
            }
        };
        for(unsigned num=0;num<slots/64;num++)for(U set=A.bits[num];set;set&=set-1){unsigned idx=64*num+__builtin_ctzll(set);
            U data=A.data[idx],key=data>>8;
            int val=data&255;
            walk(walk,key,val,j);
        }
        j=end;
        visits+=A.count;peak=max(peak,B.count);
        swap(A,B);
        if(!A.count){cout<<"empty at "<<i<<" "<<j<<" "<<flush;break;}
    }
    if(A.count){
        int best=0;
        for(auto v:A.data)best=max(best,int(v&255)-1);
        cerr<<"survivors "<<A.count<<" maximum "<<best<<endl;
        exit(2);
    }
    cout<<"case "<<(discount?'D':"BAC"[id])<<" B "<<2*(root+1)<<" peak "<<peak<<" visited "<<visits
        <<" upper "<<goal-1<<endl;
}
int main(int argc,char** argv){
    Table A,B;
    string mode=argc==1?"all":argv[1];
    if(mode=="all"||mode=="A")solve(1,A,B,14);
    if(mode=="all"||mode=="B")solve(0,A,B,16);
    if(mode=="all"||mode=="C"){
        for(int b=8;b<=18;b+=2)solve(2,A,B,b);
    }
    // A redundant check. D allows the corner but does not count it.
    if(mode=="D")solve(0,A,B,16,true);
    if(mode!="all"&&mode!="A"&&mode!="B"&&mode!="C"&&mode!="D")return 3;
}
