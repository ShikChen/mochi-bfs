// Exhaust all 4 x 4 occupied masks with every possible source.
// Any inclusion-minimal board for a prescribed layer is among these
// connected graphs, trimmed to end at its maximum distance.
#include <algorithm>
#include <cassert>
#include <iostream>
#ifdef NDEBUG
#error Keep assertions enabled
#endif
using namespace std;
int main(){
    int adj[16]={};
    for(int i=0;i<16;i++)for(int j=0;j<16;j++)
        if(abs(i/4-j/4)+abs(i%4-j%4)==1)adj[i]|=1<<j;
    int tried=0,connected=0,kept=0,withCycles=0,levels=0;
    for(int z=1;z<65536;z++)for(int root=z;root;root&=root-1){
        tried++;
        int layer[17]={root&-root},seen=layer[0],D=0;
        while(true){
            int next=0;
            for(int q=layer[D];q;q&=q-1)next|=adj[__builtin_ctz(q)];
            next&=z&~seen;
            if(!next)break;
            layer[++D]=next;seen|=next;
        }
        if(seen!=z)continue;
        connected++;
        bool ok=true;
        for(int d=0;d<D;d++){
            int required=0;
            for(int q=layer[d+1];q;q&=q-1){
                int p=layer[d]&adj[__builtin_ctz(q)];
                if(__builtin_popcount(p)==1)required|=p;
            }
            if(required!=layer[d])ok=false;
        }
        if(!ok)continue;
        kept++;
        bool cycle=false;
        int M=0,E=0;
        for(int d=0;d<D;d++){
            levels++;
            int k=__builtin_popcount(layer[d]);
            assert(k<=__builtin_popcount(layer[d+1]));
            M+=k;
            for(int q=layer[d];q;q&=q-1){
                int p=d?__builtin_popcount(layer[d-1]&adj[__builtin_ctz(q)]):0;
                assert(p<=2);
                E+=p;
            }
            cycle|=E>=M;
            assert(0<=E-M+1&&E-M+1<=k-1);
            assert(3*M<=2*16+2*4+k-2);
        }
        withCycles+=cycle;
        if(D)for(int k=1;k<=__builtin_popcount(layer[D-1]);k++){
            int sum=0;
            for(int d=0;d<D;d++)sum+=min(k,__builtin_popcount(layer[d]));
            assert(3*sum<=2*16+2*4-2*k-2);
        }
    }
    cout<<"rooted "<<tried<<" connected "<<connected<<" minimal "<<kept
        <<" cyclic prefixes on "<<withCycles<<" boards, levels "<<levels<<endl;
}
