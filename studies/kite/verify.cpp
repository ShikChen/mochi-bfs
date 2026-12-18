#include <algorithm>
#include <iostream>
#include <cassert>
#include <vector>
#include <map>
#ifdef NDEBUG
#error Enable assertions
#endif
using namespace std;
using Cells=vector<int>;
constexpr int sizeD=48;
int id(int i,int j){return (12+(i+j)/2)*sizeD+12+(i-j)/2;}
Cells read(int side=0){
    int n;cin>>n;assert(cin&&n>=0);
    Cells a;
    while(n--){
        int i,j;cin>>i>>j;
        assert(cin&&i>0&&i<30&&abs(j)<20&&(i+j)%2==0&&j*side>=0);
        assert(i>2||j>2||id(i,j)==id(1,-1)||id(i,j)==id(2,0));
        a.push_back(id(i,j));
    }
    sort(a.begin(),a.end());assert(unique(a.begin(),a.end())==a.end());
    return a;
}
struct Panel{int code;Cells roots,active,last;};
vector<Panel> parts[2][2];
map<Cells,int> codes[2];
int seen[sizeD*sizeD],dist1[sizeD*sizeD],fifo[sizeD*sizeD],run=0;
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Cells early=read(),l18=read(),line=read();
    int s,e,a;
    while(cin>>s>>e>>a){
        assert(s>=0&&s<2&&e>=0&&e<2&&a>=0&&a<12);
        Cells roots=read(2*s-1),active=read(2*s-1),last=read(2*s-1);
        int code=codes[s].emplace(last,codes[s].size()).first->second;
        assert(code<65536);
        parts[s][e].push_back({code,roots,active,last});
    }
    assert(cin.eof());
    vector<unsigned> names;
    for(int d=0;d<3;d++){
        if(d!=2)names.clear();
        for(auto &p:parts[0][d==1])for(auto &q:parts[1][d==2]){
            ++run;
            int tail=0;
            auto mark=[&](int v){assert(seen[v]!=run);seen[v]=run;dist1[v]=100;};
            for(int v:line)mark(v);
            for(int v:p.active)mark(v);
            for(int v:q.active)mark(v);
            int origin=id(0,0);mark(origin);fifo[tail++]=origin;dist1[origin]=0;
            int c18=0,c20=0,c37=0;
            for(int i=0;i<tail;i++){
                int x=fifo[i],h=dist1[x];
                c18+=h==18;c20+=h==20;c37+=h==37;
                for(int u:{x-1,x+1,x-sizeD,x+sizeD})if(seen[u]==run&&dist1[u]==100){
                    dist1[u]=h+1;fifo[tail++]=u;
                }
            }
            assert((unsigned)tail==1+line.size()+p.active.size()+q.active.size());
            assert(dist1[fifo[tail-1]]==37&&seen[id(1,-1)]==run&&seen[id(2,0)]==run);
            for(int v:early)assert(seen[v]==run&&dist1[v]<18);
            auto at=[&](const Cells &seq,int h){for(int v:seq)assert(seen[v]==run&&dist1[v]==h);};
            at(l18,18);at(p.roots,20);at(q.roots,20);at(p.last,37);at(q.last,37);
            assert(c18==2&&unsigned(c20)==p.roots.size()+q.roots.size()&&unsigned(c37)==p.last.size()+q.last.size());
            names.push_back((unsigned(p.code)<<16)|q.code);
        }
        cout<<"mode "<<d<<" cumulative BFS "<<run<<endl;
        if(d==0)assert(run==36504);
        if(d==1)continue;
        sort(names.begin(),names.end());int n=unique(names.begin(),names.end())-names.begin();
        cout<<"distinct "<<n<<endl;
        assert(n==(d?4462764:36504));
    }
    assert(run==36504+4523844);
}
