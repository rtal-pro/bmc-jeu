/* src/page/fight_gain.js — D73 : l'expérience gagnée se voit. « +55 XP » s'élève de la bestiole, sa barre se remplit, et à chaque niveau
   passé elle éclate, puis repart de zéro. Des minuteries et des transitions, pas d'images comptées : un onglet caché n'arrête rien. */
const patienter=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function montrerGain(gain){
 if(!gain?.recu)return;
 const f=etat.acteurs[0],terrain=$('delta').parentElement,calme=reduit.matches,[x,y]=Terrains.centres[0];
 const poser=(classe,html)=>{const el=document.createElement('div');el.className=classe;el.innerHTML=html;terrain.append(el);return el};
 let niveau=gain.ancienNiveau,avant=gain.xp-gain.recu;
 for(let n=niveau;n<gain.niveau;n++)avant+=Duel.seuilXP(n);
 terrain.querySelectorAll('.gain,.gainVol').forEach(el=>el.remove());
 const boite=poser('gain','<span class="gainTete"><span>'+f.nom+'</span><span class="plaque or">Niv. '+niveau+'</span><b>+'+gain.recu+' XP</b></span><span class="gainRail"><i></i></span><span class="gainCompte"></span>');
 const barre=boite.querySelector('i'),plaque=boite.querySelector('.plaque'),compte=boite.querySelector('.gainCompte');
 const remplir=(xp,ms)=>{const seuil=Duel.seuilXP(niveau);barre.style.transitionDuration=ms+'ms';void barre.offsetWidth;barre.style.width=(seuil?100*xp/seuil:100)+'%';compte.textContent=seuil?xp+' / '+seuil:'Niveau maximal'};
 remplir(avant,0);
 if(!calme){const vol=poser('gainVol','+'+gain.recu+' XP');vol.style.left=x/418*100+'%';vol.style.top=(y-52)/194*100+'%';await patienter(450)}
 const pas=calme?0:gain.niveaux>2?380:gain.niveaux?650:900;
 while(niveau<gain.niveau){
  remplir(Duel.seuilXP(niveau),pas);await patienter(pas);
  niveau++;plaque.textContent='Niv. '+niveau;fiches[0].querySelector('.niveaubande').firstChild.textContent='Niv. '+niveau;
  boite.classList.remove('monte');void boite.offsetWidth;boite.classList.add('monte');remplir(0,0);
  if(niveau===gain.niveau){
   $('bilan').innerHTML='<span>NIVEAU SUPÉRIEUR</span><strong>Niveau '+niveau+' !</strong>';
   const eclat=poser('gainEclat','<i></i>'.repeat(12));eclat.style.left=x/418*100+'%';eclat.style.top=y/194*100+'%';setTimeout(()=>eclat.remove(),1300);
   fiches[0].classList.add('monte');
  }
  await patienter(calme?0:niveau===gain.niveau?450:160);
 }
 remplir(gain.xp,pas);await patienter(pas);
}
