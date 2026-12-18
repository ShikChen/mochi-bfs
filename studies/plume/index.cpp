#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <cstdint>
using namespace std;
using U=uint64_t;
#include "dd.h"
#ifdef NDEBUG
#error Enable assertions
#endif
using Triple=array<unsigned,3>;
unsigned ways[cap],prod[cap];
bool old[300];
unsigned linkto(unsigned right,unsigned left){
    if(!right)return 0;
    if(right==1)return left;
    if(prod[right])return prod[right];
    Node t=nodes[right];
    unsigned l=linkto(t.lo,left),h=linkto(t.hi,left);
    return prod[right]=cons(t.x,l,h);
}
unsigned countsets(unsigned k){
    if(k<=1)return k;
    if(ways[k])return ways[k];
    U n=U(countsets(nodes[k].lo))+countsets(nodes[k].hi);
    assert(n<1ULL<<32);
    return ways[k]=n;
}
int main(){
    int n;cin>>n;assert(cin&&n==266);
    for(int i=1;i<=n;i++){int t;cin>>t;old[i]=t;}
    Triple batch[3]={};
    int s,g,k;
    while(cin>>s>>g>>k){
        assert(s>=0&&s<3&&g>=0&&g<=2&&k>=0);
        Triple paths{};paths[g]=1;
        int prev=0;
        while(k--){
            int x;cin>>x;assert(cin&&x>prev&&x<=n);prev=x;
            for(int z=2;z>=g;z--){
                unsigned absent=old[x]?(z==g?0:paths[z-1]):paths[z];
                paths[z]=cons(x,absent,paths[z]);
            }
        }
        for(int z=g;z<=2;z++)batch[s][z]=unite(batch[s][z],paths[z]);
    }
    assert(cin.eof());
    unsigned no=0;
    for(int j=0;j<3;j++){
        fill(prod,prod+total,0);
        unsigned u=linkto(batch[1][2-j],batch[0][j]);
        no=unite(no,u);
    }
    unsigned all=unite(no,batch[2][2]);
    cerr<<"ZDD ordinary "<<countsets(no)<<" special "<<countsets(batch[2][2])<<" all "<<countsets(all)<<" temp nodes "<<total<<endl;
    assert(countsets(no)==271335742&&countsets(batch[2][2])==21372&&countsets(all)==271357114);
    serial[1]=1;emit(all);emit(batch[2][2]);
    cout<<"0 "<<serial[all]<<' '<<serial[batch[2][2]]<<'\n';
    cerr<<"published nodes "<<last-1<<endl;
}
