// Each bit is an independent coverage inequality. Ranks go from 5 to 13.
// Black neighbors are in lexicographic order, with the origin omitted.
namespace relay {
using Mask=unsigned long long;
using Money=long long;
Mask cross[5][3][27][27][2][75], rise[5][2][14][14];
Mask starts[5],atRank[5],modes[2];
Money weight[62];
int size=0;
static constexpr int xx[8]={-2,-2,-2,0,0,2,2,2};
static constexpr int yy[8]={-2,0,2,-2,2,-2,0,2};
static constexpr int cx[4]={-1,-1,1,1},cy[4]={-1,1,-1,1};
inline int norm(int x,int y){return std::max(std::abs(x),std::abs(y));}
Mask begin(int s,int e,int mode,Money w){
    assert(0<=s&&s<=e&&e<5&&0<=mode&&mode<=1&&size<62);
    Mask bit=1ULL<<size;
    modes[mode]|=bit;starts[s]|=bit;
    for(int t=s;t<=e;t++)atRank[t]|=bit;
    weight[size++]=w;
    return bit;
}
void allow(Mask bit,int t,int k,int p,int q,int d,int c){
    assert(0<=t&&t<5&&(atRank[t]&bit));
    if(k!=0)assert(t<4&&(atRank[t+1]&bit));
    if(k==2||k==3){
        assert(0<=p&&p<=q&&q<=13);
        rise[t][k-2][p][q]|=bit;
    }else{
        assert((k==0||k==4||k==1)&&std::abs(p)<=13&&std::abs(q)<=13);
        assert(d>=0&&d<2&&c>=0&&c<75);
        cross[t][k==4?1:k==1?2:0][13+p][13+q][d][c]|=bit;
    }
}
inline Mask step(int t,int jump,int i,int u,int v,int c){
    int dx=xx[i]/2,dy=yy[i]/2,a,b;
    int diag=dx&&dy;
    if(diag){
        a=u*dx;b=v*dy;
        if(a>b)std::swap(a,b);
    }else if(dx){a=u*dx;b=std::abs(v);}
    else{a=v*dy;b=std::abs(u);}
    auto &z=cross[t][jump][13+a][13+b][diag];
    if(jump==1||!c)return z[0];
    return (z[0]&modes[0])|(z[c]&modes[1]);
}
inline Mask up(int t,int k,int x,int y){
    int a=std::abs(x),b=std::abs(y);
    if(a>b)std::swap(a,b);
    return rise[t][k][a][b];
}
Money eval(int h,int m,int r,int g,int act,int* counts=nullptr){
    int t=(h-5)/2;
    if(!atRank[t])return 0;
    int cc[8]={},child=0;
    for(int i=0;i<8;i++)if(m>>i&1){
        int common=0,lower=0,white=0;
        for(int j=0;j<8;j++)if(norm(xx[j]-xx[i],yy[j]-yy[i])==2){
            common+=r>>j&1;lower+=(m^r)>>j&1;
        }
        for(int k=0;k<4;k++)if((act>>k&1)&&norm(xx[i]-cx[k],yy[i]-cy[k])==1)white++;
        cc[i]=(5*common+lower)*3+white;
        if(white&&!(r>>i&1))child|=1<<i;
    }
    // h+2 ancestors share a white of age h+1 with this h vertex.
    // Such a white may not see a vertex of age h-2, and the
    // ancestor may not touch any h-1 white.
    int possible=0;
    if(act){
        for(int i=0;i<8;i++)if(g>>i&1){
            bool ok=false,clash=false;
            for(int k=0;k<4;k++)if(norm(xx[i]-cx[k],yy[i]-cy[k])==1){
                if(act>>k&1)clash=true;
                bool valid=true;
                for(int z=m^r;z;z&=z-1){
                    int j=__builtin_ctz(z);
                    if(norm(xx[j]-cx[k],yy[j]-cy[k])==1)valid=false;
                }
                if(valid)ok=true;
            }
            if(ok&&!clash)possible|=1<<i;
        }
    }
    Money ans=0;
    for(int x=-h;x<=h;x+=2)for(int y=-h;y<=h;y+=2){
        Mask out=up(t,act?0:1,x,y);
        if(possible){
            Mask all=atRank[t];
            for(int z=possible;z;z&=z-1){
                int i=__builtin_ctz(z);
                all&=step(t,2,i,x,y,(cc[i]/15)*15);
            }
            out|=all;
        }
        Mask in=norm(x,y)==1?starts[t]:0;
        if(t&&norm(x,y)<=h-2)in|=up(t-1,1,x,y);
        for(int z=child;z;z&=z-1){
            int i=__builtin_ctz(z);
            int u=x-xx[i],v=y-yy[i];
            if(norm(u,v)>h-2)continue;
            in|=starts[t];
            if(t){
                in|=up(t-1,0,u,v);
                int n=cc[i]/15+(cc[i]/3)%5;
                in|=step(t-1,2,7-i,u,v,n*15);
            }
        }
        for(int z=g;z;z&=z-1){
            int i=__builtin_ctz(z);
            if(norm(x-xx[i],y-yy[i])<=h)out|=step(t,0,i,x,y,cc[i]);
            if(!act)out|=step(t,1,i,x,y,0);
        }
        for(int z=r&~g;z;z&=z-1){
            int i=__builtin_ctz(z);
            int u=x-xx[i],v=y-yy[i];
            if(norm(u,v)>h)continue;
            in|=step(t,0,7-i,u,v,cc[i]);
            if(t&&norm(u,v)<=h-2)in|=step(t-1,1,7-i,u,v,0);
        }
#ifdef RELAY_AUDIT
        audit_cell(x,y,in&~out);
#endif
        for(Mask pay=in&~out;pay;pay&=pay-1){
            int i=__builtin_ctzll(pay);
            if(counts)counts[i]++;
            ans+=weight[i];
        }
    }
    return ans;
}
}
