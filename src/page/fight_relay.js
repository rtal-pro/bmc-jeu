/* src/page/fight_relay.js — D54 : changer de bestiole en plein combat, avec les boutons de Rodolphe. Règles de son grimoire : le
   changement passe avant les attaques et prend le tour, l'Enracinement l'interdit, il annule un coup préparé. Une bestiole K.-O.
   se fait remplacer sans perdre de tour. Celle qui sort garde sa Forme, son Jus et ses maux. (var : lu avant cette ligne) */
var releve=null,banc={};
const equipiers=()=>JEU.team().filter(un=>un!==etat.acteurs[0].un),remplacantes=()=>equipiers().filter(un=>!JEU.out(un));
/* un : le numéro de cette bestiole-là, pas celui de son espèce ; l'équipe peut en compter plusieurs pareilles (D77) */
function fiche(un){
 if(banc[un])return banc[un];
 const f=Duel.acteur(JEU.kind(un),Duel.progression(JEU.progress(un)));f.un=un;JEU.rested(f);JEU.armed(f,Duel.equiper);return f;
}
function boutonEquipe(){
 const tenue=etat.acteurs[0].statuts.some(s=>Duel.regles.status[s.nom].held),b=$('equipeInactive');
 b.hidden=false;b.disabled=tenue||!remplacantes().length;
 $('indiceEquipe').textContent=tenue?'Enracinée':b.disabled?'Personne en forme':'Changer';
}
/* D71 : toute l'équipe d'un coup, six cartes au plus : son portrait, son niveau, et les mêmes jauges que les fiches du combat.
   Celle qui se bat et celles qui sont K.-O. restent visibles, sans pouvoir être choisies.
   force : la sienne est K.-O., il faut en choisir une */
const jauge=(nom,n,max,fond)=>'<span class="metre"><span>'+nom+'</span><span class="rail"><i style="width:'+100*n/max+'%;--fill:'+fond+'"></i></span><span class="val">'+n+'/'+max+'</span></span>';
function appeler(force){
 releve={ids:JEU.team(),force};
 $('bilan').innerHTML='<span>'+(force?etat.acteurs[0].nom.toUpperCase()+' EST K.-O.':'À LA PLACE DE '+etat.acteurs[0].nom.toUpperCase())+'</span><strong>Qui y va ?</strong>';$('bilan').hidden=false;
 $('retour').hidden=force;$('passerTour').hidden=true;
 const boite=document.createElement('div');boite.id='equipiers';boite.setAttribute('role','group');boite.setAttribute('aria-label','Choisir une bestiole');
 releve.ids.forEach((un,i)=>{
  const la=un===etat.acteurs[0].un,f=la?etat.acteurs[0]:fiche(un),ko=la?force:JEU.out(un),forme=ko?0:f.forme,part=forme/f.formeMax,b=document.createElement('button');
  b.className='equipier'+(ko?' ko':'');b.disabled=la||ko;
  b.innerHTML='<canvas width="96" height="84" aria-hidden="true"></canvas><span class="qui"><span class="nomBete">'+f.nom+'</span><span data-pic>'+icone(types[f.type])+'</span><span class="plaque or">Niv. '+f.niveau+'</span></span>'+
   '<span class="jauges">'+jauge('Forme',forme,f.formeMax,part>.5?'#83ef20':part>.25?'#ffc339':'#ff5845')+jauge('Jus',f.jus,f.jusMax,'#10cffe')+'</span>'+(ko?'<span class="tampon">K.-O.</span>':la?'<span class="tampon la">Au combat</span>':'');
  b.setAttribute('aria-label',f.nom+', niveau '+f.niveau+', '+(ko?'K.-O.':'Forme '+forme+' sur '+f.formeMax+', Jus '+f.jus+' sur '+f.jusMax+(la?', déjà au combat':'')));
  b.onclick=()=>relayer(i);boite.append(b);Scene.miniature(b.firstChild,f.id,0);
 });
 $('equipiers')?.remove();$('menu').append(boite);$('coups').hidden=true;$('commandes').classList.add('releve');
 if(force)Scene.etape('fin',reduit.matches?350:1450,null,1);
 vue('menu');$('voirStats').hidden=true;boite.querySelector('button:enabled')?.focus({preventScroll:true});
}
/* au clavier : les flèches passent d'une carte à l'autre, 1 à 6 en appellent une ; true si la touche est prise */
function choisirReleve(e,k,validation){
 const liste=[...$('equipiers').children],ici=liste.indexOf(document.activeElement),rang=['Digit1','Digit2','Digit3','Digit4','Digit5','Digit6'].indexOf(e.code);
 if(rang>=0){e.preventDefault();liste[rang]?.click();return true}
 if(validation){if(ici<0&&document.activeElement!==$('retour')){e.preventDefault();liste.find(b=>!b.disabled)?.focus()}return true}
 const large=getComputedStyle($('equipiers')).gridTemplateColumns.split(' ').length,pas={arrowup:-large,arrowdown:large,arrowleft:-1,arrowright:1,z:-large,s:large,q:-1,d:1}[k];
 if(!pas)return false;
 e.preventDefault();
 for(let n=ici+pas;n>=0&&n<liste.length;n+=pas)if(!liste[n].disabled){liste[n].focus({preventScroll:true});return true}
 for(let n=ici+Math.sign(pas);n>=0&&n<liste.length;n+=Math.sign(pas))if(!liste[n].disabled){liste[n].focus({preventScroll:true});return true}
 return true;
}
function finReleve(){releve=null;$('equipiers')?.remove();$('coups').hidden=false;$('commandes').classList.remove('releve');$('bilan').hidden=true;$('retour').hidden=$('passerTour').hidden=false}
function renoncer(){if(releve.force)return;finReleve();accueil(true)}
/* D71 : le combat fini, on lit le résultat et on repart tout seul ; toucher l'écran ou valider fait repartir tout de suite. */
var sortie=0,suite=null;
function sortir(ms){
 const partir=()=>{clearTimeout(sortie);removeEventListener('pointerdown',suite);removeEventListener('keydown',suite);if(frameElement&&!lecon)JEU.leave(etat)};
 $('nouveau').hidden=true;clearTimeout(sortie);removeEventListener('pointerdown',suite);removeEventListener('keydown',suite);
 suite=e=>{if(lecon||e.target.closest?.('#prendre,#son,dialog')||document.activeElement===$('prendre')||e.key&&!['Enter',' ','Escape'].includes(e.key))return;partir()};
 addEventListener('pointerdown',suite);addEventListener('keydown',suite);
 sortie=setTimeout(partir,$('prendre')?4000:ms);
}
async function relayer(i){
 const un=releve.ids[i];if(un===undefined||JEU.out(un))return;
 const {force}=releve,sort=etat.acteurs[0],f=fiche(un),gardes=Duel.gardes(sort);finReleve();
 JEU.bench(sort);
 banc[sort.un]={...sort,effets:{},prep:null,dernier:null,statuts:sort.statuts.filter(s=>gardes.includes(s.nom))};
 etat.acteurs[0]=f;f.alliee=JEU.team().some(n=>JEU.out(n));ids[0]=f.id;
 vue('message');raconter('Quinquin','À toi, '+f.nom+' !',force?sort.nom+' se repose.':sort.nom+' revient près de toi.');
 await Scene.chargerDuel(ids);initialiser(f,0);maj(etat.acteurs);
 const ms=reduit.matches?300:1500;
 Scene.etape('entree',ms,{relais:true});await new Promise(resolve=>setTimeout(resolve,ms));Scene.etape(null);
 if(force)accueil(true);else await executer(Duel.riposte(etat));
}
$('equipeInactive').onclick=()=>{if(mode==='choix'&&!etat.termine)appeler(false)};
/* D68 : un bouchon par bestiole de chaque équipe, gris quand elle est K.-O. Seul contre une bestiole sauvage, rien à compter. */
function compter(box,f,k){
 const {total=1,round=0}=JEU.foe,ko=f.forme<=0,equipe=JEU.team();
 const debout=k?Array.from({length:total},(_,i)=>i>round||i===round&&!ko):equipe.map(un=>un===f.un?!ko:!JEU.out(un));
 if(k?total<2:equipe.length<2&&total<2){box.hidden=true;return}
 const reste=debout.filter(Boolean).length;
 box.innerHTML=(k?debout:[...debout].sort((a,b)=>b-a)).map(v=>'<i class="'+(v?'':'ko')+'">'+icone('bouchon')+'</i>').join('');
 box.setAttribute('aria-label',reste+' bestiole'+(reste>1?'s':'')+' en forme sur '+debout.length);
}
