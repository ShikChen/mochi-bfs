// Exact corner optimum for 1..8. Writes an optimal board to standard output.
#include <bits/stdc++.h>
using namespace std;
using U = uint64_t;
U full, L, R, C, witness = 1;
int n, best = 1;
U nb(U x){
    return ((x&~L)>>1 | (x&~R)<<1 | x<<n | x>>n) & full;
}
int pc(U x){ return __builtin_popcountll(x); }
// Each needed parent of a minimum-size witness must have a private child.
bool possible(U z,U choices){
    for(U v=z;v;v&=v-1){
        U k=v&-v;
        if(!(nb(k)&choices&~nb(z^k))) return false;
    }
    return true;
}
void dfs(U z,U rem,U path){
    U a=nb(z)&rem;
    if(pc(a)>best){ best=pc(a); witness=path|a; }
    U b=rem^a;
    if(max(pc(b&C),pc(b&~C))<=best || !possible(z,a)) return;
    U options=a&nb(b);
    for(U u=options;u;u=(u-1)&options)
        if(possible(z,u) && possible(u,b)) dfs(u,b,path|u);
}
int main(int argc,char**argv){
    if(argc!=2 || (n=atoi(argv[1]))<1 || n>8) return 2;
    full=~U(0)>>(64-n*n);
    for(int i=0;i<n;i++)for(int j=0;j<n;j++){
        U q=U(1)<<(i*n+j);
        if(!j)L|=q;
        if((i+j)&1)C|=q;
    }
    R=L<<(n-1);
    dfs(1,full^1,1);
    cout<<n<<" "<<n<<"\n";
    for(int i=0;i<n;i++){
        for(int j=0;j<n;j++)
            cout<<(!i&&!j?'S':(witness>>(i*n+j)&1?'#':'.'));
        cout<<"\n";
    }
    cerr<<n<<" corner "<<best<<"\n";
}
