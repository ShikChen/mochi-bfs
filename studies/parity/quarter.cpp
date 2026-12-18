// A quadrant contains 6 x 6 candidate targets and at most 5 x 5 centres.
// Allow all centres strictly outside it for testing internal reachability.
// Only the first outside strip can contribute to coverage inside a quadrant.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <cstdint>
using namespace std;
using Mask=uint64_t;
using Bits=uint32_t;
constexpr Bits cell(int i,int j){return 1u<<(5*i+j);}
constexpr Mask site(int i,int j){return Mask(1)<<(6*i+j);}
struct Patch {
    Mask hit,blocked;
    int a,b;
};
Patch add(Patch p,int x,int y){
    for(int i=0;i<6;i++)for(int j=0;j<6;j++){
        if(x-2<=i&&i<=x+1&&y-2<=j&&j<=y+1)p.hit|=site(i,j);
        if(x-1<=i&&i<=x&&y-1<=j&&j<=y)p.blocked|=site(i,j);
    }
    if(y==1)p.a=max(p.a,x);
    if(x==1)p.b=max(p.b,y);
    return p;
}
Patch parts[2][4096];
int score[25][25],witness[25][25];
Mask ext[5][5];
Bits reach(Bits r){
    constexpr Bits left=0x108421, right=left<<4;
    Bits t=r|((r&~left)>>1)|((r&~right)<<1);
    return t|(t<<5)|(t>>5);
}
int main(){
    for(int m=0;m<2;m++)for(int z=1;z<4096;z++){
        int k=1+12*m+__builtin_ctz(z);
        parts[m][z]=add(parts[m][z&(z-1)],k/5,k%5);
    }
    Bits side[5]={};
    for(int i=0;i<=4;i++){
        for(int a=0;a<=i;a++)side[i]|=cell(0,a)|cell(a,0);
        for(int j=0;j<=4;j++){
            for(int k=0;k<=i+1;k++)ext[i][j]|=site(k,0);
            for(int k=0;k<=j+1;k++)ext[i][j]|=site(0,k);
        }
    }
    const Patch origin=add({},0,0);
    int cnt=0;
    for(int x=0;x<4096;x++)for(int y=0;y<4096;y++){
        Bits mask=1u|(x<<1)|(y<<13),r=1;
        for(int k=1;k<=4;k++)r=(reach(r)|side[k])&mask;
        if(mask!=r)continue;
        cnt++;
        const Patch &p=parts[0][x],&q=parts[1][y];
        int a=max(p.a,q.a),b=max(p.b,q.b);
        Mask blocked=p.blocked|q.blocked;
        Mask hit=(p.hit|q.hit|origin.hit)&~blocked;
        for(int c=0;c<=4;c++)for(int d=0;d<=4;d++){
            int i=c*5+a,j=b*5+d;
            int v=__builtin_popcountll(hit|(ext[c][d]&~blocked));
            if(v>score[i][j]){score[i][j]=v;witness[i][j]=mask;}
        }
    }
    int best=0;int w[5]={};
    for(int a=0;a<25;a++)for(int b=0;b<25;b++)
    for(int c=0;c<25;c++)for(int d=0;d<25;d++){
        int v=score[a][b]+score[b][c]+score[c][d]+score[d][a];
        if(v>best){best=v;w[0]=w[4]=a;w[1]=b;w[2]=c;w[3]=d;}
    }
    cout<<"Quadrants "<<cnt<<" bound "<<best<<endl;
    for(int i=0;i<4;i++){
        int a=w[i],b=w[i+1];cout<<a<<" "<<b<<" "<<score[a][b]<<endl;
        for(int j=0;j<5;j++){
            for(int k=0;k<5;k++)cout<<(witness[a][b]&cell(k,j)?'#':'.');
            cout<<endl;
        }
    }
}
