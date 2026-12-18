// Check the side-four count independently by conditioning on the two middle rows.
// Signal 0 is empty. Values 1..16 encode a four-bit stream plus one.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#ifdef NDEBUG
#error Enable assertions.
#endif
using namespace std;
using row4 = array<int,4>;
using U = uint64_t;
bool follow(int p,int q){
    return p && q && ((p-1)&7)==((q-1)>>1);
}
bool pair_ok(int p,int q){
    return p==0 || q==0 || follow(p,q) || follow(q,p);
}
bool adj(const row4 &a, const row4 &b){
    for(int i=0;i<4;i++) if(!pair_ok(a[i],b[i]))return false;
    return true;
}
int required(const row4 &a,const row4 &b){
    int res=0;
    for(int i=1;i<=2;i++){
        if(a[i] && !follow(a[i],b[i]) && !follow(a[i],a[i-1]) && !follow(a[i],a[i+1]))res|=1<<(i-1);
    }
    return res;
}
U weight(const row4 &a,int i){
    // 0110 can be written once literally or in 16 different ways using stars.
    U t=1;
    for(int j=i%2;j<4;j+=2)if(a[j]==7)t*=17;
    return t;
}
int main(){
    vector<row4> r;
    for(int a=0;a<=16;a++)for(int b=0;b<=16;b++)if(pair_ok(a,b))
    for(int c=0;c<=16;c++)if(pair_ok(b,c))for(int d=0;d<=16;d++)if(pair_ok(c,d))
        r.push_back({a,b,c,d});
    int n=r.size();
    vector<array<U,4>> top(n),bot(n);
    for(int i=0;i<n;i++)for(const auto &a:r)if(adj(r[i],a)){
        for(int bits=0;bits<4;bits++){
            if((bits&1)&&!follow(r[i][1],a[1]))continue;
            if((bits&2)&&!follow(r[i][2],a[2]))continue;
            top[i][bits]+=weight(a,0);
            bot[i][bits]+=weight(a,3);
        }
    }
    // At most 17^8 choices for the two middle signals. Nonnegative terms
    // are accumulated in 128 bits. Even the 5^64 bound can be replaced here
    // by the sharper n^4 * 17^8, since n counts compatible rows.
    __uint128_t z=0;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(adj(r[i],r[j])){
        z+=(__uint128_t)weight(r[i],1)*weight(r[j],2)*top[i][required(r[i],r[j])]*bot[j][required(r[j],r[i])];
    }
    assert(z==1371575494787433ULL);
    cout<<"rows "<<n<<" Z2 "<<U(z)<<'\n';
}
