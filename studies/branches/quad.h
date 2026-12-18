// One 4-by-4 window per white cell. The four inner black positions
// all see the same labels, order, and status of the central white cell.
namespace quad {
int entries;
map<int,I> table;
map<int,bool> admissible;
int encode(int m,int word,int prev,int kind){
    return ((m*256+word)*16+prev)*3+kind;
}
void input(){
    entries=index_in(100001);
    for(int j=0;j<entries;j++){
        int m=index_in(256),w=index_in(256),p=index_in(16),a=index_in(3);
        int k=encode(m,w,p,a);
        int cnt=0;for(int i=0;i<4;i++)cnt+=bool(w>>(2*i)&3);assert(cnt>=2);
        assert(!table.count(k));
        I v=read_number();assert(v>0);
        table[k]=v;
    }
}
int transpose(int i){return 2*(i%2)+i/2;}
int normal(int m,int word,int prev,int kind,int pos){
    int key=1<<29;
    for(int flip=0;flip<2;flip++){
        int v=0,g=0;
        for(int i=0;i<4;i++){
            int j=i^pos;
            if(flip)j=transpose(j);
            v|=(word>>(2*i)&3)<<(2*j);
            g|=(prev>>i&1)<<j;
        }
        int a=matchcost::black[transpose(pos)+4*flip][m];
        key=min(key,encode(a,v,g,kind));
    }
    return key;
}
I supply(int m,int r,int l,int g,int lev,int a,int b){
    I sum=0;
    for(int i=0;i<4;i++){
        int word=(lev+1)<<(2*i),prev=0;
        for(int j=0;j<4;j++)if(i!=j){
            int t=bit(j/2-i/2,j%2-i%2);
            if(m&t)word|=((l&t)?3:(r&t)?2:1)<<(2*j);
            if(g&t)prev|=1<<j;
        }
        int f=1<<(3-i);
        int k=normal(m,word,prev,(a&f)?1:(b&f)?2:0,i);
        admissible[k]=true;
        sum+=matchcost::get(table,k);
    }
    return sum;
}
I cost(int z){
    vector<int> order;
    int m[4]={};
    for(int i=0;i<4;i++)if(z&at(1+i/2,1+i%2)){
        order.push_back(i);
        m[i]=mask_at(z,1+i/2,1+i%2);
    }
    I bound=0;
    int k=int(order.size());
    // Input contains no rewards for a single occupied corner.
    if(k<2)return 0;
    do{
        // 0..u-1 at 7+, u..v-1 at 5, v..k-1 at 3.
        for(int u=0;u<=k;u++)for(int v=u;v<=k;v++){
            int word=0;
            for(int j=0;j<k;j++)word|=(j<u?3:j<v?2:1)<<(2*order[j]);
            for(int f=0;f<3;f++){
                if(f==1 && !(u==0&&v>0&&v<k))continue;
                if(f==2 && !(v==k&&u>0&&u<k))continue;
                int prev=0;
                I total=0;
                for(int i:order){
                    int key=normal(m[i],word,prev,f,i);
                    if(!admissible.count(key)){total=0;break;}
                    total+=matchcost::get(table,key);
                    prev|=1<<i;
                }
                bound=max(bound,total);
            }
        }
    }while(next_permutation(order.begin(),order.end()));
    return bound;
}
}
