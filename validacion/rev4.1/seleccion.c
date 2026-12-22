/* Modelo rápido de lazo cerrado para seleccion.py: linterna, aletas, LDR, comparador, puente, motor y panel.
   Argumentos: R1 R10 R3 R4 (kohm) R12 (ohm) inercia fricción Vfuente Rfuente distancia(m) intensidad(cd) ambiente(lx) LDR a 10 lx (kohm).
   Imprime error, oscilación residual y conmutaciones de cuatro posiciones de la linterna. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
// lazo cerrado: R1 Rs R3 R4 Rser J Tf voc rint D I amb r10  taus -> error, pp, conmutaciones por escalon
static double k,g1;
static double Vd(double r,double R1,double Rs,double Rk){double g=1/R1+1/Rk;return 5*g/(g+1/r+1/Rs);}
static double E(double xl,double X,double h,double I,double a){double s=xl>0?1:-1,Xs=X*s,t=60.6+8*(60.6-Xs)/(h-8);
 double v=1-fmin(1,fmax(0,(t-62.35)/4.3));return a+1e6*I*h/pow((X-xl)*(X-xl)+h*h,1.5)*v;}
int main(int c,char**v){double p[16];for(int i=0;i<13;i++)p[i]=atof(v[i+1]);
 double R1=p[0],Rs=p[1],R3=p[2],R4=p[3],Rser=p[4],J=p[5],Tf=p[6],voc=p[7],ri=p[8],D=p[9]*1000,I=p[10],amb=p[11],r10=p[12];
 double Kt=.387,dt=2e-5,ph=0,w=0,eu=amb,ed=amb,i=0;k=R3/(R3+R4);double Rk=R3+R4;
 double obj[4]={30,-20,5,-30};
 for(int s=0;s<4;s++){int cam=0,pa=9;double mx=-1e9,mn=1e9,wmax=0,sum=0;int n=0;
  for(double t=0;t<1.2;t+=dt){double th=(obj[s]-ph)*M_PI/180,X=D*sin(th),h=fmax(20,D*cos(th));
   double tu=E(64.5,X,h,I,amb),td=E(-64.5,X,h,I,amb);
   eu+=dt*(tu-eu)/(tu>eu?.02:.03);ed+=dt*(td-ed)/(td>ed?.02:.03);
   double vu=Vd(r10*pow(eu/10,-.7),R1,Rs,Rk),vd=Vd(r10*pow(ed/10,-.7),R1,Rs,Rk);
   int a=vd+k*(5-vd)>vu,b=vu+k*(5-vu)>vd; if(ph>38)a=0; if(ph<-38)b=0;
   int st=a*2+b; if(pa!=9&&st!=pa)cam++; pa=st;
   double e=Kt*w; // corriente estatica (L despreciable)
   if(a!=b){double sg=a?1:-1;double V=voc-.8-.9-.65; i=sg*fmax(0,(V-sg*e)/(4.5+Rser+ri+.83+.92)); if(sg*e<-1.9) i=sg*(V-sg*e)/(4.5+Rser+ri+1.75);}
   else{double m=fabs(e)-1.9; i=m>0?-copysign(m/(4.5+Rser+1.13),e):0;}
   double T=Kt*i, g=.077*9.81*.0255*sin(ph*M_PI/180);
   double tot=T+g; if(fabs(w)<1e-3&&fabs(tot)<Tf)w=0; else{double sgn=fabs(w)<1e-3?copysign(1,tot):copysign(1,w);double nw=w+dt*(tot-Tf*sgn)/J; if(w*nw<0&&fabs(tot)<Tf)nw=0;w=nw;}
   ph+=dt*w*180/M_PI; if(fabs(w)>wmax)wmax=fabs(w);
   if(t>.9){mx=fmax(mx,ph);mn=fmin(mn,ph);sum+=ph;n++;}}
  printf("%6.1f %5.1f %3d | ",sum/n-obj[s],mx-mn,cam); if(s==3)printf("wmax %.0f",wmax*180/M_PI);}
 puts("");}
