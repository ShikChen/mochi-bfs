#include "logic.h"
int main(int argc,char **argv){
 Table t;
 for(int i=2;i<argc;i++){
    ifstream f(argv[i],ios::binary);assert(f);
    U z;Pack val;
    while(f.read((char*)&z,8)){
        f.read((char*)&val,4);assert(f&&val);
        t.add(z,val);
    }
 }
 cout<<argv[1]<<" merged "<<t.size<<"\n";
 ofstream f(argv[1],ios::binary);assert(f);
 t.each([&](U z,Pack p){f.write((char*)&z,8);f.write((char*)&p,4);});
 assert(f);
}
