/* src/page/fight_lesson.js — D52 : gagner un niveau peut apprendre une attaque ; on la prend tout de suite, à la place d'une des
   quatre, avec les boutons d'attaque de Rodolphe, ou plus tard dans l'encart Équipe. */
let lecon=null;
function instruire(gain){
 if(!gain?.niveaux)return;
 const f=etat.acteurs[0],l=Duel.sorts(f.id),franchi=n=>n>gain.ancienNiveau&&n<=gain.niveau;
 const neufs=l.map((s,i)=>i).filter(i=>franchi(l[i].level)),prenables=neufs.filter(i=>!l[i].ultimate),ligne=texte=>{const s=document.createElement('small');s.className='appris';s.textContent=texte;$('recit').append(s)};
 if(neufs.length){JEU.fresh(f.id,neufs);ligne(f.nom+' a appris '+neufs.map(i=>l[i].name).join(' et ')+' !')}
 if(franchi(JEU.evolveAt(f.id)))ligne(f.nom+' peut évoluer : va voir l’encart Équipe !');
 if(!prenables.length)return;
 const b=document.createElement('button');b.id='prendre';b.className='jaune';b.textContent=prenables.length>1?'Les prendre':'La prendre';
 b.onclick=()=>{lecon=prenables;enseigner()};$('recit').append(b);
}
function enseigner(){
 const [a,b]=etat.acteurs,r=Registre[a.id];
 $('bilan').innerHTML='<span>À LA PLACE DE ?</span><strong>'+Duel.sorts(a.id)[lecon[0]].name+'</strong>';
 $('retour').textContent='Plus tard';$('passerTour').hidden=true;
 boutons.forEach((el,i)=>{
  const s=Duel.coup(a,i);el.hidden=!s||i>=Duel.regles.slots;el.disabled=false;if(el.hidden)return;
  el.innerHTML='<span data-pic>'+icone(JEU.icons.attacks[r.code][a.sorts[i]])+'</span><span>'+s.name+'<span class="detail">'+Duel.resume(a,b,i)+'</span></span><span class="cout">'+s.cost+' Jus</span>';
  el.setAttribute('aria-label','Remplacer '+s.name);
 });
 vue('menu');$('voirStats').hidden=true;pointer(0,true);
}
function remplacer(i){
 if(i<0||i>=Duel.regles.slots)return;
 const f=etat.acteurs[0];f.sorts[i]=lecon.shift();JEU.learn(f.id,f.sorts.slice(0,Duel.regles.slots));
 if(lecon.length)enseigner();else finirLecon();
}
function finirLecon(){
 const f=etat.acteurs[0];lecon=null;$('retour').textContent='Retour';$('passerTour').hidden=false;$('bilan').hidden=true;
 vue('message');raconter(f.nom,'Ses attaques : '+f.sorts.map(i=>Duel.sorts(f.id)[i].name).join(', ')+'.','Tu peux en changer quand tu veux dans l’encart Équipe.');
 $('nouveau').focus({preventScroll:true});
}
