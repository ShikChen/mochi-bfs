// Exhaustive frontier DP on even BFS distances. Input from challenge.py.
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
constexpr unsigned slots=1u<<22;
struct Table{
    vector<U> data=vector<U>(slots);
    vector<unsigned> used;
    Table(){used.reserve(slots*3/4);}
    void clear(){for(unsigned j:used)data[j]=0;used.clear();}
    void add(U k,int n){
        assert(n>0&&n<256&&k<(U(1)<<55));
        unsigned j=unsigned((k*0x9e3779b97f4a7c15ULL)>>42);
        while(data[j] && (data[j]>>8)!=k)j=(j+1)&(slots-1);
        if(!data[j]){
            assert(used.size()<slots*3/4);
            used.push_back(j);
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
bool possible(int bits,int x,int y,int z){
    if(!x||bits==3)return true;
    if(!bits)return false;
    if(bits==1)return (!y||y==x-1)&&(!z||z==x-1);
    return (!y||y==x||y==x+1)&&(!z||z==x||z==x+1);
}
int code(U key,int j){return j==0?3:(key>>(5*(j-1)))&31;}
U put(U key,int j,int v){
    if(!j)return key;
    int sh=5*(j-1);
    return (key&~(31ULL<<sh))|(U(v)<<sh);
}
int solve(int id,int K,Table &A,Table &B){
    const int width=9, len=id?13:15, root=len/2, M=width+1;
    const int goal=id?63:71;
    Cell g[18][12];
    bool ban[18][12]={};
    // Columns scan i=2,4,...,18. Rows scan j from C-2 down to 2-B.
    for(int j=1;j<=width;j++)for(int y=0;y<len;y++){
        int v;cin>>v; assert(cin && 0<=v && v<=11);
        auto &p=g[len-y][j];
        if(j==1&&y<=root+1){assert(v==(y==root?11:0));p.fixed=v;}
        else if(v>K){p.fixed=v;p.flags=2;}
        else p={-1,0,1};
    }
    for(int i=len-root;i<=len+1;i++)ban[i][1]=true;
    if(!id)ban[len+1][2]=true;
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
    A.clear(); A.add(0,1);
    size_t peak=0,visits=0;
    for(int i=0;i<=len+1;i++)for(int j=0;j<=M;j++){
        B.clear();
        auto &s=g[i][j];
        for(unsigned idx:A.used){
            U data=A.data[idx],key=data>>8;
            int val=data&255;
            int pa=code(key,M+1),pb=code(key,j),pc=j?code(key,j-1):3;
            int a=i&&j?g[i-1][j-1].label(pa):0,b=i?g[i-1][j].label(pb):0,c=j?g[i][j-1].label(pc):0;
            int e=i&&j<M?g[i-1][j+1].label(code(key,j+1)):0;
            for(int mask=s.domain;mask;mask&=mask-1){
                int u=__builtin_ctz(mask),d=s.fixed<0?u:s.fixed;
                int lb=pb,lc=pc,pd=4*u+(d?s.flags:3),value=val;
                U z=key;
                if(i&&j){
                    Face f=ban[i][j]?Face{}:face(a,b,c,d);
                    if(((pa|f.flags(a))&3)!=3)continue;
                    lb|=f.flags(b);lc|=f.flags(c);pd|=f.flags(d);value+=f.score;
                    if(value-1+rest[i][j]<goal)continue;
                    if(j==M&&(lb&3)!=3)continue;
                    if(i==len+1&&(lc&3)!=3)continue;
                    z=put(z,j-1,i==len+1?0:lc);
                }
                if(i&&j<M&&!possible(lb&3,b,d,e))continue;
                z=put(z,M+1,j==M?0:lb);
                z=put(z,j,pd);
                B.add(z,value);
            }
        }
        visits+=A.used.size();peak=max(peak,B.used.size());
        swap(A,B);
        assert(!A.used.empty());
    }
    int best=0;
    for(unsigned j:A.used)best=max(best,int(A.data[j]&255)-1);
    cout<<"challenge "<<(id?"A":"B")<<" K "<<K<<" peak "<<peak<<" visited "<<visits
        <<" maximum "<<best<<endl;
    assert(best==goal);
    return best;
}
int main(){
    Table A,B;
    for(int z=0;z<2;z++){
        int id;cin>>id;assert(id==1-z);
        solve(id,3,A,B);
    }
}
