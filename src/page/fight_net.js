/* src/page/fight_net.js — D71 : la capture à l'épuisette. Quinquin la porte à l'épaule, prend son élan et l'abat sur la bestiole ; la
   poche la coiffe, remue trois fois, puis tient ou cède. Tout est posé sur la grille de points de ses sprites (418 × 194), sans lissage.
   Écrit dans son « Capture » : poses, planche, clamp, ease, arc, mix et durees sont à lui. */
const toile=(()=>{
 const POINT=4,L=418,H=194,rgba=(r,v,b,a=255)=>((a<<24)|(b<<16)|(v<<8)|r)>>>0;
 const teintes={
  nuit:rgba(26,17,36),ombre:rgba(26,17,36,150),voile:rgba(214,236,226,40),voileOr:rgba(255,226,120,70),
  bois:[rgba(92,45,24),rgba(146,79,36),rgba(201,122,54),rgba(243,178,92)],
  rouge:[rgba(116,20,36),rgba(184,34,46),rgba(232,66,62),rgba(255,150,128)],
  or:[rgba(132,70,20),rgba(209,130,28),rgba(250,190,52),rgba(255,240,160)],
  eclat:[rgba(250,190,52),rgba(255,240,160),rgba(255,255,255),rgba(255,255,255)],
  corde:rgba(255,246,214),cordeOr:rgba(255,226,110),fond:rgba(122,104,92),blanc:rgba(255,255,255),
  souffle:[rgba(255,255,255,235),rgba(226,250,255,170),rgba(196,238,255,90)],poussiere:[rgba(226,200,150,210),rgba(255,250,232,235)]
 };
 function couche(){
  const canvas=document.createElement('canvas');canvas.width=L;canvas.height=H;
  const g=canvas.getContext('2d'),image=g.createImageData(L,H),pts=new Uint32Array(image.data.buffer);
  const point=(x,y,c)=>{x|=0;y|=0;if(x>=0&&y>=0&&x<L&&y<H)pts[y*L+x]=c};
  const moi={
   point,
   vide(){pts.fill(0)},
   montre(ctx){g.putImageData(image,0,0);ctx.imageSmoothingEnabled=false;ctx.drawImage(canvas,0,0,L*POINT,H*POINT)},
   ligne(a,b,c){
    const [x,y]=[a[0]/POINT,a[1]/POINT],[X,Y]=[b[0]/POINT,b[1]/POINT],n=Math.ceil(Math.max(Math.abs(X-x),Math.abs(Y-y)))||1;
    for(let i=0;i<=n;i++)point(x+(X-x)*i/n,y+(Y-y)*i/n,c);
   },
   disque(x,y,r,c){x/=POINT;y/=POINT;r/=POINT;for(let j=Math.floor(-r);j<=r;j++)for(let i=Math.floor(-r);i<=r;i++)if(i*i+j*j<=r*r)point(x+i,y+j,c)},
   /* un trait rond, cerné de nuit et éclairé d'en haut à gauche */
   tube(liste,largeur,tons){
    for(const passe of [0,1])for(let k=1;k<liste.length;k++){
     const [x,y]=liste[k-1].map(v=>v/POINT),[X,Y]=liste[k].map(v=>v/POINT),dx=X-x,dy=Y-y,q=dx*dx+dy*dy||1,r=largeur/2+(passe?0:1.1);
     for(let j=Math.floor(Math.min(y,Y)-r);j<=Math.max(y,Y)+r;j++)for(let i=Math.floor(Math.min(x,X)-r);i<=Math.max(x,X)+r;i++){
      const t=clamp(((i+.5-x)*dx+(j+.5-y)*dy)/q),ox=i+.5-x-t*dx,oy=j+.5-y-t*dy;
      if(ox*ox+oy*oy>r*r)continue;
      const jour=-(ox+1.3*oy)/1.64/r;
      point(i,j,passe?tons[jour<-.45?0:jour<.1?1:jour<.62?2:3]:teintes.nuit);
     }
    }
   },
   polygone(liste,c){
    const p=liste.map(([x,y])=>[x/POINT,y/POINT]),ys=p.map(v=>v[1]);
    for(let y=Math.floor(Math.min(...ys));y<=Math.max(...ys);y++){
     const croise=[];
     p.forEach(([x0,y0],i)=>{const [x1,y1]=p[(i+1)%p.length];if((y+.5<y0)!==(y+.5<y1))croise.push(x0+(y+.5-y0)*(x1-x0)/(y1-y0))});
     croise.sort((a,b)=>a-b);
     for(let k=0;k+1<croise.length;k+=2)for(let x=Math.round(croise[k]);x<croise[k+1];x++)point(x,y,c);
    }
   },
   /* cerne de nuit tout ce qui est déjà posé */
   contour(){
    const avant=pts.slice();
    for(let y=1;y<H-1;y++)for(let x=1;x<L-1;x++){const i=y*L+x;if(!avant[i]&&(avant[i-1]||avant[i+1]||avant[i-L]||avant[i+L]))pts[i]=teintes.nuit}
   }
  };
  return moi;
 }
 return {arriere:couche(),avant:couche(),teintes};
})();
/* Le cercle (centre, axe du manche, rayon, écrasement) et sa poche, qui va du cercle à sa pointe. */
function filetRond({cx,cy,angle,rayon,plat,pointe,dore,eclair}){
 const {arriere,avant,teintes:c}=toile,[ex,ey]=[Math.cos(angle),Math.sin(angle)],tour=Math.PI*2;
 const lieu=(t,phi)=>{
  const w=Math.sqrt(Math.max(0,1-t**3.2)),a=rayon*w*Math.cos(phi),b=rayon*plat*w*Math.sin(phi);
  return [cx+pointe[0]*t+ex*a-ey*b,cy+pointe[1]*t+ey*a+ex*b];
 };
 const anneau=(t,de=0,a=tour,n=36)=>Array.from({length:n+1},(_,i)=>lieu(t,de+(a-de)*i/n));
 for(let k=0;k<=30;k++)avant.polygone(anneau(k/30*.998,0,tour,28),dore?c.voileOr:c.voile);
 avant.contour();
 for(let i=0;i<16;i++)for(const sens of [1,-1]){
  let hier=null;
  for(let k=0;k<=22;k++){
   const t=k/22*.985,phi=i*tour/16+sens*t*1.25,ici=lieu(t,phi),devant=Math.sin(phi)>=0;
   if(hier)(devant?avant:arriere).ligne(hier,ici,devant?(dore?c.cordeOr:c.corde):c.fond);
   hier=ici;
  }
 }
 const tons=eclair?c.eclat:c.or;
 arriere.tube(anneau(0,Math.PI,tour,24),3.4,tons);
 avant.tube(anneau(0,0,Math.PI,24),3.4,tons);
}
function epuisette(ctx,{p,a,f,u,stable,copier,ombre,rides,sol,centre,temps}){
 const {arriere,avant,teintes:c}=toile,ok=p.ok,solQ=628,z=1.42,rad=Math.PI/180;
 const phase=(de,fin)=>clamp((u-de)/(fin-de)),glisse=(de,fin)=>ease(phase(de,fin));
 const ref=a.idle[0],s=Math.min(a.echelle*1.48,468/ref.w,270/ref.h),W=ref.w*s,H=ref.h*s;
 const R=Math.max(136,W*.5+38),bras=132,arrivee=centre-R-bras-148;
 // les temps du geste : course, élan, coup, trois secousses, verdict
 const course=phase(.01,.245),elan=glisse(.27,.38),coup=phase(.405,.465)**1.9,pose=u>=.465;
 const secousse=[[.52,.575,1],[.605,.66,-1.1],[.69,.75,1.45]].reduce((n,[de,fin,k])=>n+k*arc(phase(de,fin)),0);
 const cede=ok?0:phase(.765,.93),leve=1-(1-cede)**2.2,tient=ok?phase(.765,.96):0;
 // Quinquin
 let geste,qx=arrivee-96-26*elan;
 if(u<.245){geste=Math.floor(course*8)%4;qx=mix(-130,arrivee-96,1-(1-course)**1.35)}
 else if(u<.29)geste=4;
 else if(u<.415)geste=8;
 else{geste=u<.435?5:u<.455?6:cede>0?11:tient>.35?12:7;qx=mix(arrivee-122,arrivee,glisse(.41,.455))-70*leve+7*secousse}
 const [l,haut,droite,bas,pied,bx,by,ax,ay]=poses[geste],saut=u<.245?Math.abs(Math.sin(course*Math.PI*4))*23:0,py=solQ-saut;
 const recul=geste===8,mx=qx+((recul?ax:bx)-pied)*z,my=py+((recul?ay:by)-bas)*z;
 // l'épuisette : l'angle du manche, le cercle, la poche
 let angle=mix(mix(-141+4*Math.sin(course*Math.PI*8),-160,elan),0,coup)*rad,plat=mix(.42,.17,coup);
 const petit=mix(R*.6,R,coup),bout=bras+petit;
 let cx=mix(mx+Math.cos(angle)*bout,centre,coup**4),cy=mix(my+Math.sin(angle)*bout,sol+8,coup**4),rayon=petit;
 const traine=elan*(1-coup),creux=mix(petit*1.3,H+40,coup),couvre=[Math.sin(angle),-Math.cos(angle)];
 let pointe=[mix(Math.sin(course*Math.PI*8)*.18,couvre[0],Math.max(elan,coup))*creux,mix(1,couvre[1],Math.max(traine,coup))*creux];
 if(pose){
  rayon=R*(1+.03*Math.abs(secousse)-.05*tient);cy=sol+8-7*Math.abs(secousse);cx=centre+6*secousse;
  pointe=[104*secousse,-(H+40)*(1-.05*tient)-42*Math.abs(secousse)];
  if(cede>0){
   angle=-128*leve*rad;plat=mix(.17,.42,leve);rayon=mix(R,R*.7,leve);
   cx=mix(centre,mx+Math.cos(angle)*(bras+rayon),Math.min(1,leve*1.6));cy=mix(sol+8,my+Math.sin(angle)*(bras+rayon),Math.min(1,leve*1.6));
   const vers=mix(-90,96,leve)*rad,long=mix(H+40,rayon*1.3,leve);pointe=[Math.cos(vers)*long,Math.sin(vers)*long];
  }
 }
 // la bestiole : elle sursaute, se débat sous la poche, puis reste ou s'échappe
 const libre=pose?0:1-glisse(.36,.455),vol=(a.ailes?46:a.poisson?18:0)*Math.max(libre,leve),fuite=ease(cede);
 const X=centre+38*secousse+196*fuite,Y=sol-vol-26*arc(phase(.385,.45))-28*Math.abs(secousse)-178*arc(cede),tasse=.16*arc(phase(.465,.53))*(pose?1:0);
 const cible=()=>{ctx.save();ctx.translate(X,Y);ctx.scale(1+tasse,1-tasse);copier(ctx,f,0,0,s,a.flip);ctx.restore()};
 const marais=Terrains.choix.lieu==='marais';
 ombre(qx,solQ,138);ombre(X,sol,W*.47);
 if(marais)rides(qx,solQ,144,stable?0:temps);
 if(a.poisson&&['marais','plage'].includes(Terrains.choix.lieu))rides(X,sol,W*.51,stable?0:temps);
 arriere.vide();avant.vide();
 filetRond({cx,cy,angle,rayon,plat,pointe,dore:tient>0,eclair:tient>0&&tient<.3});
 const bord=[cx-Math.cos(angle)*rayon,cy-Math.sin(angle)*rayon],derriere=Math.cos(angle)<-.1,manche=derriere?arriere:avant;
 const sur=t=>[mix(mx,bord[0],t),mix(my,bord[1],t)],talon=[mx-(bord[0]-mx)*.2,my-(bord[1]-my)*.2];
 manche.tube([talon,bord],3.4,c.bois);manche.tube([talon,sur(.24)],4.4,c.rouge);manche.tube([sur(.8),bord],4.6,c.or);
 // le souffle du coup : des arcs qui s'effacent derrière le cercle
 if(!stable&&coup>.02&&u<.5){
  const de=mix(-160,0,clamp(phase(.405,.465)-.45)**1.9)*rad,reste=1-phase(.465,.5),loin=bras+petit*1.95,n=26;
  for(const [creux,teinte] of [[.2,c.souffle[2]],[.75,c.souffle[1]],[1.45,c.souffle[0]]]){
   const debut=mix(angle,de,reste*(1-creux*.28)),bord=(k,r)=>{const v=mix(debut,angle,k/n);return [mx+Math.cos(v)*r,my+Math.sin(v)*r]};
   const dehors=Array.from({length:n+1},(_,k)=>bord(k,loin)),dedans=Array.from({length:n+1},(_,k)=>bord(n-k,mix(loin,bras+petit*creux,(n-k)/n)));
   arriere.polygone([...dehors,...dedans],teinte);
  }
 }
 // la poussière du choc et de chaque secousse
 const nuage=(t,n,force)=>{if(t<=0||t>=1||stable)return;for(let i=0;i<n;i++){
  const cote=i%2?1:-1,x=cx+cote*(R*(.62+.07*(i>>1))+force*(1-(1-t)**2)*(.5+.13*(i>>1))),y=sol+26-9*(i>>1)-arc(t)*(16+14*(i%3)),r=(24-4*(i%3))*(1-t);
  for(const [dx,k] of [[-r*.8,.6],[r*.8,.55],[0,1]]){avant.disque(x+dx,y+4,r*k*.8,c.poussiere[0]);avant.disque(x+dx,y,r*k*.8,c.poussiere[1])}
 }};
 nuage(phase(.462,.6),12,190);nuage(phase(.57,.67),4,70);nuage(phase(.655,.75),4,70);nuage(phase(.745,.86),6,110);
 // le verdict : des étoiles d'or, ou des brins de corde qui volent
 const verdict=ok?tient:cede;
 if(!stable&&verdict>0&&verdict<1)for(let i=0;i<12;i++){
  const t=clamp(verdict*1.25-(i%3)*.1);if(!t||t===1)continue;
  const tour=i*Math.PI/6+.2,d=(R*.8+150*(1-(1-t)**2)),x=centre+Math.cos(tour)*d,y=sol-H*.55+Math.sin(tour)*d*.72,b=(ok?22:12)*(1-t)+3,t1=ok?c.or[2]:c.corde;
  avant.ligne([x-b,y],[x+b,y],t1);avant.ligne([x,y-b],[x,y+b],t1);
  if(ok&&b>10){avant.disque(x,y,6,c.or[3]);avant.disque(x,y,2,c.blanc)}
 }
 const heros=()=>{if(planche.naturalWidth){ctx.imageSmoothingEnabled=false;ctx.drawImage(planche,l,haut,droite-l,bas-haut,qx+(l-pied)*z,py-(bas-haut)*z,(droite-l)*z,(bas-haut)*z)}};
 arriere.montre(ctx);
 if(derriere)avant.montre(ctx);
 heros();
 if(!cede)cible();
 if(!derriere)avant.montre(ctx);
 if(cede)cible();
}
