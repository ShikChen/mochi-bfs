// One binary marking of every occupied position in a 4-by-4 window.
// A center sees the restriction of that marking to its 3-by-3 neighborhood.
// The base-3 representation has digit 0, 1, 2 for absent, unmarked, marked.
namespace rim {
const int states=19683;
int code[16][65536];
struct Scores {
    int type,count;
    I price[16][states];
    bool seen[16][states];
};
Scores H[3];
int n;
void input(){
    for(int i=0;i<16;i++)for(int w=1;w<65536;w++){
        int k=__builtin_ctz(w);
        int dx=k/4-i/4,dy=k%4-i%4;
        int v=0;
        if(abs(dx)<=1&&abs(dy)<=1){
            v=1;
            for(int j=0;j<3*dx+dy+4;j++)v*=3;
        }
        code[i][w]=code[i][w&(w-1)]+v;
    }
    n=index_in(4);
    for(int j=0;j<n;j++){
        auto &tab=H[j];
        tab.type=index_in(8);
        assert(tab.type==3||tab.type==5||tab.type==7);
        tab.count=index_in(100001);
        for(int p=0;p<tab.count;p++){
            int i=index_in(16),z=index_in(65536),q=index_in(65536);
            assert((z>>i&1)&&!(q&~z));
            I val=read_number();
            I &a=tab.price[i][code[i][z]+code[i][q]];
            assert(!a&&val>0);
            a=val;
        }
    }
}
I supply(int m,int r,int l,int lev){
    I ans=0;
    for(int i=0;i<16;i++){
        int z=1<<i,r5=lev>=1?z:0,r7=lev==2?z:0;
        for(int w=m;w;w&=w-1){
            int b=__builtin_ctz(w);
            int x=i/4+relay::xx[b]/2,y=i%4+relay::yy[b]/2;
            if(x<0||x>3||y<0||y>3)continue;
            z|=at(x,y);
            if(r>>b&1)r5|=at(x,y);
            if(l>>b&1)r7|=at(x,y);
        }
        for(int j=0;j<n;j++){
            auto &tab=H[j];
            int q=tab.type==3?(z^r5):tab.type==5?(r5^r7):r7;
            int k=code[i][z]+code[i][q];
            tab.seen[i][k]=true;
            ans+=tab.price[i][k];
        }
    }
    return ans;
}
I cost(int z){
    I ans=0;
    for(int j=0;j<n;j++){
        auto &tab=H[j];
        I best=0;
        for(int q=z;;q=(q-1)&z){
            I total=0;
            for(int w=z;w;w&=w-1){
                int i=__builtin_ctz(w);
                int k=code[i][z]+code[i][q];
                if(!tab.seen[i][k]){total=0;break;}
                total+=tab.price[i][k];
            }
            best=max(best,total);
            if(!q)break;
        }
        ans+=best;
    }
    return ans;
}
void report(){
    for(int j=0;j<n;j++){
        int used=0;
        for(auto &row:H[j].seen)for(bool v:row)used+=v;
        cout<<"rim type "<<H[j].type<<" entries "<<H[j].count<<" projections "<<used<<endl;
    }
}
}
