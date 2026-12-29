// src/page/fight_spells.js — D51 : le combat joue les sorts du grimoire de Rodolphe (zone 1/BMC_Sorts_V02.json, lu par
// outils/spell_book.py). Posé sur le moteur de son labo V18, avec la même interface : son écran et ses animations ne changent pas.
// Aucun sort, aucune durée, aucun statut n'est écrit ici : tout vient de JEU.book (ses statuts, chiffrés dans src/core/status_effects.json).
const Duel=((v18,livre,registre)=>{
const R=livre.rules,SEUILS=R.powerThresholdsPct,copie=x=>JSON.parse(JSON.stringify(x)),borne=(n,a,b)=>Math.max(a,Math.min(b,n));
const part=f=>100*f.forme/f.formeMax,negatif=s=>!R.status[s.nom].positive,a_=(f,nom)=>f.statuts.some(s=>s.nom===nom),de=(f,cle)=>f.statuts.find(s=>R.status[s.nom][cle]),vaut=(f,cle,sinon)=>{const s=de(f,cle);return s?R.status[s.nom][cle]:sinon},pct=(f,n)=>Math.max(1,Math.round(f.formeMax*n/100));
const sorts=id=>livre.forms[registre[id].code].spells,immunites=id=>livre.forms[registre[id].code].immunities;

/* les quatre emplacements : le choix du joueur, complété par les premiers sorts (règle de son grimoire) */
const connu=(id,niveau,i)=>!!sorts(id)[i]&&!sorts(id)[i].ultimate&&sorts(id)[i].level<=niveau;
function selection(id,niveau,choix=[]){
 const kit=Array.from({length:R.slots},(_,k)=>connu(id,niveau,choix[k])&&choix.indexOf(choix[k])===k?choix[k]:null);
 return kit.map((i,k)=>{if(i===null)kit[k]=sorts(id).findIndex((_,n)=>connu(id,niveau,n)&&!kit.includes(n));return kit[k]}).filter(i=>i>=0);
}
/* une sauvage : son coup gratuit, sa plus forte attaque, et les deux derniers sorts appris */
function kitSauvage(id,niveau){
 const su=sorts(id).map((s,i)=>i).filter(i=>i&&connu(id,niveau,i)),forte=su.filter(i=>sorts(id)[i].power&&!sorts(id)[i].condition).sort((x,y)=>sorts(id)[y].power-sorts(id)[x].power)[0];
 return[0,forte,...su.filter(i=>i!==forte).slice(-2)].filter(i=>i!==undefined);
}
function equiper(f,choix){
 const ultime=sorts(f.id).findIndex(s=>s.ultimate&&s.level<=f.niveau);
 f.sorts=[...(choix?selection(f.id,f.niveau,choix):kitSauvage(f.id,f.niveau)),...(ultime<0?[]:[ultime])];
 f.statuts??=[];f.recharge??=0;return f;
}
const acteur=(id,p={})=>equiper(v18.acteur(id,p),p.sorts??[]);
function debut(...tout){const s=v18.debut(...tout);equiper(s.acteurs[0],[]);equiper(s.acteurs[1]);return s}
const coup=(f,i)=>sorts(f.id)[f.sorts[i]];

/* chiffres */
const cout=(f,i)=>{const s=coup(f,i);return Math.ceil(s.cost*vaut(f,'cost',100)/100)};
const patate=f=>v18.valeurs(f)[1]*vaut(f,'patate',100)/100,frite=f=>v18.valeurs(f)[3]*vaut(f,'frite',100)/100;
const couenne=f=>f.prep?.garde&&!f.effets.couenne?f.couenne*(1+f.prep.garde/100):v18.valeurs(f)[2];
const valeurs=(f,base=false)=>base?v18.valeurs(f,true):[f.forme,patate(f),couenne(f),frite(f),f.pif,f.jus];
const element=(a,s)=>s.kind==='Neutre'?null:s.element??(v18.types.includes(s.kind.split('/')[0])?s.kind:a.type);
const coefficient=(a,b,i)=>avis(a,b,coup(a,i));
const avis=(a,b,s)=>s.power&&element(a,s)?v18.affinite(element(a,s),b.type):1;
function puissance(a,b,s){
 const v=s.values,x=s.condition;if(!x)return s.power;
 if(v.length===5){const p=part(['fin','fullTarget'].includes(x)?b:a),n=SEUILS.findIndex(t=>p>t);return v[n<0?4:n]}
 if(x==='low')return v[0];
 return v[+(x==='half'?part(a)<=50:x==='target'?b.statuts.some(negatif):x==='ail'?a.statuts.some(negatif):!!a.alliee)];
}
const degats=(a,b,s,crit=false)=>Math.max(1,Math.round(puissance(a,b,s)*(50+patate(a))/(50+(s.breakGuard?b.couenne:couenne(b)))*avis(a,b,s)*(crit?1.5:1)*vaut(b,'taken',100)/100));
const force=(a,b,i)=>degats(a,b,coup(a,i));
function justesse(a,b,s){
 if(s.guaranteed||s.target.startsWith('soi'))return 100;
 if(!s.power)return s.singleRoll?s.chance:100;
 return borne(s.accuracy+a.pif-b.pif+15*(!!a.effets.precision-!!b.effets.esquive-!!a.effets.pifDown)+vaut(a,'precision',0),0,100);
}
const precision=(a,b,i)=>justesse(a,b,coup(a,i));

/* pourquoi un sort ne peut pas partir ; rien : il peut */
function refus(f,i){
 const s=coup(f,i);if(!s)return'Aucun sort';
 if(f.prep)return'';
 if(s.ultimate&&f.recharge)return'Recharge '+f.recharge+' t';
 if(cout(f,i)>f.jus)return'Manque '+(cout(f,i)-f.jus)+' Jus';
 if(s.condition==='low'&&part(f)>=25)return'Sous 25 % de Forme';
 if(!s.power&&de(f,'attacksOnly')||f.dernier===s.id&&de(f,'noRepeat'))return vaut(f,'refuses');
 return'';
}
const PASSER=-1,dispo=(f,i)=>f.forme>0&&(i===PASSER||Number.isInteger(i)&&i>=0&&!refus(f,i));
const oppose=(x,y)=>R.incompatible.some(p=>p.includes(x)&&p.includes(y));
function empeche(f,nom){
 if(a_(f,nom)||R.status[nom].positive)return'';
 if(immunites(f.id).includes(nom))return f.nom+' est immunisée : '+nom+'.';
 const maux=f.statuts.filter(negatif);
 return maux.length>=R.maxNegative||maux.some(s=>oppose(s.nom,nom))?f.nom+' résiste : '+nom+'.':'';
}
function affliger(f,nom,rand,neuf){
 const non=empeche(f,nom);if(non)return non;
 const d=R.status[nom].duration,tours=Array.isArray(d)?d[0]+Math.floor(rand()*(d[1]-d[0]+1)):d,deja=f.statuts.find(s=>s.nom===nom);
 if(deja)Object.assign(deja,{tours,neuf});else f.statuts.push({nom,tours,neuf});
 return f.nom+' : '+nom+(tours?' · '+tours+(tours>1?' tours':' tour'):'')+'.';
}

/* son adversaire : la même façon de choisir que la V18, avec les sorts qu'il connaît */
function choisir(s,rand){
 const[m,c]=s.acteurs,peut=c.sorts.map((_,i)=>i).filter(i=>dispo(c,i)),frappes=peut.filter(i=>coup(c,i).power);
 const gratuit=frappes.find(i=>!coup(c,i).cost),fort=frappes.filter(i=>i!==gratuit).sort((x,y)=>force(c,m,y)*precision(c,m,y)-force(c,m,x)*precision(c,m,x))[0];
 if(gratuit!==undefined&&m.forme<=force(c,m,gratuit))return gratuit;
 for(const i of peut){
  const t=coup(c,i);if(t.power)continue;
  if(t.healPct){if(part(c)<=53&&s.soins<2&&rand()<.52)return i}
  else if(t.status?!(t.target==='soi'?a_(c,t.status):a_(m,t.status)||empeche(m,t.status))&&rand()<.14:!(t.modifier==='pifDown'?m:c).effets[t.modifier]&&c.forme>17&&m.forme>20&&rand()<.14)return i;
 }
 if(fort!==undefined&&(m.forme<=force(c,m,fort)||rand()<.46))return fort;
 return gratuit??fort??PASSER;
}
const jouer=(s,index,rand=Math.random)=>resoudre(s,index,rand,false,false);
function riposte(s,ouverture=false,rand=Math.random){
 /* en duel, l'adversaire joue seul quand on change de bestiole (D54) */
 if(s.termine||(s.rencontre?.mode==='sauvage'?!s.contact||s.contact.ouverture!==ouverture:ouverture))return null;
 return resoudre(s,null,rand,true,ouverture);
}
const decompte=(f,cles)=>{for(const k of cles)if(f.effets[k]&&!--f.effets[k])delete f.effets[k]};
const oter=(f,nom)=>{f.statuts=f.statuts.filter(s=>s.nom!==nom)};
/* une étape sans geste : elle passe, elle dort, le poison agit */
const calme=(qui,f,nom,texte,bulle='')=>({qui,cible:qui,i:2,nom,cout:0,precision:100,critique:false,touche:true,eff:'patate',type:f.type.split('/')[0],affinite:1,texte,bulle,muet:true});

/* ce qui l'empêche d'agir ce tour-ci */
function bloquee(f,rand){
 const dit=s=>[s.nom,f.nom+' '+R.status[s.nom].says+'.',R.status[s.nom].bubble],dort=de(f,'skip'),raide=de(f,'stuck');
 if(dort){if(--dort.tours<1)oter(f,dort.nom);f.prep=null;return dit(dort)}
 if(raide&&rand()*100<R.status[raide.nom].stuck)return dit(raide);
 if(rand()*100<vaut(f,'selfHit',0)){const n=Math.min(f.forme,Math.max(1,Math.round(10*(50+patate(f))/(50+couenne(f)))));f.forme-=n;return[de(f,'selfHit').nom,f.nom+' se frappe elle-même : -'+n+' de Forme.','-'+n]}
 return null;
}
/* une attaque : ses impacts, puis tout ce qu'elle entraîne */
function frapper(p,a,b,s,rand,suite){
 const[mini,maxi]=s.hits,nb=mini+Math.floor(rand()*(maxi-mini+1)),coups=[];
 for(let n=0;n<nb&&b.forme;n++){
  if(rand()*100>=p.precision)continue;
  const crit=s.critical!==false&&rand()<.05,d=Math.min(b.forme,degats(a,b,s,crit));
  p.critique||=crit;b.forme-=d;coups.push(d);
 }
 p.touche=coups.length>0;
 if(!p.touche){p.texte=b.nom+' esquive !';p.bulle='Esquive !';return}
 p.degats=coups.reduce((x,y)=>x+y,0);p.bulle='-'+p.degats;
 p.texte=(p.critique?'Coup critique ! ':'')+(nb>1?coups.length+(coups.length>1?' impacts : ':' impact : '):'')+'-'+p.degats+' de Forme pour '+b.nom+'.'
  +(p.affinite===1?'':' '+v18.libelleAffinite(p.affinite)+' ×'+p.affinite.toFixed(2).replace('.',',')+'.');
 if(s.gainJus)a.jus=Math.min(a.jusMax,a.jus+s.gainJus);
 if(s.stealJus){const n=Math.min(b.jus,s.stealJus);b.jus-=n;a.jus=Math.min(a.jusMax,a.jus+n);suite.push(n+' Jus volé'+(n>1?'s':'')+'.')}
 if(s.breakGuard)delete b.effets.couenne;
 const boit=(s.drainPct??0)+vaut(a,'drain',0),bu=Math.min(a.formeMax-a.forme,Math.round(p.degats*boit/100));
 if(bu>0){a.forme+=bu;suite.push('+'+bu+' de Forme.')}
 const perd=(n,mot)=>{p.retour=(p.retour??0)+Math.min(a.forme,n);a.forme=Math.max(0,a.forme-n);suite.push(mot+' -'+n+'.')};
 if(b.effets.counter)perd(Math.max(1,Math.round(p.degats*(b.renvoi??25)/100)),'Renvoi');
 if(s.recoilPct)perd(Math.max(1,Math.round(p.degats*s.recoilPct/100)),'Recul');
}
function agir(etat,qui,i,rand,joue){
 const a=etat.acteurs[qui],b=etat.acteurs[1-qui],debut=copie(etat.acteurs),fini=p=>({...p,debut,fin:copie(etat.acteurs)});
 const non=bloquee(a,rand);if(non)return fini(calme(qui,a,...non));
 if(a.prep)i=a.prep.i;
 if(i===PASSER||!dispo(a,i)){
  const n=Math.min(a.jusMax-a.jus,Math.ceil(a.jusMax*R.passRestorePct/100));a.jus+=n;a.dernier=null;
  return fini(calme(qui,a,'Reprend son souffle','+'+n+' Jus.','+'+n+' Jus'));
 }
 const s=coup(a,i),paye=a.prep?0:cout(a,i),offensif=s.power>0,soi=s.target.startsWith('soi'),suite=[];
 const p={qui,cible:soi?qui:1-qui,i:offensif?(element(a,s)?1:0):soi?2:s.modifier==='pifDown'?3:1,nom:s.name,cout:paye,precision:justesse(a,b,s),critique:false,touche:true,
  eff:s.healPct?'heal':s.modifier??(s.status==='Protection'?'couenne':soi?'patate':undefined),type:(element(a,s)??a.type).split('/')[0],affinite:avis(a,b,s)};
 if(offensif)p.eff=undefined;
 a.jus-=paye;
 if(s.windup&&!a.prep){
  a.prep={i,garde:s.guardPct??0};
  return fini({...p,cible:qui,i:2,eff:s.guardPct?'couenne':'patate',precision:100,texte:a.nom+' se prépare. Le coup part au prochain tour.',bulle:'Prête !'});
 }
 a.prep=null;a.dernier=s.id;if(s.ultimate)a.recharge=s.cooldown+1;
 if(offensif)frapper(p,a,b,s,rand,suite);
 else if(rand()*100>=p.precision){p.touche=false;p.texte=b.nom+' résiste !';p.bulle='Raté !'}
 if(p.touche){
  const soin=s.healPct??s.teamHealPct;
  if(soin&&a.forme){const n=Math.min(a.formeMax-a.forme,pct(a,soin));a.forme+=n;if(qui)etat.soins++;if(!offensif){p.soin=n;p.bulle='+'+n}suite.push(n?a.nom+' récupère '+n+' de Forme.':'La Forme est déjà au maximum.')}
  if(s.modifier&&!s.counterPct){const f=s.modifier==='pifDown'?b:a;f.effets[s.modifier]=s.duration;suite.push(v18.description[s.modifier]+' pendant '+s.duration+' tours.');p.bulle||=v18.pastilles[s.modifier]+' !'}
  if(s.counterPct){a.effets.counter=s.duration;a.renvoi=s.counterPct;suite.push('Renvoie '+s.counterPct+' % des dégâts.')}
  else if(s.modifier==='counter')delete a.renvoi;
  if(s.cleanseOldest){const mal=a.statuts.find(negatif);if(mal){oter(a,mal.nom);suite.push(mal.nom+' disparaît.')}}
  if(s.status&&(s.singleRoll||rand()*100<s.chance)){
   const f=soi||s.statusTarget==='soi'?a:b;
   if(f.forme){suite.push(affliger(f,s.status,rand,f===a?!!R.status[s.status].drain:joue));p.bulle||=empeche(f,s.status)?'Résiste !':s.status}
  }
 }
 const plaie=de(a,'strike');if(offensif&&a.forme&&plaie){const n=Math.min(a.forme,pct(a,R.status[plaie.nom].strike));a.forme-=n;suite.push(plaie.nom+' -'+n+'.')}
 p.texte=[p.texte,...suite].filter(Boolean).join(' ');p.bulle||='…';
 return fini(p);
}
/* fin du tour : les maux et les soins qui durent */
function finDeTour(etat,phases){
 etat.acteurs.forEach((f,qui)=>{
  for(const{nom}of[...f.statuts]){const t=R.status[nom].tick;if(t&&f.forme&&etat.acteurs[1-qui].forme){
   const debut=copie(etat.acteurs),avant=f.forme;f.forme=borne(f.forme+Math.sign(t)*pct(f,Math.abs(t)),0,f.formeMax);
   const n=f.forme-avant;if(n)phases.push({...calme(qui,f,nom,f.nom+(n<0?' perd '+-n:' récupère '+n)+' de Forme.',(n>0?'+':'')+n),debut,fin:copie(etat.acteurs)});
  }}
  for(const s of f.statuts)if(s.neuf)s.neuf=false;else if(s.tours&&!R.status[s.nom].skip)s.tours--;
  f.statuts=f.statuts.filter(s=>s.tours!==0);if(f.recharge)f.recharge--;
 });
}
function resoudre(s,index,rand,seul,ouverture){
 if(s.termine||(!seul&&(!dispo(s.acteurs[0],index)||s.contact?.ouverture)))return null;
 const etat=copie(s),[m,c]=etat.acteurs,phases=[];
 if(ouverture)etat.contact.ouverture=false;
 if(!seul&&etat.contact&&coup(m,m.prep?.i??index)?.power)etat.contact.agressivite=Math.min(100,etat.contact.agressivite+10);
 const choix=[index,c.prep?c.prep.i:choisir(etat,rand)],tot=qui=>{const f=etat.acteurs[qui];return f.prep||choix[qui]===PASSER?0:coup(f,choix[qui]).priority};
 let ordre=[1];
 if(!seul){const d=tot(0)-tot(1)||frite(m)-frite(c);ordre=s.tour===1&&JEU.first>=0?[JEU.first,1-JEU.first]:d>0||(!d&&rand()<.5)?[0,1]:[1,0]}   /* JEU.first : qui ouvre un duel (D62) */
 if(!ouverture)for(const f of etat.acteurs)decompte(f,['frite']);
 if(seul&&!ouverture){decompte(m,['precision','patate','pifDown'])}
 ordre.forEach((qui,n)=>{
  const a=etat.acteurs[qui],b=etat.acteurs[1-qui];if(!a.forme||!b.forme)return;
  const avant={...a.effets},p=agir(etat,qui,choix[qui],rand,n>0);phases.push(p);
  const pose=k=>(a.effets[k]??0)>(avant[k]??0);
  decompte(a,['precision','patate','pifDown'].filter(k=>!pose(k)));decompte(b,['esquive','couenne','counter']);
 });
 if(!ouverture){if(m.forme&&c.forme)finDeTour(etat,phases);for(const f of etat.acteurs)f.jus=Math.min(f.jusMax,f.jus+1)}
 etat.termine=!m.forme||!c.forme;
 /* tombées ensemble : gagné s'il en reste une debout dans l'équipe (D76) */
 const releve=()=>JEU.team().some(un=>un!==m.un&&!JEU.out(un));
 if(etat.termine){etat.gagnant=c.forme?1:m.forme||releve()?0:-1;if(etat.gagnant===0)etat.recompense=v18.attribuerXP(m,v18.xpVictoire(c.niveau))}
 else if(!ouverture)etat.tour++;
 return{etat,phases};
}

/* ce que disent un bouton et une fiche */
const fois=s=>s.hits[1]===1?'':' ×'+(s.hits[0]===s.hits[1]?s.hits[0]:s.hits.join(' à '));
const plus=s=>[s.priority>0?'prioritaire':s.priority<0?'lente':'',s.windup?'part au 2e tour':'',s.status?(s.chance<100?s.chance+' % ':'')+s.status:'',s.drainPct?'draine':'',s.recoilPct?'recul':'',s.gainJus?'+1 Jus si touché':''].filter(Boolean).join(' · ');
function resume(a,b,i){
 const s=coup(a,i),x=coefficient(a,b,i);
 if(s.power)return[force(a,b,i)+' dégâts'+fois(s),precision(a,b,i)+' %',x===1?'':'×'+x.toFixed(2).replace('.',','),plus(s)].filter(Boolean).join(' · ');
 if(s.healPct)return'Rend '+s.healPct+' % de Forme';
 if(s.status)return(s.singleRoll?s.chance+' % · ':'')+s.status+(s.priority>0?' · prioritaire':'')+(s.target.startsWith('soi')?'':empeche(b,s.status)?' · sans effet':'');
 return v18.description[s.modifier]+' · '+s.duration+' tours';
}
const pastilles=f=>[...Object.entries(f.effets).map(([k,n])=>[k==='pifDown',v18.description[k],v18.pastilles[k]+' '+n+' t']),
 ...f.statuts.map(s=>[negatif(s),R.status[s.nom].description,s.nom+(s.tours?' '+s.tours+' t':'')]),...(f.prep?[[false,'Le coup part au prochain tour.','Se prépare']]:[])]
 .map(([mal,titre,mot])=>`<span class="${mal?'malus':''}" title="${titre}">${mot}</span>`).join('');
const gardes=f=>f.statuts.filter(s=>R.status[s.nom].persistent).map(s=>s.nom);
return{...v18,acteur,debut,jouer,riposte,valeurs,dispo,precision,force,cout,coefficient,PASSER,coup,refus,resume,etiquettes:pastilles,equiper,selection,sorts,connu,gardes,regles:R};
})(DuelV18,JEU.book,Registre);
