// Use exact lattice counts to verify the exterior tree, even for long detours.
// Each horizontal/vertical run is supplied as an inclusive rectangle of cells.
// For each axis e, |G union (G+e)| = 2|G| - #neighbor pairs parallel to e.
#include <bits/stdc++.h>
using namespace std;
using I = long long;
struct Run {I x,y,u,v;};
struct Event {I y;int l,r,d;};
vector<I> xs, len;
vector<int> cnt;
void add(int i,int l,int r,int a,int b,int d) {
    if(b<=l || r<=a)return;
    int m=(l+r)/2;
    if(a<=l && r<=b)cnt[i]+=d;
    else {
        add(2*i,l,m,a,b,d);
        add(2*i+1,m,r,a,b,d);
    }
    len[i]=cnt[i]?xs[r]-xs[l]:(l+1==r?0:len[2*i]+len[2*i+1]);
}
I area(const vector<Run>& runs,int dx,int dy){
    xs.clear();
    for(auto p:runs){
        xs.push_back(p.x);
        xs.push_back(p.u+1+dx);
    }
    sort(xs.begin(),xs.end());
    xs.erase(unique(xs.begin(),xs.end()),xs.end());
    int n=xs.size();
    len.assign(4*n,0);
    cnt.assign(4*n,0);
    vector<Event> events;
    events.reserve(2*runs.size());
    for(auto p:runs){
        int l=lower_bound(xs.begin(),xs.end(),p.x)-xs.begin();
        int r=lower_bound(xs.begin(),xs.end(),p.u+1+dx)-xs.begin();
        events.push_back({p.y,l,r,1});
        events.push_back({p.v+1+dy,l,r,-1});
    }
    sort(events.begin(),events.end(),[](Event a,Event b){return a.y<b.y;});
    I result=0,y=events[0].y;
    for(auto e:events){
        result+=len[1]*(e.y-y);
        add(1,0,n-1,e.l,e.r,e.d);
        y=e.y;
    }
    return result;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    I n,R,V,k;cin>>n>>R>>V>>k;
    set<pair<I,I>> ports;
    for(int i=0;i<k;i++){I x,y;cin>>x>>y;ports.insert({x,y});}
    vector<Run> runs;
    I a,b,c,d;
    while(cin>>a>>b>>c>>d) {
        if(a>c)swap(a,c);
        if(b>d)swap(b,d);
        assert((a==c || b==d) && min(a,b)>=-R && max(c,d)<n+R);
        // Within or adjacent to the core, each contact must be a port.
        I dx=max({0LL,-c,a-(n-1)}),dy=max({0LL,-d,b-(n-1)});
        if(dx+dy<=1) {
            auto clamp1=[&](I z){return clamp(z,0LL,n-1);};
            assert(clamp1(a)==clamp1(c) && clamp1(b)==clamp1(d));
            assert(ports.count({clamp1(a),clamp1(b)}));
        }
        runs.push_back({a,b,c,d});
    }
    I v=area(runs,0,0);
    I e=4*v-area(runs,1,0)-area(runs,0,1);
    assert(v==V && e==V-1);
    cout<<"runs "<<runs.size()<<" vertices "<<v<<" induced edges "<<e<<"\n";
}
