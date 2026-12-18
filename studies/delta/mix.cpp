#include "logic.h"
int main(int argc,char**argv){
 Table t;
 U z;
 ifstream f(argv[2],ios::binary);assert(f);
 while(f.read((char*)&z,8))t.add(z>>32,best(Pack(z)));
 for(int i=3;i<argc;i++){
    int ix=argv[i][0]-'0';assert(ix>0&&ix<=3);
    ifstream g(argv[i]+1,ios::binary);assert(g);Pack v;
    while(g.read((char*)&z,8)){
        g.read((char*)&v,4);assert(g&&v>0&&v<=127);
        t.add(z,v<<(ix*8));
    }
 }
 ofstream out(argv[1],ios::binary);int n=t.size;
 t.each([&](U k,Pack v){U w=(k<<32)|v;out.write((char*)&w,8);});
 cout<<"mixed "<<argv[1]<<" "<<n<<endl;assert(out);
}
