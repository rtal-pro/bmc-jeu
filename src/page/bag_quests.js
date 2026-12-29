/* src/page/bag_quests.js — D69 : les quêtes, rangées comme le sac : des poches, une liste, une carte. */
{
const QUETES={poche:'all',choix:null},P=[['all','Toutes','par','all'],['cours','En cours','loupe','appat'],['prendre','À prendre','p_tres','comb'],['fini','Finies','star','trou']];
const N=JEU.questNodes,mk=N.make,dans=(q,p)=>p==='all'||q.state===p;
const visage=(q,k)=>{const i=N.icon({who:q.who})??Object.assign(new Image(),{src:JEU.file('par')});const f=mk('span','fente '+k,i);if(q.followed)f.append(Object.assign(new Image(),{src:JEU.file('star'),className:'suivie',alt:'Suivie'}));return f};
const ETAT={cours:q=>q.followed?'Suivie':'En cours',prendre:()=>'À prendre',fini:()=>'Finie'};
function rangee(q){const b=mk('button','ligne '+q.state);b.dataset.q=q.id;b.dataset.vue=QUETES.poche;b.dataset.p=q.main?'comb':'quest';b.setAttribute('aria-pressed',q.id===QUETES.choix);
const pas=mk('span','pas',...q.steps.map((s,i)=>mk('i',i<q.at?'fait':i===q.at?'encours':'')));
b.append(visage(q,''),mk('span','mots',mk('strong','',q.title),mk('small','',q.main?'Quête principale':q.person),mk('em','',q.state==='fini'?'Quête finie':q.state==='prendre'?'Retourne voir '+q.person+'.':q.text)),mk('span','cote',mk('span','etat',ETAT[q.state](q)),pas));return b}
function carte(q){const c=$('q-fiche');if(!q){c.dataset.p='quest';c.replaceChildren(mk('div','ban','Aucune quête choisie'),mk('p','eff vide','Parle aux habitants : une bulle montre ceux qui ont besoin de toi.'));return}
c.dataset.p=q.main?'comb':'quest';
const bas=mk('div','act seul');
if(q.state==='cours'&&!q.main){const s=mk('button','go',q.followed?'★ Quête suivie':'Suivre cette quête');s.id='q-suivre';s.disabled=q.followed;bas.append(s)}
else bas.append(mk('p','avis',q.state==='fini'?'✓ Quête finie':q.main?'Toujours affichée à l’écran.':'Retourne voir '+q.person+' pour l’accepter.'));
const prix=q.reward.length||q.rewardText?mk('div','prime',mk('h3','','Récompense'),q.reward.length?mk('span','fentes',...q.reward.map(N.slot)):mk('p','',q.rewardText)):'';
c.replaceChildren(mk('div','ban',q.main?'Quête principale':'Quête secondaire'),mk('div','qui',visage(q,'grande'),mk('div','',mk('h2','',q.title),mk('p','de',q.main?'Pour ta petite sœur':'Donnée par '+q.person))),
mk('p','eff',q.state==='fini'&&q.main?q.text:q.summary??''),N.steps(q),prix,bas)}
function affiche(){const tout=JEU.quests();let vues=tout.filter(q=>dans(q,QUETES.poche));
if(!vues.some(q=>q.id===QUETES.choix))QUETES.choix=vues[0]?.id??null;
$('q-poches').replaceChildren(...P.map(([id,nom,image,teinte])=>{const n=tout.filter(q=>dans(q,id)).length,b=mk('button','',Object.assign(new Image(),{src:JEU.file(image),alt:''}),mk('strong','',nom),mk('span','',String(n)));b.dataset.poche=id;b.dataset.p=teinte;b.setAttribute('aria-pressed',id===QUETES.poche);return b}));
$('q-grille').replaceChildren(...vues.length?vues.map(rangee):[mk('p','none',{prendre:'Aucune quête en attente. Une quête refusée se retrouve ici.',fini:'Aucune quête finie pour le moment.'}[QUETES.poche]??'Aucune quête en cours. Parle aux habitants : une bulle montre ceux qui ont besoin de toi.')]);
carte(vues.find(q=>q.id===QUETES.choix))}
$('q-poches').onclick=e=>{const b=e.target.closest('button');if(b){QUETES.poche=b.dataset.poche;affiche()}};
$('q-grille').onclick=e=>{const b=e.target.closest('button');if(b){QUETES.choix=b.dataset.q;affiche();$('q-grille').querySelector('[aria-pressed=true]')?.focus()}};
$('q-fiche').addEventListener('click',e=>{if(e.target.closest('#q-suivre')){JEU.follow(QUETES.choix);affiche()}});
ECRANS.quetes=()=>{const suivie=JEU.quests().find(q=>JEU.quest==='story'?q.main:q.followed);QUETES.choix??=suivie?.id??null;affiche()};
}
