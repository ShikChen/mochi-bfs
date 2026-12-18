// g++ -std=c++17 -O3 bounds.cpp -o bounds && ./bounds 6
// A: fixed upper-left source, target distance 2n-2. B: free edges, cap n.
// Memory grows very rapidly. The demonstration uses a single 64-bit word.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <queue>
#include <unordered_map>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error Keep assertions enabled.
#endif
using U = uint64_t;
int solve(int n, bool upper) {
    int D=upper?n:2*n-2, bits=1;
    while((1<<(bits-1))<=D+1) ++bits;
    assert(n*bits<=64);
    unordered_map<U,int> dp,nxt;
    dp[0]=0;
    U mask=(U(1)<<bits)-1;
    int shift=bits*(n-1);
    for(int i=0;i<n*n;i++){
        int x=i%n,y=i/n;
        bool root=!upper && i==0;
        bool edge=upper && (x==0||x==n-1||y==0||y==n-1);
        nxt.clear();
        for(auto [state,score]:dp){
            int up=state&mask, left=x?int(state>>shift):0;
            // 0 is blank. Otherwise 2*(t+1)+a bit indicating a missing parent.
            int u=(up>>1)-1,l=(left>>1)-1;
            auto add=[&](int t){
                bool occupied=t>=0;
                if(occupied && ((up && abs(t-u)!=1)||(left && abs(t-l)!=1)))return;
                if((up&1) && t!=u+1) return;
                bool waiting=(left&1) && t!=l+1;
                if(waiting && y==n-1) return;
                bool need=occupied && !edge && !root && !(upper && t==D)
                                    && u!=t+1 && l!=t+1;
                if(need && x==n-1 && y==n-1)return;
                U key=state>>bits;
                if((left&1) && !waiting)key^=U(1)<<(shift-bits);
                key|=U(2*(t+1)+need)<<shift;
                int &v=nxt[key];
                v=max(v,score+(t==0));
            };
            if(root) add(D);
            else {
                add(-1);
                int hi=upper?D:D-x-y;
                if(up&1){
                    if(u+1<=hi)add(u+1);
                }else if(up||left){
                    int v=up?u:l;
                    if(v>0&&v-1<=hi)add(v-1);
                    if(v+1<=hi)add(v+1);
                }else{
                    for(int t=(x+y)%2;t<=hi;t+=2)add(t);
                }
            }
        }
        dp.swap(nxt);
    }
    int best=-1;
    for(auto [state,score]:dp) {
        for(int j=0;j<n;j++)assert(!(state>>(j*bits)&1));
        best=max(best,score);
    }
    return best;
}

int brute(int n){
    int ans=0;
    vector<vector<int>> g(n*n);
    for(int i=0;i<n*n;i++)for(int j=0;j<n*n;j++)
        if(abs(i/n-j/n)+abs(i%n-j%n)==1)g[i].push_back(j);
    for(int m=1;m<(1<<(n*n));m+=2){
        vector<int> d(n*n,-1);d[0]=0;
        queue<int> q;q.push(0);
        while(!q.empty()){
            int v=q.front();q.pop();
            for(int j:g[v])if((m>>j&1)&&d[j]==-1){
                d[j]=d[v]+1;
                q.push(j);
            }
        }
        ans=max(ans,int(count(d.begin(),d.end(),2*n-2)));
    }
    return ans;
}
int main(int argc,char**argv){
    int maxn=argc>1?atoi(argv[1]):6;
    if(maxn<2||maxn>10) return 1;
    cout<<"n A B"<<endl;
    for(int n=2;n<=maxn;n+=2){
        int a=solve(n,false),b=solve(n,true);
        if(n<=4)assert(brute(n)==a);
        cout<<n<<" "<<a<<" "<<b<<endl;
    }
}
