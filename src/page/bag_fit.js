// src/page/bag_fit.js — D47 : ses listes se feuillettent au lieu de défiler, et le sac dit le moment de la journée.
{
const LISTES=['grid','b-grille','m-grille','e-refuge','e-objets','q-grille'],etat={};
const sur=(e,haut)=>{const r=e.getBoundingClientRect();return[r.top-haut,r.bottom-haut]};
/* une section : un titre qui reste affiché, puis des rangées ; une page ne mélange pas deux sections (les zones du bestiaire) */
function sections(box){if(box.id!=='b-grille')return[{tete:box.querySelector(':scope>.avance'),cases:[...box.children].filter(e=>!e.matches('.avance'))}];
return[...box.querySelectorAll(':scope>h2')].map(h=>({tete:h,cases:[...h.nextElementSibling.children]}))}
function feuillete(box,vise){const e=etat[box.id];if(!box.clientHeight)return;
box.querySelectorAll('.hors').forEach(x=>x.classList.remove('hors'));
const pages=[],secs=sections(box),st=getComputedStyle(box),place=box.clientHeight-parseFloat(st.paddingTop)-parseFloat(st.paddingBottom);
for(const s of secs){if(!s.cases.length)continue;
const haut=(s.tete??s.cases[0]).getBoundingClientRect().top,debut=sur(s.cases[0],haut)[0];let page=null,base=0;
for(const c of s.cases){const[y0,y1]=sur(c,haut);
if(!page||y1-base+debut>place+1&&y0>base+1){page={s,cases:[]};pages.push(page);base=y0}
page.cases.push(c)}}
const choisi=box.querySelector('[aria-pressed=true]'),n=pages.findIndex(p=>p.cases.includes(choisi)),cle=choisi&&JSON.stringify(choisi.dataset);
if(vise!==undefined)e.page=vise;else if(cle!==e.cle&&n>=0)e.page=n;
e.cle=cle;e.page=Math.max(0,Math.min(pages.length-1,e.page));
const garde=pages[e.page];
for(const p of pages)if(p!==garde)p.cases.forEach(c=>c.classList.add('hors'));
for(const s of secs)if(garde&&s!==garde.s){s.tete?.classList.add('hors');s.cases[0]?.parentElement.classList.add('hors')}
e.total=pages.length;e.barre.classList.toggle('seule',pages.length<2);e.barre.children[1].textContent=(e.page+1)+' / '+Math.max(1,pages.length)}
for(const id of LISTES){const box=$(id),barre=document.createElement('div');barre.className='pages seule';
barre.innerHTML='<button class="bt" aria-label="Page précédente">‹</button><span aria-live="polite">1 / 1</span><button class="bt" aria-label="Page suivante">›</button>';
box.after(barre);const e=etat[id]={page:0,cle:null,total:1,barre};
const tourne=d=>feuillete(box,(e.page+d+e.total)%e.total);
barre.firstChild.onclick=()=>tourne(-1);barre.lastChild.onclick=()=>tourne(1);
new MutationObserver(()=>feuillete(box)).observe(box,{childList:true});
new ResizeObserver(()=>feuillete(box)).observe(box);
box.addEventListener('wheel',ev=>{ev.preventDefault();if(e.total<2||ev.timeStamp-(e.roue??0)<260)return;e.roue=ev.timeStamp;tourne(Math.sign(ev.deltaY))},{passive:false});
/* au clavier, la case suivante est sur l'autre page : on la tourne */
box.addEventListener('keydown',ev=>{const d={ArrowRight:1,ArrowDown:1,ArrowLeft:-1,ArrowUp:-1}[ev.key];if(!d||e.total<2)return;const la=document.activeElement;
queueMicrotask(()=>{if(document.activeElement!==la||e.page+d<0||e.page+d>=e.total)return;tourne(d);const v=[...box.querySelectorAll('button')].filter(b=>b.offsetParent);v.at(d>0?0:-1)?.focus()})})}
/* le moment de la journée : certaines bestioles ne sortent qu'à leur heure */
const{nom,heure,ciel,astre}=JEU.moment(),m=document.createElement('p');m.className='bourse moment';m.setAttribute('aria-label','Moment de la journée : '+nom+', '+heure);
const carres=(c,l)=>l.map(([x,y,w,k])=>`<rect x="${x}" y="${y}" width="${w}" height="${k}" fill="${c}"/>`).join('');
const DESSIN={soleil:carres('#fff3a0',[[7,1,2,2],[7,13,2,2],[1,7,2,2],[13,7,2,2],[3,3,1,1],[12,3,1,1],[3,12,1,1],[12,12,1,1]])+carres('#ffd23e',[[5,4,6,8],[4,5,8,6]])+carres('#fff6c4',[[6,5,3,2]]),
lever:carres('#fff3a0',[[7,2,2,2],[2,5,2,1],[12,5,2,1]])+carres('#ffd23e',[[5,6,6,5],[4,8,8,3]])+carres('#2f7d38',[[0,11,16,5]])+carres('#8be35c',[[0,11,16,1]]),
coucher:carres('#ffb04a',[[5,7,6,4],[4,9,8,2]])+carres('#1d4a55',[[0,11,16,5]])+carres('#ffcf7a',[[5,12,6,1],[6,14,4,1]]),
lune:carres('#ffe99a',[[6,2,4,1],[4,3,4,1],[3,4,4,2],[3,6,3,4],[3,10,4,2],[4,12,4,1],[6,13,5,1],[7,11,1,1],[8,12,4,1]])+carres('#fff',[[12,4,1,1],[2,6,1,1],[13,9,1,1],[3,12,1,1]])};
m.innerHTML=`<svg viewBox="0 0 16 16" shape-rendering="crispEdges" aria-hidden="true"><rect width="16" height="16" fill="${ciel}"/>${DESSIN[astre]}</svg><strong>${nom}</strong><small>${heure}</small>`;
document.querySelector('.top .bourse').before(m);
}
