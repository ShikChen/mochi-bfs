// Recover a small conflicting window and print the payoffs of every labeling.
#define RELAY_AUDIT
using Bits=unsigned long long;
static void audit_cell(int,int,Bits){}
#include "upper.cpp"
int main(){
    load();prepare();matchcost::init();budgets();
    long long best=0;int pos=0,id=-1;
    for(int h=0;h<rim::n;h++){
        auto &tab=rim::H[h];
        for(int z=1;z<65536;z++){
            if(__builtin_popcount(z)!=2)continue;
            int i=__builtin_ctz(z),j=__builtin_ctz(z&(z-1));
            if(max(abs(i/4-j/4),abs(i%4-j%4))>1)continue;
            if(!(z&0xf99f))continue;
            I each[2]={},joint=0;
            for(int mask=0;mask<4;mask++){
                int q=((mask&1)<<i)|((mask>>1)<<j);
                int a=rim::code[i][z]+rim::code[i][q];
                int b=rim::code[j][z]+rim::code[j][q];
                if(!tab.seen[i][a]||!tab.seen[j][b])continue;
                each[0]=max(each[0],tab.price[i][a]);
                each[1]=max(each[1],tab.price[j][b]);
                joint=max(joint,tab.price[i][a]+tab.price[j][b]);
            }
            I gap=each[0]+each[1]-joint;
            if(gap>best){best=gap;pos=z;id=h;}
        }
    }
    if(id<0){cout<<"No two-site example"<<endl;return 0;}
    auto &tab=rim::H[id];
    int i=__builtin_ctz(pos),j=__builtin_ctz(pos&(pos-1));
    cout<<"example "<<tab.type<<" "<<i<<" "<<j<<" "<<best<<endl;
    for(int mask=0;mask<4;mask++){
        int q=((mask&1)<<i)|((mask>>1)<<j);
        int a=rim::code[i][pos]+rim::code[i][q];
        int b=rim::code[j][pos]+rim::code[j][q];
        if(!tab.seen[i][a]||!tab.seen[j][b])continue;
        cout<<(mask&1)<<" "<<(mask>>1)<<" "<<tab.price[i][a]<<" "<<tab.price[j][b]<<endl;
    }
}
