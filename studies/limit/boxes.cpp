// Enumerate relaxed squares exactly. Usage: ./boxes n   (1 <= n <= 8).
#include <bits/stdc++.h>
using namespace std;
using U = uint64_t;
U board, leftEdge, rightEdge, interior, layers[66], result[66];
int n, best = 0;
long long calls;
U low(U x) { return x & -x; }
int card(U x) { return __builtin_popcountll(x); }
U nb(U x) {
    return ((x&~leftEdge)>>1 | (x&~rightEdge)<<1 | x<<n | x>>n) & board;
}
// For each inner cell of the current layer, choose at least one parent.
// Cells not selected from the current neighborhood can never be used later.
bool extend(U x, U unused, int level) {
    ++calls;
    layers[level]=x;
    U need=x&interior;
    if (!need) {
        if (level+1<=64) layers[level+1]=0;
        copy(layers,layers+level+2,result);
        return true;
    }
    U avail=nb(need)&unused;
    if (need&~nb(avail)) return false;
    U rest=unused&~nb(x);
    // A path above the next layer can use only rest. Keep the portion of
    // rest connected to the boundary, and discard parents unable to exit.
    U out=rest&~interior;
    while (true) {
        U e=out|(nb(out)&rest);
        if(e==out) break;
        out=e;
    }
    avail &= ~interior | nb(out);
    rest=out;
    if (need&~nb(avail)) return false;
    auto selectParents=[&](auto &&rec, U rem, U options, U chosen)->bool{
        if (!rem) return extend(chosen,rest,level+1);
        U pick=0;
        int few=5;
        for (U t=rem;t;t^=low(t)) {
            U w=nb(low(t))&options;
            int k=card(w);
            if (k<few) { few=k;pick=w; }
            if (!few) return false;
        }
        // Prefer parents on the boundary. Split by first selected option.
        while (pick) {
            U a=low((pick&~interior)?pick&~interior:pick);
            options^=a;pick^=a;
            if (rec(rec,rem&~nb(a),options,chosen|a)) return true;
        }
        return false;
    };
    return selectParents(selectParents,need,avail,0);
}
bool possible(U z) { return extend(z,board^z,0); }
// Feasibility is hereditary: after removing a zero we can keep just the
// increasing paths of the remaining zeros. Delete one candidate per step.
void search(U z, U choices) {
    if (card(z)<=best) return;
    if (possible(z)) {best=card(z); return;}
    if (card(z)==best+1) return;
    while (choices) {
        U a=low(choices); choices^=a;
        search(z^a,choices);
        if (card(z)==best+1) break;
    }
}
int main(int argc,char** argv){
    if (argc!=2 || (n=atoi(argv[1]))<1 || n>8) return 2;
    board=~U(0)>>(64-n*n);
    U black=0;
    for (int i=0;i<n;i++) for (int j=0;j<n;j++){
        U p=U(1)<<(i*n+j);
        if (!j) leftEdge|=p;
        if (j+1==n) rightEdge|=p;
        if (i&&j&&i+1<n&&j+1<n) interior|=p;
        if ((i+j)%2==0) black|=p;
    }
    mt19937 rnd(1587);
    for(int trial=0;trial<200;trial++) {
        vector<U> bits;
        for(U s=trial%2?board^black:black;s;s^=low(s))bits.push_back(low(s));
        shuffle(bits.begin(),bits.end(),rnd);
        U z=0;
        for (auto x:bits) if (possible(z|x)) z|=x;
        best=max(best,card(z));
    }
    // Recover the exact optimum even if a random witness set the initial bound.
    --best;
    search(black,black);
    if(n%2) search(board^black,board^black);
    cout<<n<<" "<<best<<"\n";
    for(int i=0;i<n;i++) for(int j=0;j<n;j++){
        int d=0;
        while(result[d] && !(result[d]>>(i*n+j)&1)) ++d;
        cout<<(result[d]?d:-1)<<(j+1==n?'\n':' ');
    }
    cerr<<n<<" relaxed "<<best<<" calls "<<calls<<"\n";
}
