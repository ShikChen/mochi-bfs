#include "lean.h"
int main(){
 Pack mask=(1ULL<<60)-1;
 assert(31*ones==mask);
 Pack w=0xf00dd00d;
 for(int i=0;i<200000;i++){
    auto draw=[&](){w^=w<<13;w^=w>>7;w^=w<<17;return w&mask;};
    Pack a=draw(),b=draw(),inc=0,dec=0,c=0,m=0;
    for(int k=0;k<60;k+=5){
       Pack x=a>>k&31,y=b>>k&31;
       m|=max(x,y)<<k;
       if(x==31||x==1)x=2;
       c|=x<<k;
       if(x){inc|=(x+1)<<k;dec|=(x-1)<<k;}
    }
    assert(m==pointwise(a,b)&&up(c,false)==inc&&up(c,true)==dec);
 }
 cout<<"Packed arithmetic passed 200000 trials"<<endl;
}
