/* src/page/bag_spells.js — D51 : le volet Attaques de la fiche. Ses quatre sorts, et le grimoire pour en changer (JEU.book). */
const SORTS={livre:null,vu:0,
neufs:n=>S.mon[n].neufs?.length>0,
kit:n=>Duel.selection(espece(n),S.mon[n].lv,S.mon[n].sorts??[]),
dit(s){const fois=s.hits[1]===1?'':' ×'+(s.hits[0]===s.hits[1]?s.hits[0]:s.hits.join(' à ')),v=s.values;
const force=v?`Puissance ${Math.min(...v)} à ${Math.max(...v)}`:s.power?`Puissance ${s.power}${fois}`:'';
const texte=`${[s.cost?s.cost+' Jus':'Gratuit',force,s.target.startsWith('soi')?'':(s.power?s.accuracy:s.singleRoll?s.chance:100)+' %'].filter(Boolean).join(' · ')}. ${s.effect}`;
return`<b class="${texte.length>84?'longue':''}">${s.name}</b> ${texte}`},
detail(n){const l=Duel.sorts(espece(n)),kit=SORTS.kit(n);
if(SORTS.livre!==n){const k=Math.min(FICHE.coup,kit.length-1);
return[kit.map((i,p)=>`<button class="case" data-coup="${p}" aria-pressed="${p===k}">${dessin(attaque(n,i))}<span>${l[i].name}</span></button>`).join(''),SORTS.dit(l[kit[k]])]}
return[l.map((s,i)=>{const su=s.level<=S.mon[n].lv;return`<button class="case sort ${su?'':'verrou'} ${kit.includes(i)?'pris':''} ${S.mon[n].neufs?.includes(i)?'frais':''}" data-sort="${i}" aria-pressed="${i===SORTS.vu}" aria-label="${s.name}${su?'':', niveau '+s.level}">${dessin(attaque(n,i))}${su?'':`<small>Niv. ${s.level}</small>`}</button>`}).join(''),SORTS.dit(l[SORTS.vu])]},
gestes(n){const l=Duel.sorts(espece(n));if(SORTS.livre!==n)return l.length>JEU.book.rules.slots?'<div class="act seul"><button class="go" data-livre="ouvre">Changer ce sort</button></div>':'';
const s=l[SORTS.vu],non=s.level>S.mon[n].lv?'Niveau '+s.level:s.ultimate?'Ultime : toujours prêt':SORTS.kit(n).includes(SORTS.vu)?'Déjà choisi':'';
return`<div class="act"><button class="go" data-livre="prend" ${non?'disabled':''}>${non||'Prendre'}</button><button data-livre="ferme">Retour</button></div>`}};
$('b-fiche').addEventListener('click',e=>{const d=e.target.closest('button')?.dataset,n=BESTIAIRE.choisi();if(!d||!d.livre&&!d.sort&&!d.volet)return;
if(d.volet||d.livre==='ferme')SORTS.livre=null;
/* une attaque apprise ouvre le grimoire sur elle ; vue, elle n'est plus nouvelle */
if(d.volet==='coups'&&SORTS.neufs(n)){FICHE.volet='coups';SORTS.livre=n;SORTS.vu=S.mon[n].neufs[0];BESTIAIRE.fiche();S.mon[n].neufs=[];save();return}
if(d.sort)SORTS.vu=+d.sort;
if(d.livre==='ouvre'){SORTS.livre=n;SORTS.vu=SORTS.kit(n)[FICHE.coup]??0}
if(d.livre==='prend'){const kit=SORTS.kit(n);kit[Math.min(FICHE.coup,kit.length-1)]=SORTS.vu;S.mon[n].sorts=kit;SORTS.livre=null;save()}
BESTIAIRE.fiche()},true);
