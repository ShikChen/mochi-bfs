#include <utility>
// Family 0 is empty, family 1 holds just the empty set.
// A nontrivial family splits on its largest element x.
struct Node{unsigned lo,hi;int x;};
constexpr int cap=1<<19;
Node nodes[cap];
unsigned uniqueNode[2*cap];
unsigned total=2;
unsigned hashDD(unsigned x,unsigned y){
 U h=(U(x)<<32)|y;
 h^=h>>30;h*=0xbf58476d1ce4e5b9ULL;
 h^=h>>27;h*=0x94d049bb133111ebULL;return h^(h>>31);
}
unsigned cons(int x,unsigned lo,unsigned hi){
 if(!hi)return lo;
 assert(nodes[lo].x<x&&nodes[hi].x<x);
 unsigned k=hashDD(lo+x*3537,hi)&(2*cap-1);
 while(unsigned id=uniqueNode[k]){
    Node t=nodes[id];
    if(x==t.x&&t.lo==lo&&t.hi==hi)return id;
    k=(k+1)&(2*cap-1);
 }
 assert(total<cap);
 nodes[total]={lo,hi,x};uniqueNode[k]=total;return total++;
}
struct Saved{unsigned a,b,c;};
Saved memo[1<<18];
unsigned unite(unsigned a,unsigned b){
 if(!a||a==b)return b;
 if(!b)return a;
 if(a>b)swap(a,b);
 Saved &r=memo[hashDD(a,b)&((1<<18)-1)];
 if(r.a==a&&r.b==b)return r.c;
 Node p=nodes[a],q=nodes[b];
 unsigned t;
 if(p.x==q.x)t=cons(p.x,unite(p.lo,q.lo),unite(p.hi,q.hi));
 else if(p.x>q.x)t=cons(p.x,unite(p.lo,b),p.hi);
 else t=cons(q.x,unite(a,q.lo),q.hi);
 r={a,b,t};return t;
}
int serial[cap],last=1;
void emit(int id){
 if(id<2||serial[id])return;
 auto t=nodes[id];emit(t.lo);emit(t.hi);
 serial[id]=++last;
 cout<<t.x<<' '<<serial[t.lo]<<' '<<serial[t.hi]<<'\n';
}
