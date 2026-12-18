// Last eight steps in diagonal coordinates. Each vertex has a domain mask.
// Positions just outside the matrix are empty. Face payments are read separately.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Key = uint64_t;
int getv(Key x,int i){return (x>>(4*i))&15;}
Key put(Key x,int i,int v){return x^(Key(v^getv(x,i))<<(4*i));}
// 1,2,3 mean t=1,3,5. 4 means t=7 (already has a predecessor).
// 5 is a fixed blocker. Add 8 to 1..3 once a predecessor has been seen.
int label(int x){return x&7;}
bool pending(int x){return 1<=x && x<=3;}
int main(){
    int id,H,W,send;
    while(cin>>id>>H>>W>>send){
        assert(H>0&&H<=14&&W>0);
        vector<vector<int>> dom(H+1, vector<int>(W+1,1));
        vector<vector<int>> pay(H+1, vector<int>(W+1));
        for(int i=0;i<H;i++)for(int j=0;j<W;j++){
            cin>>dom[i][j]; assert(dom[i][j]>0&&dom[i][j]<64);
        }
        // 0 excluded, 1 score if supplied, 2 allow free supply when empty.
        for(auto &r:pay)for(int &x:r){cin>>x; assert(cin&&x>=0&&x<=2);}
        auto can=[&](int i,int j,int l){
            return i>=0&&i<H&&j<W&&(dom[i][j]>>l&1);
        };
        unordered_map<Key,int> A,B;
        A[0]=0;
        int peak=0;
        long long total=0;
        for(int j=0;j<W;j++)for(int i=0;i<=H;i++){
            B.clear();
            // a b are in the previous column, c d in this one.
            // a c form the upper row. Only d is new.
            for(auto [x,score]:A){
                int a=getv(x,H),b=i==H?0:getv(x,i),c=i?getv(x,i-1):0;
                for(int bits=dom[i][j];bits;bits&=bits-1){
                    int d=__builtin_ctz(bits);
                    int lo=99,hi=0;
                    for(int z:{label(a),label(b),label(c),d})
                        if(z)lo=min(lo,z),hi=max(hi,z);
                    int up=hi==lo+1?lo:0;
                    auto mark=[&](int v){return pending(v)&&v==up?v+8:v;};
                    if(pending(mark(a)))continue;
                    int p=mark(b),q=mark(c);
                    if(pending(p)){
                        // Only one future face touches b, below this one.
                        int f=i+1<H?label(getv(x,i+1)):0;
                        auto ok=[&](int z){return z==0||z==p||z==p+1;};
                        if(!ok(d)||!ok(f))continue;
                        if(d!=p+1&&f!=p+1&&!can(i+1,j,p+1))continue;
                    }
                    if(pending(q)){
                        // The two remaining faces of c are on its right.
                        auto possible=[&](int l,int z){
                            if(z!=0&&z!=q&&z!=q+1)return false;
                            return z==q+1||can(i-1,j+1,q+1)||can(l,j+1,q+1);
                        };
                        if(!possible(i,d)&&!possible(i-2,i>=2?label(getv(x,i-2)):0))continue;
                    }
                    Key y=put(x,H,p);
                    if(i)y=put(y,i-1,q);
                    if(i<H)y=put(y,i,mark(d));
                    int gain=(hi==1&&pay[i][j]>0)||(hi==0&&pay[i][j]==2);
                    auto &best=B[y];best=max(best,score+gain);
                }
            }
            A.swap(B);
            peak=max(peak,int(A.size()));
            total+=A.size();
        }
        // On the final boundary only t=1 or old fixed sites can be present.
        // No remaining face can connect t=1 to t=3, so check all flags now.
        vector<int> best(1<<(H+1),-1);
        for(auto [x,value]:A){
            int v[17]={};
            bool ok=true;
            for(int i=0;i<H;i++){
                int a=getv(x,i);
                v[i+1]=label(a);
                assert(v[i+1]==0||v[i+1]==1||v[i+1]==5);
                if(pending(a))ok=false;
            }
            if(!ok)continue;
            int mask=0;
            for(int i=0;i<=H;i++){
                int high=max(v[i],v[i+1]);
                if(send){
                    assert(pay[i][W]==0);
                    if(high==1)mask|=1<<i;
                }else if(pay[i][W]){
                    if(high==1||(!high&&pay[i][W]==2))value++;
                    else if(!high)mask|=1<<i;
                }
            }
            best[mask]=max(best[mask],value);
        }
        cout<<id<<" "<<peak<<" "<<total;
        for(int i=0;i<int(best.size());i++)if(best[i]>=0)cout<<" "<<i<<" "<<best[i];
        cout<<endl;
    }
}
