// Join template modules on a square and test the complete square by BFS.
// python3 route.py tile seed > seed.txt
// python3 route.py square 12 | ./square seed.txt
#include <bits/stdc++.h>
using namespace std;
#ifdef NDEBUG
#error Keep assert checks enabled.
#endif
int main(int argc,char**argv){
    assert(argc==2);
    ifstream seed(argv[1]);
    int a,b,d,t;
    seed>>a>>b>>d>>t;
    assert(seed&&a==1152&&b==1536&&d==3797&&t==709372);
    vector<pair<int,int>> tile;
    for(int u=-a;u<=a;u++){
        string row;seed>>row;
        assert(seed&&int(row.size())==b+1-(u&1));
        int v=-b+(u&1);
        for(char c:row){
            if(c=='#')tile.emplace_back(u+a,v);
            else assert(c=='.');
            v+=2;
        }
    }
    int L,first,depth,n,m;
    cin>>L>>first>>depth>>n>>m;
    assert(cin&&L<=24576&&L>0&&L%2==0);
    int w=L+3;
    vector<char> board(w*w,0);
    auto position=[&](int u,int v){
        assert((u-v)%2==0&&abs(u)+abs(v)<=L);
        int x=(u+v)/2+L/2+1,y=(u-v)/2+L/2+1;
        return y*w+x;
    };
    int total=0;
    auto add=[&](int u,int v){
        int p=position(u,v);
        assert(!board[p]);
        board[p]=1;total++;
    };
    for(int i=0;i<n;i++){
        int u,v;cin>>u>>v;assert(cin);
        for(auto [x,y]:tile)add(u+x,v+y);
    }
    for(int i=0;i<m;i++){
        int u,v;cin>>u>>v;assert(cin);add(u,v);
    }
    int source=position(first,0);
    assert(board[source]);board[source]=0;
    vector<int> curr{source},next;
    int seen=0,k=0,peak=0,last=0;
    for(;!curr.empty();k++){
        last=curr.size();seen+=last;peak=max(peak,last);
        for(int p:curr)for(int dir:{1,-1,w,-w})if(board[p+dir]){
            board[p+dir]=0;
            next.push_back(p+dir);
        }
        curr.swap(next);next.clear();
    }
    assert(seen==total&&last==t*n&&k-1==d+depth);
    cout<<"side "<<L+1<<" tiles "<<n<<" reached "<<seen<<" entry depth "<<depth
        <<" final distance "<<k-1<<" last "<<last<<" peak "<<peak<<endl;
}
