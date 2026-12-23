// Quilted leather film renderer: bakes a tileable stitched panel, then films it with a moving softbox and shallow focus.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <omp.h>
typedef struct{float h,nx,ny,th,ao;}T;
static float fr(float x){return x-floorf(x);}
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
static float rnd(int x,int y,int s){return hs(x*73856093u^y*19349663u^s*83492791u)/4294967296.f;}
static int md(int a,int n){a%=n;return a<0?a+n:a;}
static float vn(float x,float y,int px,int py,int s){int i=floorf(x),j=floorf(y);float u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);
 float a=rnd(md(i,px),md(j,py),s),b=rnd(md(i+1,px),md(j,py),s),c=rnd(md(i,px),md(j+1,py),s),d=rnd(md(i+1,px),md(j+1,py),s);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;}
static float worley(float x,float y,int px,int py,int s){int i=floorf(x),j=floorf(y);float d1=9,d2=9;for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int ci=i+a,cj=j+b;
 float dx=ci+rnd(md(ci,px),md(cj,py),s)-x,dy=cj+rnd(md(ci,px),md(cj,py),s+1)-y,d=sqrtf(dx*dx+dy*dy);if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}return d2-d1;}
static int TW,TH,pat;static float PW,PH; // tile size texels, units
static T*mip[6];static int mw[6],mh[6];
static float soft(float d,float k){return d<=0?0:1-expf(-d/k);}
// returns seam distance, along-phase (stitches), pillow
static void quilt(float x,float y,float*sd,float*u,float*pil,float*pitch){
 if(pat==0||pat==3){float h=pat==0?1.35f:1.15f,n=sqrtf(1+1/(h*h)),f=x+y/h,g=x-y/h;float L=.5f*sqrtf(1+h*h);int N=pat==0?9:9;
  float a=fr(f),b=fr(g),k=.115f;
  if(pat==0){float da=fminf(a,1-a)/n,db=fminf(b,1-b)/n;*pil=soft(a/n,k)*soft((1-a)/n,k)*soft(b/n,k)*soft((1-b)/n,k);
   if(da<db){*sd=((a<.5f)?a:a-1)/n;*u=fr(g*N);}else{*sd=((b<.5f)?b:b-1)/n;*u=fr(f*N);} }
  else{float D=.085f;float ea=fminf(a,1-a),eb=fminf(b,1-b);float sa=(ea-D)/n,sb=(eb-D)/n;
   float in=soft(sa,k*.9f)*soft(sb,k*.9f);float st=0;if(sa<0||sb<0){float q=1;if(sa<0)q=fminf(q,soft(-sa,.05f));if(sb<0)q=fminf(q,soft(-sb,.05f));if(sa>=0)q*=soft(sa,.05f);if(sb>=0)q*=soft(sb,.05f);st=.42f*q;}
   *pil=(sa>0&&sb>0)?in:st;
   if(fabsf(sa)<fabsf(sb)){*sd=sa;*u=fr(g*N);}else{*sd=sb;*u=fr(f*N);} }
  *pitch=L/N;return;}
 if(pat==1){float s3=1.7320508f,b1=9,b2=9,c1x=0,c1y=0,c2x=0,c2y=0;float cx[24],cy[24];int m=0;int i0=floorf(x),j0=floorf(y/s3);
  for(int j=-1;j<2;j++)for(int i=-1;i<2;i++)for(int o=0;o<2;o++){cx[m]=i0+i+.5f*o;cy[m]=(j0+j+.5f*o)*s3;float d=hypotf(x-cx[m],y-cy[m]);if(d<b1){b2=b1;c2x=c1x;c2y=c1y;b1=d;c1x=cx[m];c1y=cy[m];}else if(d<b2){b2=d;c2x=cx[m];c2y=cy[m];}m++;}
  float p=1;for(int i=0;i<m;i++){float ex=cx[i]-c1x,ey=cy[i]-c1y,l=hypotf(ex,ey);if(l<.01f||l>1.01f)continue;p*=soft(.5f-((x-c1x)*ex+(y-c1y)*ey)/l,.1f);}
  *pil=p;float ex=c2x-c1x,ey=c2y-c1y;*sd=.5f-((x-c1x)*ex+(y-c1y)*ey);float t=-(x-c1x)*ey+(y-c1y)*ex;*u=fr((t/.57735f+.5f)*6);*pitch=.57735f/6;return;}
 {float a=fr(x);*pil=soft(a,.13f)*soft(1-a,.13f);*sd=a<.5f?a:a-1;*u=fr(y*10);*pitch=.1f;}
}
static void bake(void){
 int n=TW*TH;float*H=malloc(4*n);T*t=mip[0]=malloc(sizeof(T)*n);mw[0]=TW;mh[0]=TH;float sc=PW/TW;
 #pragma omp parallel for schedule(dynamic,16)
 for(int j=0;j<TH;j++)for(int i=0;i<TW;i++){float x=(i+.5f)*sc,y=(j+.5f)*sc,sd,u,p,pt;quilt(x,y,&sd,&u,&p,&pt);
  float d=fabsf(sd);float h=.17f*powf(p,.8f);
  int gx=TW/11,gy=TH/11;float w=worley(x/PW*gx,y/PH*gy,gx,gy,7);h+=.0030f*ss(0,.35f,w);
  h+=.0035f*vn(x/PW*40,y/PH*40*(int)1,40,40,3)+.010f*vn(x/PW*10,y/PH*10,10,10,5);
  float pk=expf(-d/.09f)*ss(0,.03f,d);h+=.0066f*pk*cosf(6.2831853f*(u));
  // thread capsule, angled a touch like a real lockstitch
  float r=.0145f,hl=pt*.33f-0;float al=(u-.5f)*pt,v=sd+al*.10f;float q=fmaxf(fabsf(al)-hl,0);float cd=sqrtf(q*q+v*v);float th=0;
  float hole=expf(-powf((.5f-fabsf(u-.5f))*pt/.012f,2)-powf(sd/.012f,2));h-=.030f*hole;
  if(cd<r){float z=sqrtf(r*r-cd*cd);float ply=sinf((al*1.0f+v*1.3f)*330);h=fmaxf(h,.012f+z*1.15f+.0012f*ply);th=ss(r,r*.82f,cd);}
  H[j*TW+i]=h;T*o=&t[j*TW+i];o->h=h;o->th=th;
  float ao=.30f+.70f*ss(0,.55f,p);if(th<=0)ao*=1-.55f*expf(-powf(fmaxf(cd-r,0)/.016f,2));ao*=1-.6f*hole*(th<.5f);if(th>0)ao=.62f+.38f*ss(0,.4f,(hl+r-fabsf(al))/(.6f*pt));o->ao=ao;}
 #pragma omp parallel for
 for(int j=0;j<TH;j++)for(int i=0;i<TW;i++){float a=H[j*TW+md(i+1,TW)]-H[j*TW+md(i-1,TW)],b=H[md(j+1,TH)*TW+i]-H[md(j-1,TH)*TW+i];t[j*TW+i].nx=-a/(2*sc);t[j*TW+i].ny=-b/(2*sc);}
 free(H);
 for(int l=1;l<6;l++){mw[l]=mw[l-1]/2;mh[l]=mh[l-1]/2;mip[l]=malloc(sizeof(T)*mw[l]*mh[l]);for(int j=0;j<mh[l];j++)for(int i=0;i<mw[l];i++){float*o=(float*)&mip[l][j*mw[l]+i];memset(o,0,sizeof(T));for(int k=0;k<4;k++){float*s=(float*)&mip[l-1][(j*2+(k>>1))*mw[l-1]+i*2+(k&1)];for(int c=0;c<5;c++)o[c]+=.25f*s[c];}}}
}
static T samp(float x,float y,int l){float u=x/PW*mw[l]-.5f,v=y/PH*mh[l]-.5f;int i=floorf(u),j=floorf(v);u-=i;v-=j;int i0=md(i,mw[l]),i1=md(i+1,mw[l]),j0=md(j,mh[l]),j1=md(j+1,mh[l]);
 float*a=(float*)&mip[l][j0*mw[l]+i0],*b=(float*)&mip[l][j0*mw[l]+i1],*c=(float*)&mip[l][j1*mw[l]+i0],*d=(float*)&mip[l][j1*mw[l]+i1];T r;float*o=(float*)&r;for(int k=0;k<5;k++)o[k]=(a[k]*(1-u)+b[k]*u)*(1-v)+(c[k]*(1-u)+d[k]*u)*v;return r;}
int main(int c,char**v){ // pat W H frames only camH tilt roll focus ap  r g b  tr tg tb  spec sweepdir panx pany
 int k=1;pat=atoi(v[k++]);int W=atoi(v[k++]),HH=atoi(v[k++]),N=atoi(v[k++]),only=atoi(v[k++]);float ch=atof(v[k++]),tilt=atof(v[k++])*.0174533f,roll=atof(v[k++])*.0174533f,ap=atof(v[k++]);
 float al[3],tc[3];for(int i=0;i<3;i++)al[i]=powf(atof(v[k++])/255,2.2f);for(int i=0;i<3;i++)tc[i]=powf(atof(v[k++])/255,2.2f);float sp=atof(v[k++]);float px=atof(v[k++]),py=atof(v[k++]);int S=atoi(v[k++]);
 float phs[4]={1.35f,1.7320508f,1,1.15f};PW=2;PH=2*phs[pat];TW=2048;TH=((int)(2048*phs[pat])/32)*32;bake();
 unsigned char*im=malloc(W*HH*3);float ct=cosf(tilt),st=sinf(tilt),cr=cosf(roll),sr=sinf(roll);float foc=ch/ct;
 for(int f=only<0?0:only;f<(only<0?N:only+1);f++){float ph=6.2831853f*f/N;float ox=px*PW*f/N+.13f,oy=py*PH*f/N+.21f+.06f*sinf(ph);
  float Lx=1.9f*sinf(ph),Ly=.9f*cosf(ph)+1.2f;
  #pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<HH;j++)for(int i=0;i<W;i++){float C[3]={0,0,0};
   for(int s=0;s<S;s++){float j1=fr((s+.5f)/S+rnd(i,j,11)),j2=fr(s*.6180340f+rnd(i,j,12)),r1=sqrtf(j1),an=6.2831853f*j2;float sx=(i+fr(s*.7548777f+.5f)-W*.5f)/HH*.9f,sy=-(j+fr(s*.5698403f+.5f)-HH*.5f)/HH*.9f;
    float dx=sx,dy=sy*ct+st,dz=sy*st-ct;float il=1/sqrtf(dx*dx+dy*dy+dz*dz);if(dz>-.05f)dz=-.05f;float t=ch/-dz;float x=dx*t,y=dy*t-ch*st/ct;dx*=il;dy*=il;dz*=il;
    float dep=t;float co=ap*fabsf(dep-foc)/foc;x+=co*r1*cosf(an);y+=co*r1*sinf(an);
    float qx=cr*x-sr*y+ox,qy=sr*x+cr*y+oy;float foot=t*.9f/HH/(PW/TW)*.8f+co*30;float lf=foot<=1?0:log2f(foot);int l=(int)(lf+fr(s*.7320508f+j1));if(l>5)l=5;
    T a=samp(qx,qy,l>4?4:l);float vx=cr*dx-sr*dy,vy=sr*dx+cr*dy;float par=(a.h-.1f)/-dz;a=samp(qx-vx*par*.8f,qy-vy*par*.8f,l);
    float nx=a.nx,ny=a.ny,nz=1,ni=1/sqrtf(nx*nx+ny*ny+1);nx*=ni;ny*=ni;nz*=ni;
    float tx=nx*cr+ny*sr,ty=-nx*sr+ny*cr;nx=tx;ny=ty; // back to camera-aligned plane axes
    float vd=-(dx*nx+dy*ny+dz*nz);float rx=dx+2*vd*nx,ry=dy+2*vd*ny,rz=dz+2*vd*nz;
    float sb=0,sb2=0;if(rz>.02f){float hx=x+rx/rz*2.6f-Lx,hy=y+ry/rz*2.6f-Ly-.5f;float e=.55f;sb=ss(.75f+e,.75f-e,fabsf(hx+.35f*hy))*ss(2.2f,.6f,fabsf(hy));hx+=2*Lx+1.5f;sb2=ss(1.0f,.1f,fabsf(hx))*ss(3.f,.6f,fabsf(hy));}
    float kx=Lx-x,ky=Ly+.8f-y,kz=2.2f,kl=1/sqrtf(kx*kx+ky*ky+kz*kz);kx*=kl;ky*=kl;kz*=kl;float nl=fmaxf(nx*kx+ny*ky+nz*kz,0);float at=1/(1+.10f*(x-Lx)*(x-Lx)+.07f*(y-Ly)*(y-Ly));
    float mx=kx-dx,my=ky-dy,mz=kz-dz,ml=1/sqrtf(mx*mx+my*my+mz*mz);float nh=fmaxf((nx*mx+ny*my+nz*mz)*ml,0);float g=powf(nh,28);
    float fres=.05f+.95f*powf(1-cl(vd,0,1),5);float th=a.th;float dif=(1.55f*nl*at+.20f*(ny*.5f+.8f))*a.ao;float spc=sp*(1-.55f*th)*a.ao*(sb*(.10f+fres*.9f)+sb2*(.022f+fres*.35f)+g*.13f*at);
    for(int q=0;q<3;q++){float b=al[q]*(1-th)+tc[q]*th;float wr=q==0?1.f:q==1?.955f:.88f;float cool=q==0?.80f:q==1?.92f:1.08f;C[q]+=b*(dif*wr+.06f*a.ao*cool)+spc*(sb>sb2?wr:cool);}
   }
   float ux=(i-W*.5f)/W,uy=(j-HH*.5f)/HH;float vg=1-.75f*(ux*ux+uy*uy);
   for(int q=0;q<3;q++){float x=C[q]/S*vg*1.05f;x=(x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);x=powf(cl(x,0,1),1/2.2f)*255+(rnd(i,j,f*3+q+50)-.5f)*2.2f;im[(j*W+i)*3+q]=cl(x+.5f,0,255);}
  }
  fwrite(im,1,W*HH*3,stdout);}
}
