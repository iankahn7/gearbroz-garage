/* exh.c - pressure waves in a real exhaust layout, one engine at a time.
   cylinder blowdown -> primary pipes -> collector and catalyst -> front pipe -> (V8: crossover) -> mid pipe -> muffler or none -> split -> tips -> open air.
   usage: exh car rpm cycles pevo_bar tport_K var seed noise steep out.raw     writes float32 stereo at 48 kHz, exactly `cycles` engine cycles long, periodic */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define FS 96000.0
#define P0 84000.0          /* Albuquerque air: about 0.83 atmospheres */
#define PI 3.14159265358979
typedef double D;
static unsigned long sd=1; static D rnd(void){ sd=sd*6364136223846793005UL+1442695040888963407UL; return ((sd>>33)/2147483648.0)*2-1; }
typedef struct { D *b; int n, w; D len, A, c, rho, Y, g, lp, z, st; } Line;       /* one travelling wave */
typedef struct { Line f, r; } Pipe;                                                 /* forward and returning */
static void mk(Line*l,D L,D A,D T,D loss,D fc,D steep){ l->c=sqrt(1.36*287*T); l->rho=P0/(287*T); l->A=A; l->Y=A/(l->rho*l->c); l->len=L/l->c*FS; l->n=(int)(l->len*1.6)+16; l->b=calloc(l->n,sizeof(D)); l->w=0; l->g=pow(loss,L); l->lp=1-exp(-2*PI*fc/pow(L+.15,.7)/FS); l->z=0; l->st=steep; }
static void pipe(Pipe*p,D L,D A,D T,D loss,D fc,D steep){ mk(&p->f,L,A,T,loss,fc,steep); mk(&p->r,L,A,T,loss,fc,steep); }
static D rd(Line*l,D d){ D x=l->w-d; while(x<0)x+=l->n; int i=(int)x; D f=x-i; int j=(i+1)%l->n; return l->b[i%l->n]*(1-f)+l->b[j]*f; }
/* loud waves outrun quiet ones: the crest arrives early, which is what puts the edge on a hard pull */
static D outp(Line*l){ D v=rd(l,l->len), m=l->st*.86*v/P0; if(m>.10)m=.10; if(m<-.08)m=-.08; v=rd(l,l->len*(1-m)); l->z+=l->lp*(v-l->z); return l->z*l->g; }
static void in(Line*l,D v){ l->b[l->w]=v; l->w=(l->w+1)%l->n; }
/* any number of pipe ends meeting: pressure is shared, flow adds up */
static void join(int n,D*pi,D*Y,D*po){ D a=0,b=0; for(int i=0;i<n;i++){a+=2*Y[i]*pi[i]; b+=Y[i];} D p=a/b; for(int i=0;i<n;i++)po[i]=p-pi[i]; }
#define AR(d) (PI*(d)*(d)/4)
static D KX=.52; int main(int c,char**a){ if(getenv("KX"))KX=atof(getenv("KX"));
  int v8=a[1][0]=='m'; D rpm=atof(a[2]); int cyc=atoi(a[3]); D pevo=atof(a[4])*1e5,Tp=atof(a[5]),var=atof(a[6]); sd=atoi(a[7])*7919+13; D nz=atof(a[8]),steep=atof(a[9]);
  int N=v8?8:4; D bore=v8?.093:.094,stroke=v8?.0927:.086,rod=v8?.1507:.1293,cr=v8?12.0:12.5; D Ab=AR(bore),Vd=Ab*stroke,Vc=Vd/(cr-1);
  D evo=v8?132:135,evc=v8?368:372,lift=v8?.0115:.0095,vd=v8?.032:.030;   /* degrees after firing top centre */
  int foV[8]={0,630,450,180,90,360,540,270}; /* firing angle of cylinder 1..8 in 1-5-4-8-6-3-7-2 */
  int foB[4]={0,360,180,540};                /* 1-3-2-4 */
  Pipe prim[8],cat[2],front[2],x[2],mid[2],muf[2],out[2],tip[4]; D Tm=Tp*.86,Tt=Tp*.66;
  D pl[8]={.30,.345,.39,.43,.31,.35,.40,.44},pb[4]={.46,.50,.52,.475};
  for(int i=0;i<N;i++) pipe(&prim[i],v8?pl[i]:pb[i],AR(v8?.042:.040),Tp,.90,9000,steep*.5);
  int B=v8?2:1; for(int b=0;b<B;b++){
    pipe(&cat[b],.24,AR(v8?.098:.105),Tp*.98,.30,2600,0); pipe(&front[b],v8?1.10+.04*b:.95,AR(v8?.0605:.057),Tm,.93,7200,steep);
    pipe(&mid[b],v8?1.75+.06*b:1.55,AR(v8?.0605:.060),Tm*.86,.93,6800,steep);
    pipe(&muf[b],v8?.40:.34,AR(v8?.150:.118),Tt*1.05,v8?.33:.50,v8?1900:2600,0); pipe(&out[b],v8?.34:.42,AR(v8?.0635:.060),Tt,.95,8000,steep*.5); }
  int nt=v8?4:2; D tl[4]={.30,.34,.31,.355},tb[2]={1.16,1.44}; for(int i=0;i<nt;i++) pipe(&tip[i],v8?tl[i]:tb[i],AR(v8?.056:.0605),Tt*.95,.95,8200,steep*.4);
  /* the free pipe ends: long waves turn back, short ones escape */
  D ar=v8?.049:.060,ct=tip[0].f.c,rlp=1-exp(-2*PI*(ct/(2*PI*ar)*.82)/FS),rz[4]={0},uz[4]={0};
  D per=120.0/rpm*FS; long tot=(long)llround(per*cyc); D *mix=calloc(tot*2,sizeof(D)); 
  D *cv=malloc(sizeof(D)*N*(cyc+2)); for(int i=0;i<N*(cyc+2);i++) cv[i]=1+var*(rnd()*.62+rnd()*.38); D *ns=malloc(sizeof(D)*tot*4); for(long i=0;i<tot*4;i++) ns[i]=rnd();
  D cylk[8]; for(int i=0;i<8;i++) cylk[i]=1+.05*rnd();
  D m[8]={0},T[8],po[8]={0}; int op[8]={0}; for(int i=0;i<8;i++)T[i]=Tp; D nlp[4]={0},nhp[4]={0}; D cl=0,cr2=0; int warm=cyc>14?1:2; long pre=(long)llround(per*cyc)*warm;
  float*tr=0; long tn=0; D tha=0,pnow=pevo; if(getenv("TRAJ")){ FILE*q=fopen(getenv("TRAJ"),"rb"); fseek(q,0,SEEK_END); tn=ftell(q)/8; fseek(q,0,SEEK_SET); tr=malloc(tn*8); if(fread(tr,8,tn,q)!=(size_t)tn)return 2; fclose(q); tot=tn*64; free(mix); mix=calloc(tot*2,sizeof(D)); free(ns); ns=malloc(sizeof(D)*tot*4); for(long i=0;i<tot*4;i++) ns[i]=rnd(); pre=0; }
  for(long s=-pre;s<tot;s++){ long k=((s%tot)+tot)%tot; D th=fmod((D)k/per*720.0,720.0*cyc); if(tr){ long j=s/64; D rp=tr[j*2]; pnow=tr[j*2+1]*1e5; per=120.0/(rp<1?1:rp)*FS; tha+=720.0/per; th=fmod(tha,720.0*cyc); } 
    D pin[8]; for(int i=0;i<N;i++){ D f=v8?foV[i]:foB[i],l=th-f; if(l<0)l+=720.0*cyc; int cy=(int)(l/720)%cyc; l=fmod(l,720.0); D ar_=l*PI/180,sq=stroke/2,yy=sq*(1-cos(ar_))+rod-sqrt(rod*rod-sq*sq*sin(ar_)*sin(ar_)); D V=Vc+Ab*yy; D back=outp(&prim[i].r); D U=0,Yp=prim[i].f.Y;
      if(l>=evo&&l<evc){ if(!op[i]){ op[i]=1; D pe=pnow*cv[cy*N+i]*cylk[i]; T[i]=Tp*1.18; m[i]=pe*V/(287*T[i]); } D u=(l-evo)/(evc-evo),lf=lift*pow(sin(PI*u),1.6); D Av=2*PI*vd*.5*lf*2*.62; D Amax=2*AR(vd)*.72; if(Av>Amax)Av=Amax; D Pc=m[i]*287*T[i]/V, Pp=P0+back*2+po[i]*0; if(Pp<.3*P0)Pp=.3*P0; D hi=Pc>Pp?Pc:Pp,lo=Pc>Pp?Pp:Pc,pr=lo/hi; if(pr<.533)pr=.533; D md=Av*hi/sqrt(287*T[i])*sqrt(2*1.36/.36*(pow(pr,2/1.36)-pow(pr,2.36/1.36))); if(Pc<Pp)md=-md; 
        /* the port cannot swallow more than the pipe lets it: a few steps toward the pressure both sides agree on */
        for(int q=0;q<3;q++){ D U1=md/prim[i].f.rho, Pq=P0+2*back+U1/Yp; hi=Pc>Pq?Pc:Pq; lo=Pc>Pq?Pq:Pc; if(lo<.2*hi)lo=.2*hi; pr=lo/hi; if(pr<.533)pr=.533; D m2=Av*hi/sqrt(287*T[i])*sqrt(fmax(0,2*1.36/.36*(pow(pr,2/1.36)-pow(pr,2.36/1.36)))); if(Pc<Pq)m2=-m2; md=.5*md+.5*m2; }
        D dm=md/FS; if(dm>m[i]*.2)dm=m[i]*.2; D m0=m[i]; m[i]-=dm; 
        D V2; { D l2=(l+720/per)*PI/180,y2=sq*(1-cos(l2))+rod-sqrt(rod*rod-sq*sq*sin(l2)*sin(l2)); V2=Vc+Ab*y2; } T[i]*=pow(m[i]/m0,.36)*pow(V/V2,.36); if(T[i]<350)T[i]=350; U=md/prim[i].f.rho; } else op[i]=0;
      pin[i]=back+U/Yp; }
    for(int b=0;b<B;b++){ int n=v8?4:4; D p[9],Y[9],q[9]; for(int i=0;i<4;i++){ int id=v8?b*4+i:i; p[i]=outp(&prim[id].f); Y[i]=prim[id].f.Y; } p[4]=outp(&cat[b].r); Y[4]=cat[b].f.Y; join(5,p,Y,q); for(int i=0;i<4;i++) in(&prim[v8?b*4+i:i].r,q[i]); in(&cat[b].f,q[4]); (void)n; }
    for(int i=0;i<N;i++) in(&prim[i].f,pin[i]);
    D fo[2],mr[2]; for(int b=0;b<B;b++){ D p[2]={outp(&cat[b].f),outp(&front[b].r)},Y[2]={cat[b].f.Y,front[b].f.Y},q[2]; join(2,p,Y,q); in(&cat[b].r,q[0]); in(&front[b].f,q[1]); fo[b]=outp(&front[b].f); mr[b]=outp(&mid[b].r); }
    if(v8){ /* crossover: part of each bank passes straight on, part is shared */ D p[4]={fo[0],fo[1],mr[0],mr[1]},Y[4]={front[0].f.Y,front[1].f.Y,mid[0].f.Y,mid[1].f.Y},q[4]; join(4,p,Y,q); D kx=KX; D s0[2]={fo[0],mr[0]},y0[2]={Y[0],Y[2]},t0[2],s1[2]={fo[1],mr[1]},y1[2]={Y[1],Y[3]},t1[2]; join(2,s0,y0,t0); join(2,s1,y1,t1);
      in(&front[0].r,kx*q[0]+(1-kx)*t0[0]); in(&mid[0].f,kx*q[2]+(1-kx)*t0[1]); in(&front[1].r,kx*q[1]+(1-kx)*t1[0]); in(&mid[1].f,kx*q[3]+(1-kx)*t1[1]); }
    else { D p[2]={fo[0],mr[0]},Y[2]={front[0].f.Y,mid[0].f.Y},q[2]; join(2,p,Y,q); in(&front[0].r,q[0]); in(&mid[0].f,q[1]); }
    D L=0,R=0; for(int b=0;b<B;b++){ D mf=outp(&mid[b].f),mu=outp(&muf[b].r); { D p[2]={mf,mu},Y[2]={mid[b].f.Y,muf[b].f.Y},q[2]; join(2,p,Y,q); D st=v8?.55:.72; /* straight-through core: most of the wave never sees the packing */ in(&mid[b].r,q[0]*(1-st)); in(&muf[b].f,q[1]*(1-st)+mf*st); }
      D ue=outp(&muf[b].f),ob=outp(&out[b].r); { D p[2]={ue,ob},Y[2]={muf[b].f.Y,out[b].f.Y},q[2]; join(2,p,Y,q); D st=v8?.55:.72; in(&muf[b].r,q[0]*(1-st)); in(&out[b].f,q[1]*(1-st)+ue*st); }
      D oe=outp(&out[b].f); int t0=v8?b*2:0; D p[3]={oe,outp(&tip[t0].r),outp(&tip[t0+1].r)},Y[3]={out[b].f.Y,tip[t0].f.Y,tip[t0+1].f.Y},q[3]; join(3,p,Y,q); in(&out[b].r,q[0]); in(&tip[t0].f,q[1]); in(&tip[t0+1].f,q[2]);
      for(int j=0;j<2;j++){ int i=t0+j; D e=outp(&tip[i].f); rz[i]+=rlp*(e-rz[i]); D ref=-.965*rz[i]; in(&tip[i].r,ref); D u=tip[i].f.Y*(e-ref); D du=(u-uz[i])*FS; uz[i]=u; D rad=1.2/(4*PI)*du; 
        D vel=fabs(u)/tip[i].f.A; D nn=ns[(k*4+i)%(tot*4)]; nlp[i]+=.42*(nn-nlp[i]); nhp[i]+=.035*(nlp[i]-nhp[i]); rad+=nz*(nlp[i]-nhp[i])*vel*vel*.00115; if(v8?b==0:j==1)R+=rad; else L+=rad; } }
    if(s>=0){ mix[k*2]=L; mix[k*2+1]=R; } }
  /* 96k -> 48k around the loop, 47-tap */
  FILE*f=fopen(a[10],"wb"); D h[47],hs=0; for(int i=0;i<47;i++){ D t=i-23,w=.42+.5*cos(PI*t/24)+.08*cos(2*PI*t/24); h[i]=(t==0?.46:sin(PI*t*.46)/(PI*t))*w; hs+=h[i]; }
  for(long i=0;i<tot/2;i++)for(int ch=0;ch<2;ch++){ D v=0; for(int j=0;j<47;j++) v+=h[j]*mix[(((i*2+j-23)%tot+tot)%tot)*2+ch]; float o=v/hs; fwrite(&o,4,1,f); } fclose(f); return 0; }
