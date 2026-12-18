// Start with the D edge, already priced. Output the seven sites on the L edge.
#include "frontier.hpp"
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int cut;
    cin>>H>>W>>target>>cut;
    setup();
    assert(H*W<=160 && (H+1)*(W+1)<512);
    assert(3<=H && H<=11 && 1<=W && W<=20 && 0<cut && cut<H-1);
    assert(cut+1<=6 && H-cut<=6);
    for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
        dom[i][j]=1;
        if(j<W&&i<H)cin>>dom[i][j];
        assert(dom[i][j]>0&&dom[i][j]<(i==H-1?8:128));
    }
    for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
        cin>>legal[i][j];assert(i==H?legal[i][j]==-1:(legal[i][j]==0||legal[i][j]==1));
    }
    for(int j=0;j<W;j++){
        cin>>allow[j];
        assert(0<=allow[j] && allow[j]<32);
    }
    assert(cin);
    Slice top(0,cut),bot(cut,H-1);
    Store *A=&blocks[0],*B=&blocks[1];
    // Until we start writing the output word, the highest score for
    // each frontier dominates. Thereafter keep all scores and prefix sets.
    int n;cin>>n;
    for(int i=0;i<n;i++){
        Key k;int val;cin>>k>>val;assert(cin);
        auto &e=A->find(k);e.v=max(e.v,val+1);
    }
    int seam=max(1,W-7);

    int peak=0;
    long long num=0;
    for(int j=0;j<=W;j++)for(int i=0;i<=H;i++){
        B->clear();
        for(int ix=1;ix<=A->N;ix++){auto x=A->data[ix].key;int score=j<seam?A->data[ix].v-1:x&127;if(j>=seam)x>>=7;
            int parent=j<seam?1:A->data[ix].v;
            // a c   Only d is new. This is the last face of a.
            // b d
            int a=getv(x,H),b=i==H?0:getv(x,i),c=i?getv(x,i-1):0;

            for(int m=dom[i][j];m;m&=m-1){
                int d=__builtin_ctz(m);
                int z=apply(a,b,c,d,legal[i][j]);if(z<0)continue;
                int hi=z>>12;
                int val=z&15;
                if(pending(val)&&i!=H-1){
                    // Only the very next face can still serve b.
                    int f=i+1<H?label(getv(x,i+1)):0;
                    if((f&&f!=val&&f!=val+1)||(d&&d!=val&&d!=val+1))continue;
                    if(d!=val+1&&f!=val+1&&(i+1>=H||!(dom[i+1][j]>>(val+1)&1)))continue;
                }
                Key y=put(x,H,z&15);
                if(i)y=put(y,i-1,(z>>4)&15);
                if(i<H)y=put(y,i,(z>>8)&15);
                if(i==H&&j&&(allow[j-1]>>digit(a)&1)==0)continue;
                int val2=score+(hi==1);
                int ni=i==H?0:i+1, nj=j+(i==H);
                assert(val2<128);
                if(val2+top.bound(y,ni,nj)+bot.bound(y,ni,nj)<target)continue;
                if(i==H&&j>seam){
                   Node u={};
                   u[digit(a)]=parent;
                   parent=intern(u);
                }
                if(nj<seam){
                    auto& rec=B->find(y);
                    rec.v=max(rec.v,val2+1);
                    continue;
                }
                auto& e=B->find((y<<7)+val2);
                e.v=unite(e.v,parent);
            }
        }
        swap(A,B);
        peak=max(peak,int(A->N));num+=A->N;

    }
    // Compress the result by removing nodes unreachable from all scores.
    cerr<<peak<<" "<<num<<" "<<used<<" "<<total<<"\n";
    static int ids[T], cnt=1;
    ids[1]=1;
    for(int i=1;i<=A->N;i++)ids[A->data[i].v]=1;
    for(int i=total;i>=2;i--)if(ids[i])
        for(int j:nodes[i])if(j)ids[j]=1;
    for(int i=2;i<=total;i++)if(ids[i])ids[i]=++cnt;
    cout<<A->N<<" "<<cnt<<" "<<(W-seam)<<endl;
    for(int i=1;i<=A->N;i++)assert(A->data[i].key<128);
    for(int i=1;i<=A->N;i++)cout<<A->data[i].key<<" "<<ids[A->data[i].v]<<endl;
    for(int i=2;i<=total;i++)if(ids[i]){
        for(auto p:nodes[i])cout<<ids[p]<<" ";
        cout<<"\n";
    }

}
