// src/page/bag_team.js — D47 : la fiche d'une bestiole (niveau, Forme, stats expliquées, attaques) et l'onglet Équipe.
// Les chiffres sont ceux du combat : Duel est son moteur, tel quel.
const dessin=nom=>`<svg class="coup" viewBox="0 0 16 16" aria-hidden="true" shape-rendering="crispEdges" stroke="#171324" stroke-width="1" stroke-linejoin="round">${JEU.icons.drawings[nom]}</svg>`;
const STATS=[
['forme','Forme','coeur','Ses points de vie. À zéro, elle est K.-O. Nourris-la, ou laisse-la se reposer.'],
['patate','Patate','gant','La force de ses coups. Plus elle en a, plus ses attaques enlèvent de Forme.'],
['couenne','Couenne','bouclier','Sa résistance. Plus elle est épaisse, moins les coups reçus lui font mal.'],
['frite','Frite','eclair','Sa vitesse. Celle qui a le plus de Frite joue la première à chaque tour.'],
['pif','Pif','cible','Son flair. Chaque point l’aide à toucher, et à esquiver les coups adverses.'],
['jus','Jus','goutte','Son énergie. Ses meilleures attaques en coûtent ; elle en regagne un peu à chaque tour.']];
/* n désigne une bestiole ; espece(n), son numéro du bestiaire : l'équipe peut en compter plusieurs pareilles (D77) */
const espece=n=>n%1000;
const attaque=(n,k)=>JEU.icons.attacks['BMC-'+String(espece(n)).padStart(3,'0')][k];
const BETE={combat:n=>JEU.grow(Duel.acteur(espece(n),{niveau:S.mon[n].lv,xp:S.mon[n].xp}),S.mon[n].plus??{}),
ko:n=>S.mon[n].pv<1,
part:n=>S.mon[n].pv/max(n),
jauge:(k,t,v,c='')=>`<span class="jauge ${c}"><em>${t}</em><i><u style="width:${Math.max(0,Math.min(100,k*100))}%"></u></i><b>${v}</b></span>`,
sante:n=>{const k=BETE.part(n);return BETE.jauge(k,'Forme',BETE.ko(n)?'K.-O.':`${S.mon[n].pv}/${max(n)}`,k>.5?'':k>.2?'moyen':'bas')},
xp:n=>{const{lv,xp}=S.mon[n],s=Duel.seuilXP(lv);return BETE.jauge(s?xp/s:1,'XP',s?`${xp}/${s}`:'MAX','xp')}};
const FICHE={volet:'stats',stat:'patate',coup:0};
/* la plus haute valeur connue de chaque stat, au même niveau : la barre dit si c'est beaucoup */
/* un trésor fait grandir une stat, pour toujours (D49, src/core/training.json) */
const NOMS=Object.fromEntries(STATS.map(([cle,nom])=>[cle,nom]));
const source=stat=>Object.keys(JEU.training).find(id=>JEU.training[id].stat===stat);
const recu=(n,id)=>{const{stat,gain}=JEU.training[id];return(S.mon[n].plus?.[stat]??0)/gain};
for(const id in JEU.training){const{stat,gain,why}=JEU.training[id];OBJ[id][4]=`${NOMS[stat]} +${gain} pour toujours. ${why} ${JEU.most} au plus par bestiole.`}
function grandit(id,n){const m=S.mon[n],{stat,gain}=JEU.training[id];if(recu(n,id)>=JEU.most)return null;
m.plus={...m.plus,[stat]:(m.plus?.[stat]??0)+gain};if(stat==='forme')m.pv=Math.min(max(n)+gain,m.pv+gain);
return`${D(n).nom} : ${NOMS[stat]} +${gain} !`}
const sommet=(cle,lv)=>Math.max(...Object.keys(Registre).map(n=>Duel.acteur(n,{niveau:lv})[cle]));
/* la famille (D48) : ses formes à la suite, et l'évolution avec les règles et les mots du labo de combat */
const suite=n=>{const s=DEX.find(d=>d.evo===espece(n))?.n;return Registre[s]?s:0};
const mure=n=>S.mon[n].lv>=JEU.evolveAt(n);
const possible=n=>suite(n)&&mure(n)&&S.equipe.includes(n);
const FLECHE='<svg class="fleche" viewBox="0 0 10 12" shape-rendering="crispEdges" aria-hidden="true"><path d="M1 0h3v2h2v2h2v4H6v2H4v2H1V9h2V7h1V5H3V3H1z" fill="#ffcf52" stroke="#171324" stroke-width=".8"/></svg>';
function famille(b,n){const s=suite(n),pas=FICHE.pre.map((k,i)=>{const x=D(k),mien=!!S.mon[k],passee=!mien&&FICHE.pre.slice(i).some(q=>S.mon[q]),vue=mien||passee||k===s||S.vus.includes(k);
return`<button class="forme r${Math.min(x.rare,3)} ${mien?'':passee?'passee':'ombre'}" ${k===b.n?`data-n="${n}"`:mien?`data-n="${k}"`:`data-voir="${k}"`} aria-pressed="${k===b.n}" aria-label="${vue?x.nom:'Forme inconnue'}"><span class="scene">${bete(k,'f')}</span><em>${vue?x.nom:'???'}</em></button>`});
const nom=s&&D(s).nom,dit=!s?(FICHE.pre.length>1?`<b>${b.nom}</b> est la dernière forme de sa famille.`:`<b>${b.nom}</b> n’a pas d’évolution.`)
:possible(n)?(FICHE.sur?`Tu es sûr ? <b>${b.nom}</b> ne pourra pas redevenir comme avant.`:`Évolution définitive en <b>${nom}</b>. Niveau et XP conservés.`)
:!mure(n)?`<b>${b.nom}</b> évoluera en <b>${nom}</b> au niveau ${JEU.evolveAt(n)}. Elle est au niveau ${S.mon[n].lv}.`
:`Il faut l’avoir dans ton équipe pour la faire évoluer en <b>${nom}</b>.`;
return[pas.join(FLECHE),dit]}
/* les bestioles de départ ont leur cinématique livrée (D113) ; sinon elle blanchit, hésite entre ses deux formes de plus en plus vite, puis éclate de lumière */
async function evolue(n){const s=suite(n);if(!possible(n)||FICHE.occupe)return;FICHE.occupe=true;FICHE.sur=false;save();
const scene=$('b-fiche').querySelector('.big'),etat=JEU.evolve(n,s);if(!etat){FICHE.occupe=false;return}
S.mon=etat.mon;S.equipe=etat.equipe;S.vus=etat.vus;
$('b-fiche').classList.add('mue');
const jouee=await BMCStarterEvolution.play({fromCode:Registre[espece(n)].code,toCode:Registre[s].code,level:S.mon[etat.choisie].lv});
if(!jouee&&!matchMedia('(prefers-reduced-motion:reduce)').matches){
const avant=scene.querySelector('.bete'),t=document.createElement('template');t.innerHTML=bete(s,'f');const apres=t.content.firstChild;apres.style.opacity=0;apres.classList.add('neuf');avant.after(apres);
const attend=ms=>new Promise(r=>setTimeout(r,ms));scene.classList.add('blanc');await attend(650);
for(let i=0,d=260;i<11;i++,d=Math.max(55,d*.8)){const la=i%2===0;avant.style.opacity=la?0:1;apres.style.opacity=la?1:0;await attend(d)}
avant.style.opacity=0;apres.style.opacity=1;
scene.insertAdjacentHTML('beforeend','<i class="flash"></i>'+Array.from({length:12},(_,i)=>`<i class="etoile" style="--a:${i*30}deg;--d:${i%2?78:112}px"></i>`).join(''));await attend(180);scene.classList.remove('blanc');await attend(900)}
$('b-fiche').classList.remove('mue');FICHE.occupe=false;BESTIAIRE.va(etat.choisie);equipe()}
function detail(b,n){const f=BETE.combat(n);
if(FICHE.volet==='coups')return SORTS.detail(n);
if(FICHE.volet==='evo')return famille(b,n);
const s=STATS.find(x=>x[0]===FICHE.stat);
return[STATS.map(([cle,nom,ic])=>{const v=cle==='forme'?f.formeMax:f[cle];return`<button class="case" data-stat="${cle}" aria-pressed="${cle===FICHE.stat}">${dessin(ic)}<span>${nom}</span>${S.mon[n].plus?.[cle]?`<small class="gain">+${S.mon[n].plus[cle]}</small>`:''}<b>${v}</b><i style="--k:${v/sommet(cle==='forme'?'formeMax':cle,f.niveau)}"></i></button>`}).join(''),`<b>${s[1]}</b> ${s[3]}`+(source(s[0])?` <u>${im(source(s[0]))}+${JEU.training[source(s[0])].gain}</u>`:'')]}
FICHE.dessine=(b,{n,vue,pre,remplace})=>{FICHE.pre=pre;const eq=S.equipe.includes(n),seule=S.equipe.length<2,[cases,dit]=detail(b,n),num='N° '+String(b.n).padStart(3,'0');
const gestes=b.spr?`<button class="geste" data-a="tourne" aria-label="Tourner">${dessin('changer')}</button><button class="geste" data-a="reac" aria-label="Réaction">${dessin('danse')}</button>`:'';
return`<div class="big z ${BETE.ko(n)?'ko':''}" style="background-image:url(${JEU.file('z'+(b.zone||2))})">${bete(n,vue)}<small class="num">${num}</small><strong class="lv">Niv. ${S.mon[n].lv}</strong><div class="gestes">${gestes}</div><div class="maux">${(S.mon[n].maux??[]).map(m=>`<span class="mal" title="${JEU.book.rules.status[m].description}">${m}</span>`).join('')}</div></div>
<div class="nom"><h2>${b.nom}</h2><div class="tag">${types(n)}<span class="t${b.rare}">${RARB[b.rare]}</span></div></div>
<div class="jauges">${BETE.sante(n)}${BETE.xp(n)}</div>
${remplace?`<p class="dit">Elle prend la place de qui ?</p><div class="cases trois">${S.equipe.map((q,i)=>`<button class="case evol" data-place="${i}" aria-label="Remplacer ${D(q).nom}, niveau ${S.mon[q].lv}">${vig(q)}<span>${D(q).nom}<small>Niv. ${S.mon[q].lv}</small></span></button>`).join('')}</div><div class="act seul"><button data-a="non">Garder l'équipe</button></div>`
:`<div class="volets">${[['stats','Stats'],['coups','Attaques'],['evo','Famille']].map(([k,t])=>`<button data-volet="${k}" aria-pressed="${k===FICHE.volet}">${t}${k==='coups'&&SORTS.neufs(n)||k==='evo'&&possible(n)?'<i class="neuf">!</i>':''}</button>`).join('')}</div><div class="cases ${FICHE.volet==='coups'&&SORTS.livre===n?'livre':''} ${FICHE.volet==='evo'?'chaine n'+FICHE.pre.length:''}">${cases}</div><p class="dit" aria-live="polite">${dit}</p>
${FICHE.volet==='coups'&&SORTS.gestes(n)?SORTS.gestes(n):FICHE.volet==='evo'&&possible(n)?(FICHE.sur?'<div class="act"><button class="go" data-mue="1">Confirmer</button><button data-sur="non">Annuler</button></div>':`<div class="act seul"><button class="go" data-sur="oui">Évoluer en ${D(suite(n)).nom}</button></div>`):`<div class="act ${eq&&!seule&&JEU.refuge?'':'seul'}">${!eq?JEU.refuge?'<button class="go" data-a="equipe">Mettre en équipe</button>':'<button class="go" disabled>Elle est au refuge</button>':S.equipe[0]===n?`<button class="go" disabled>En tête d’équipe</button>`:`<button class="go" data-tete="1">Passer en tête</button>`}${eq&&!seule&&JEU.refuge?'<button data-retire="1">Retirer</button>':''}</div>`}`}`};
/* l'onglet Équipe : ses places, puis le refuge */
let onglet='dex';const NB=JEU.places,bacB=$('b-grille').closest('.bac'),vueE=document.createElement('div');vueE.className='equipe';
vueE.innerHTML='<div class="places" id="e-places"></div><div class="refuge"><button data-bas="objets">Objets</button><button data-bas="refuge">Refuge <span id="e-nb"></span></button><small id="e-dit" aria-live="polite"></small></div><div class="grid" id="e-objets"></div><div class="grid" id="e-refuge" data-depot="refuge"></div>';bacB.append(vueE);
const mode=document.createElement('div');mode.className='sw';mode.id='b-mode';mode.dataset.e='bestiaire';
mode.innerHTML='<button data-o="dex">Bestioles</button><button data-o="equipe">Équipe</button>';document.querySelector('.top').append(mode);
function equipe(){const choix=BESTIAIRE.choisi();bacB.dataset.o=onglet;for(const b of mode.children)b.setAttribute('aria-pressed',b.dataset.o===onglet);
if(onglet!=='equipe')return;
$('e-places').innerHTML=Array.from({length:NB},(_,i)=>{const n=S.equipe[i];if(!n)return`<div class="place libre" data-depot="${i}"><b class="inc">+</b><span>Place libre</span></div>`;const b=D(n);
return`<button class="place s r${Math.min(b.rare,3)} ${BETE.ko(n)?'ko':''}" data-n="${n}" data-depot="${i}" aria-pressed="${n===choix}" aria-label="${b.nom}, niveau ${S.mon[n].lv}, Forme ${S.mon[n].pv} sur ${max(n)}"><small class="tete ${i?'rang':''}">${i?i+1:'En tête'}</small><strong class="lv">Niv. ${S.mon[n].lv}</strong>${SORTS.neufs(n)?'<i class="neuf">Nouveau</i>':possible(n)?'<i class="neuf">Évolue !</i>':''}<span class="scene">${bete(n,'f')}</span><span class="nm">${b.nom}</span>${BETE.sante(n)}${BETE.xp(n)}</button>`}).join('');
const l=Object.keys(S.mon).map(Number).filter(n=>!S.equipe.includes(n));$('e-nb').textContent=l.length||'';
$('e-refuge').innerHTML=l.map(n=>{const b=D(n);return`<button class="s dex r${Math.min(b.rare,3)}" data-n="${n}" aria-pressed="${n===choix}" aria-label="${b.nom}, niveau ${S.mon[n].lv}">${vig(n)}<small>Niv. ${S.mon[n].lv}</small>${BETE.jauge(BETE.part(n),'','',BETE.part(n)>.5?'':BETE.part(n)>.2?'moyen':'bas')}</button>`}).join('')||'<p class="none">Personne au refuge : tes bestioles sont toutes avec toi.</p>';
objets()}
/* sous l'équipe : les objets à donner, partout ; le refuge, où l'on n'échange que chez Solange */
let bas=JEU.refuge?'refuge':'objets',don=null,mot=null;
const utiles=()=>S.bag.filter(b=>OBJ[b.id][1]==='nour'||JEU.training[b.id]).sort((a,b)=>!!JEU.training[b.id]-!!JEU.training[a.id]);
function objets(){vueE.dataset.bas=bas;for(const b of vueE.querySelectorAll('[data-bas]'))b.setAttribute('aria-pressed',b.dataset.bas===bas);
const l=utiles(),o=l.find(b=>b.u===don);if(!o)don=null;vueE.classList.toggle('donne',!!o);
$('e-objets').innerHTML=l.map(b=>`<button class="s r${OBJ[b.id][2]}" data-u="${b.u}" aria-pressed="${b.u===don}" aria-label="${OBJ[b.id][0]}, ${b.n}">${im(b.id)}<b>${b.n}</b>${JEU.training[b.id]?`<small>${NOMS[JEU.training[b.id].stat]}</small>`:''}</button>`).join('')||'<p class="none">Rien à donner. Les trésors et les bons petits plats se trouvent en fouillant le marais.</p>';
$('e-dit').innerHTML=mot??(bas==='refuge'?JEU.refuge?'Fais glisser une bestiole pour l’échanger':'Pour changer ton équipe, va voir '+JEU.keeper+' au refuge':o?`<b>${OBJ[o.id][0]}</b> ${JEU.training[o.id]?`${NOMS[JEU.training[o.id].stat]} +${JEU.training[o.id].gain} pour toujours.`:OBJ[o.id][4]} À qui ?`:'Choisis un objet, puis la bestiole');mot=null}
function offre(u,n){const b=S.bag.find(x=>x.u===u),t=nourrit(b.id,n);
if(!t){mot=`<b>${D(n).nom}</b> `+(S.mon[n].pv<1?'est K.-O. Laisse-la se reposer.':JEU.training[b.id]?`a déjà reçu ses ${JEU.most}.`:GOUT[b.id]&&!aime(b.id,n)?'n’aime pas ça.':'n’en a pas besoin.');BESTIAIRE.va(n);equipe();return}
b.n--;if(b.n<1)S.bag=S.bag.filter(x=>x!==b);mot=t;if(JEU.training[b.id])Object.assign(FICHE,{volet:'stats',stat:JEU.training[b.id].stat});save();BESTIAIRE.va(n);equipe();joie();
const c=vueE.querySelector(`.place[data-n="${n}"]`);c?.classList.add('recoit');c?.insertAdjacentHTML('beforeend',`<i class="plus">${JEU.training[b.id]?NOMS[JEU.training[b.id].stat]+' +'+JEU.training[b.id].gain:'♥'}</i>`)}
/* depuis le sac : l'objet attend, déjà choisi, devant l'équipe */
function donner(u){don=u;bas='objets';onglet='equipe';document.querySelector('.nav a[href="#bestiaire"]').click();if(!S.equipe.includes(BESTIAIRE.choisi()))BESTIAIRE.va(S.equipe[0]);equipe()}
/* déplacer une bestiole ou un objet : son geste du sac (glisser.js) */
const reste=n=>S.equipe.filter(q=>q!==n);
glisser(vueE,'[data-n],[data-u]',{prend:el=>el.dataset.u?{u:+el.dataset.u}:JEU.refuge||S.equipe.includes(+el.dataset.n)?+el.dataset.n:null,image:n=>n.u?im(S.bag.find(b=>b.u===n.u).id):bete(n,'f'),
debut:()=>vueE.classList.add('bouge'),fin:()=>vueE.classList.remove('bouge'),
accepte:(n,c)=>{if(n.u)return c!=='refuge'&&!!S.equipe[c];const dedans=S.equipe.includes(n);return c!=='refuge'||JEU.refuge&&dedans&&S.equipe.length>1},
lache:(n,c)=>{if(c===null)return;if(n.u){offre(n.u,S.equipe[c]);return}const dedans=S.equipe.includes(n);
if(c==='refuge')S.equipe=reste(n);
else if(dedans||S.equipe.length<NB){const l=reste(n);l.splice(+c,0,n);S.equipe=l}
else S.equipe[+c]=n;
save();BESTIAIRE.va(n);equipe()}});
vueE.onclick=e=>{const b=e.target.closest('[data-n],[data-u],button[data-bas]');if(!b)return;
if(b.dataset.bas){bas=b.dataset.bas;don=null;objets();return}
if(b.dataset.u){don=don===+b.dataset.u?null:+b.dataset.u;objets();return}
if(don!==null&&S.equipe.includes(+b.dataset.n)){offre(don,+b.dataset.n);return}
BESTIAIRE.va(+b.dataset.n);equipe()};
mode.onclick=e=>{const b=e.target.closest('button');if(!b)return;onglet=b.dataset.o;if(onglet==='equipe'&&!S.mon[BESTIAIRE.choisi()])BESTIAIRE.va(S.equipe[0]);equipe()};
$('b-fiche').addEventListener('click',e=>{const d=e.target.closest('button')?.dataset,n=BESTIAIRE.choisi();if(!d)return;
if(d.mue)return void evolue(n);const sur=d.sur==='oui'||!!d.voir&&+d.voir===suite(n)&&!!possible(n),change=sur!==!!FICHE.sur;FICHE.sur=sur;
if(d.volet)FICHE.volet=d.volet;if(d.stat)FICHE.stat=d.stat;if(d.coup)FICHE.coup=+d.coup;
if(d.tete)S.equipe=[n,...S.equipe.filter(q=>q!==n)];if(d.retire)S.equipe=S.equipe.filter(q=>q!==n);
if(change||d.volet||d.stat||d.coup||d.tete||d.retire){save();BESTIAIRE.fiche()}
equipe()});
{const dex=ECRANS.bestiaire;ECRANS.bestiaire=()=>{dex();equipe()}}
