#include <map>
struct Filter{
 vector<V*> chosen;
 vector<unsigned> entries;
 vector<U> table;
 unsigned need[5]={};
 int size=0;
 int idx[5]={};
 void setup(){
    size=chosen.size();assert(size<=5);
    if(!size)return;
    table.resize(1U<<max(0,5*size-6));
    for(int i=0;i<size;i++)idx[i]=5*chosen[i]->slot;
    for(unsigned k:entries){
        unsigned wild=0,base=0;
        for(int i=0;i<size;i++){
            int v=(k>>(5*i))&31;
            int b=v?((v&28)|(3-(v&3))):0;
            if(v<=3&&v)b|=1; // k=8 must always have predecessor in forward pass
            base|=b<<(5*i);if(v)wild|=(3-(b&3))<<(5*i);
        }
        for(unsigned mask=wild;;mask=(mask-1)&wild){
            unsigned h=base|mask;table[h>>6]|=U(1)<<(h&63);
            if(!mask)break;
        }
    }
    vector<unsigned>().swap(entries);
 }
 bool ok(U key)const{
    if(!size)return true;
    unsigned h=0;
    for(int j=0;j<size;j++)h|=((key>>idx[j])&31)<<(5*j);
    return (table[h>>6]>>(h&63))&1;
 }
};
void reverseDP(vector<Filter>& filters,const vector<array<V*,4>>&faces,int q,V(&g)[40][40]){
 vector<unsigned> A{0};vector<V*> H;
 int L=faces.size();
 const int limit=getenv("LEN")?atoi(getenv("LEN")):5;
 for(int z=L-1;z>=0;--z){
    auto f=faces[z];
    int st[4],val[4],newix[4],fn=0;
    vector<V*> full=H,live;
    for(int a=0;a<4;a++){
        V*t=f[a];
        if(!t->free()){st[a]=-1;val[a]=t->orig;continue;}
        st[a]=find(full.begin(),full.end(),t)-full.begin();
        if(st[a]==(int)full.size())newix[fn++]=a,full.push_back(t);
    }
    U require=0;
    for(int i=0;i<(int)full.size();i++){
        V* t=full[i];if(!t->seen&&t->future.front()==z)require|=3ULL<<(5*i);
        else live.push_back(t);
    }
    sort(live.begin(),live.end(),[&](auto t,auto u){
        if(t==u)return false;
        return q%2?t>u:t<u;
    });
    int num=min<int>(limit,live.size());live.resize(num);int pick[5];
    for(int i=0;i<num;i++)pick[i]=5*(find(full.begin(),full.end(),live[i])-full.begin());
    vector<unsigned>B;
    vector<U> seen(1U<<max(0,5*num-6));
    auto dfs=[&](auto&&self,int ct,U k)->void{
        if(ct){
            int j=newix[ct-1];auto t=f[j];
            for(unsigned m=t->mask;m;m&=m-1){
                int x=val[j]=__builtin_ctz(m);
                int flags=(t->keep||t->future.back()>z)?3:(x==8?1:0);
                int code=x?4*(x&7)+flags:0;
                self(self,ct-1,k|(U(code)<<(5*st[j])));
            }
            return;
        }
        Face p=match(val[0],val[1],val[2],val[3]);
        U zero=0;
        for(int j=0;j<4;j++)if(st[j]>=0){
            if(!val[j])zero|=U(3)<<(5*st[j]);
            else k|=U(p.flags(val[j]))<<(5*st[j]);
        }
        if(((k|zero)&require)!=require)return;
        unsigned h=0;
        for(int i=0;i<num;i++)h|=((k>>pick[i])&31)<<(5*i);
        U bit=U(1)<<(h&63);
        if(!(seen[h>>6]&bit)){seen[h>>6]|=bit;B.push_back(h);}
    };
    for(auto k:A){
        for(int j=0;j<4;j++)if(st[j]>=0&&st[j]<(int)H.size())val[j]=decode(k>>(5*st[j]));
        dfs(dfs,fn,k);
    }
    A.swap(B);H.swap(live);
    if(z>0){filters[z-1].entries=A;filters[z-1].chosen=H;}
    if(getenv("TRACE"))cerr<<"back "<<z<<" "<<fn<<" "<<num<<" "<<A.size()<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
 }
}
