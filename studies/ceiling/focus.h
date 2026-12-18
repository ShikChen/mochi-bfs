// Charge only actual targets at age 5 and age 7, and account separately
// for all whites adjacent to X3. All masks use relay's ordering.
#include <unordered_map>
namespace focus {
using U=unsigned long long;
using I=long long;
using relay::xx;using relay::yy;using relay::cx;using relay::cy;using relay::norm;
U alt=0,starts[2],layers[2];
I w[62],sum=0;
int n=0;
std::unordered_map<long long,U> table;
int share[8],face[8],adj[4];
void init(){
    for(int i=0;i<8;i++){
        for(int j=0;j<8;j++)if(norm(xx[j]-xx[i],yy[j]-yy[i])==2)share[i]|=1<<j;
        for(int j=0;j<4;j++)if(norm(cx[j]-xx[i],cy[j]-yy[i])==1)face[i]|=1<<j,adj[j]|=1<<i;
    }
}
long long base(int h,int k,int p,int q,int d,int old,int other){
    return ((((((h*3LL+k)*15+7+p)*15+7+q)*2+d)*2+old)*2+other)*2048;
}
U add(int target,int rev,I weight){
    assert(target>=0&&target<=1&&rev>=0&&rev<=1&&n<62);
    U one=1ULL<<n;w[n++]=weight;sum+=weight;
    if(rev)alt|=one;
    starts[0]|=one;
    layers[0]|=one;
    if(target)layers[1]|=one;
    return one;
}
void allow(U mask,int h,int k,int p,int q,int d,int old,int other,int z){
    assert((h==5||h==7)&&k>=0&&k<3&&std::abs(p)<=7&&std::abs(q)<=7&&d>=0&&d<=1);
    assert((layers[(h-5)/2]&mask)&&(!k||(h==5&&(layers[1]&mask))));
    assert(old>=0&&old<=1&&other>=0&&other<=1&&0<=z&&z<2048);
    table[base(h,k,p,q,d,old,other)+z]|=mask;
}
U query(long long k){
    auto it=table.find(k);
    return it==table.end()?0:it->second;
}
U step(int h,int k,int x,int y,int i,int old,int other,int z1,int z2){
    int dx=xx[i]/2,dy=yy[i]/2,p,q;
    if(dx&&dy){p=x*dx;q=y*dy;if(p>q)std::swap(p,q);}
    else if(dx){p=x*dx;q=std::abs(y);}
    else{p=y*dy;q=std::abs(x);}
    long long code=base(h,k,p,q,dx&&dy,old,other);
    return query(code)|query(code+z1)|query(code+z2);
}
int cnt(int m){return __builtin_popcount(m);}
bool sees(int m,int x,int y){
    for(int z=m;z;z&=z-1){
        int i=__builtin_ctz(z);
        if(norm(xx[i]-x,yy[i]-y)==1)return true;
    }
    return false;
}
// A possible 3 -> 2 -> 1 -> 0 continuation through a known neighbor of age 3.
U first(int m,int r,int a){
    U cells=0;
    for(int i=0;i<8;i++)if((m&~r)>>i&1 && (a&face[i])){
        for(int j=0;j<4;j++){
            int u=xx[i]+cx[j],v=yy[i]+cy[j];
            if(norm(u,v)==1||sees(r,u,v))continue;
            for(int k=0;k<4;k++){
                int x=u+cx[k],y=v+cy[k];
                if(!x&&!y)continue;
                if(norm(x,y)==2){
                    int t=(x/2)*3+y/2+4;t-=t>4;
                    if((m>>t&1)||(a&face[t]))continue;
                }
                for(int t=0;t<4;t++)cells|=1ULL<<((x+cx[t]+5)*3+(y+cy[t]+5)/2);
            }
        }
    }
    return cells;
}
I eval(int m,int r,int l,int g,int age,int a,int b,int *counts=nullptr){
    if(!n)return 0;
    int total=0;
    for(int i=0;i<4;i++)total+=!(g&adj[i]);
    if(counts)for(int i=0;i<n;i++)counts[i]+=total;
    I ans=total*sum;
    if(age==0)return ans;
    int z1[8],z2[8];
    U yes=first(m,r,a);
    int old=age==2;
    for(int i=0;i<8;i++){
        int m1=cnt(share[i]&m),r1=cnt(share[i]&r),l1=cnt(share[i]&l);
        int a1=cnt(face[i]&a),b1=cnt(face[i]&b);
        z1[i]=1+((5*r1+m1-r1)*3+a1);
        z2[i]=100+(((5*m1+r1)*5+l1)*3+a1)*3+b1;
    }
    for(int h=5;h<=5+2*old;h+=2)for(int x=-h;x<=h;x+=2)for(int y=-h;y<=h;y+=2){
        if(norm(x,y)==1||sees(m,x,y))continue;
        U in=h==5&&(yes>>((x+5)*3+(y+5)/2)&1)?starts[0]:0,out=0;
        if(old&&norm(x,y)<=5){
            int p=std::abs(x),q=std::abs(y);if(p>q)std::swap(p,q);
            U t=query(base(5,2,p,q,0,0,0));
            if(h==5)out|=t;else in|=t;
        }
        for(int z=r;z;z&=z-1){
            int i=__builtin_ctz(z),other=l>>i&1,early=g>>i&1;
            int u=x-xx[i],v=y-yy[i];
            if((h==5||other)&&norm(u,v)<=h){
                U before=early?~0ULL:0ULL;
                if(old!=other)before^=alt;
                if(before)out|=before&step(h,0,x,y,i,old,other,z1[i],z2[i]);
                if(~before)in|=~before&step(h,0,u,v,7-i,other,old,z1[i],z2[i]);
            }
            if(h==5&&other&&(old?early:bool(b&face[i])))
                out|=step(5,1,x,y,i,old,1,z1[i],z2[i]);
            if(h==7&&norm(u,v)<=5&&(other?!early:bool(b&face[i])))
                in|=step(5,1,u,v,7-i,other,1,z1[i],z2[i]);
        }
#ifdef FOCUS_AUDIT
        record_focus(x,y,in&~out);
#endif
        for(U t=in&~out;t;t&=t-1){
            int i=__builtin_ctzll(t);ans+=w[i];
            if(counts)counts[i]++;
        }
    }
    return ans;
}
}
