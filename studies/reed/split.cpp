#include "logic.h"
int main(int argc,char**argv){
 int b=atoi(argv[1]); ifstream f("top"+to_string(b),ios::binary);assert(f);
 U z; long a=0,c=0;
 vector<pair<U,Pack>> rows;
 U mask=0; for(int i=0;i<5;i++)mask|=28ULL<<(5*i);
 while(f.read((char*)&z,8)){
    Pack v;
    if(b==2){f.read((char*)&v,4);assert(f);}else v=z,z>>=32;
    a++;
    if((z>>20)>=8)continue;
    if(b==2&&((z&3)==0||(z&3)==3))continue;
    rows.emplace_back(z,v);c++;
 }
 sort(rows.begin(),rows.end(),[&](auto x,auto y){U p=x.first&mask,q=y.first&mask;return p==q?x.first>y.first:p<q;});
 int saved=0;
 ofstream g("slim"+to_string(b),ios::binary);
 for(int i=0;i<(int)rows.size();i++){
    auto [k,v]=rows[i];Pack peak=0;
    for(int j=i-1;j>=0&&(rows[j].first&mask)==(k&mask);j--)
        if((rows[j].first&k)==k)peak=pointwise(peak,rows[j].second);
    if(pointwise(peak,v)==peak)continue;
    saved++;
    if(b==2){g.write((char*)&k,8);g.write((char*)&v,4);}
    else{U u=(k<<32)+v;g.write((char*)&u,8);}
 }
 cerr<<b<<" "<<a<<" "<<c<<" "<<saved<<endl;
}
