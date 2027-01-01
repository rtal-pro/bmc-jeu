/* src/page/bag_refuge.js — D115 : l'écran livré du refuge (bmcGestionRefuge, outils/bag_screen.py) range l'équipe de Quinquin. Il travaille sur un
   brouillon ; validé, il passe par l'état du sac, comme un échange fait à la main (D49). */
if(JEU.refuge){
const gererRefuge=fermer=>bmcGestionRefuge({limit:NB,initial:S.equipe.slice(),
rows:Object.keys(S.mon).map(Number).map(n=>({id:n,name:D(n).nom,type:D(n).type,lv:S.mon[n].lv,xp:S.mon[n].xp,hp:S.mon[n].pv,max:max(n),art:vig(n)})),
commit:choisies=>{S.equipe=choisies;save()},close:fermer});
const gerer=document.createElement('button');gerer.textContent='Gérer';gerer.id='e-gerer';
gerer.onclick=()=>gererRefuge(()=>{BESTIAIRE.va(S.equipe[0]);equipe()});$('e-dit').before(gerer);
/* demandé à Solange : l'écran s'ouvre tout de suite, et se ferme sur le jeu */
if(JEU.quest==='refuge')addEventListener('load',()=>gererRefuge(JEU.close));
}
