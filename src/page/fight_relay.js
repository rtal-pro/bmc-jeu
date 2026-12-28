/* src/page/fight_relay.js — D54 : changer de bestiole en plein combat, avec les boutons de Rodolphe. Règles de son grimoire : le
   changement passe avant les attaques et prend le tour, l'Enracinement l'interdit, il annule un coup préparé. Une bestiole K.-O.
   se fait remplacer sans perdre de tour. Celle qui sort garde sa Forme, son Jus et ses maux. (var : lu avant cette ligne) */
var releve=null,banc={};
const equipiers=()=>JEU.team().filter(id=>id!==etat.acteurs[0].id),remplacantes=()=>equipiers().filter(id=>!JEU.out(id));
function fiche(id){
 if(banc[id])return banc[id];
 const f=Duel.acteur(id,profil(id));JEU.rested(f);JEU.armed(f,Duel.equiper);return f;
}
function boutonEquipe(){
 const tenue=etat.acteurs[0].statuts.some(s=>Duel.regles.status[s.nom].held),b=$('equipeInactive');
 b.hidden=false;b.disabled=tenue||!remplacantes().length;
 $('indiceEquipe').textContent=tenue?'Enracinée':b.disabled?'Personne en forme':'Changer';
}
/* force : la sienne est K.-O., il faut en choisir une */
function appeler(force){
 releve={ids:equipiers(),force};
 $('bilan').innerHTML='<span>'+(force?etat.acteurs[0].nom.toUpperCase()+' EST K.-O.':'À LA PLACE DE '+etat.acteurs[0].nom.toUpperCase())+'</span><strong>Qui y va ?</strong>';$('bilan').hidden=false;
 $('retour').hidden=force;$('passerTour').hidden=true;
 boutons.forEach((el,i)=>{
  const id=releve.ids[i];el.hidden=id===undefined;if(el.hidden)return;
  const f=fiche(id),ko=JEU.out(id),etatDe=ko?'K.-O.':'Forme '+f.forme+'/'+f.formeMax;el.disabled=ko;
  el.innerHTML='<canvas width="96" height="84" aria-hidden="true"></canvas><span>'+f.nom+'<span class="detail">'+etatDe+' · Jus '+f.jus+'/'+f.jusMax+'</span></span><span class="cout">Niv. '+f.niveau+'</span>';
  el.setAttribute('aria-label',f.nom+', niveau '+f.niveau+', '+etatDe);Scene.miniature(el.firstChild,id,0);
 });
 if(force)Scene.etape('fin',reduit.matches?350:1450,null,1);
 vue('menu');$('voirStats').hidden=true;pointer(releve.ids.findIndex(id=>!JEU.out(id)),true);
}
function finReleve(){releve=null;$('bilan').hidden=true;$('retour').hidden=$('passerTour').hidden=false}
function renoncer(){if(releve.force)return;finReleve();accueil(true)}
async function relayer(i){
 const id=releve.ids[i];if(id===undefined||JEU.out(id))return;
 const {force}=releve,sort=etat.acteurs[0],f=fiche(id),gardes=Duel.gardes(sort);finReleve();
 JEU.bench(sort);
 banc[sort.id]={...sort,effets:{},prep:null,dernier:null,statuts:sort.statuts.filter(s=>gardes.includes(s.nom))};
 etat.acteurs[0]=f;f.alliee=JEU.team().some(n=>JEU.out(n));ids[0]=id;
 vue('message');raconter('Quinquin','À toi, '+f.nom+' !',force?sort.nom+' se repose.':sort.nom+' revient près de toi.');
 await Scene.chargerDuel(ids);initialiser(f,0);maj(etat.acteurs);
 const ms=reduit.matches?300:1500;
 Scene.etape('entree',ms,{relais:true});await new Promise(resolve=>setTimeout(resolve,ms));Scene.etape(null);
 if(force)accueil(true);else await executer(Duel.riposte(etat));
}
$('equipeInactive').onclick=()=>{if(mode==='choix'&&!etat.termine)appeler(false)};
