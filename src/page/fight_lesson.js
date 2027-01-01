/* src/page/fight_lesson.js — D52, D114 : gagner un niveau peut apprendre une attaque. La fiche livrée (BMCCompetences, outils/fight_screen.py)
   la montre et la fait équiper à la place d'une des quatre ; reportée, elle attend dans le grimoire. Le combat ne se ferme qu'après. */
async function instruire(gain){
 if(!gain?.niveaux)return;
 const f=etat.acteurs[0],liste=Duel.sorts(f.id),neufs=BMCCompetences.indices(liste,gain),places=Duel.regles.slots,seuil=JEU.evolveAt(f.id);
 const ligne=texte=>{const s=document.createElement('small');s.className='appris';s.textContent=texte;$('recit').append(s)};
 if(seuil>gain.ancienNiveau&&seuil<=gain.niveau)ligne(f.nom+' peut évoluer : va voir l’encart Équipe !');
 if(!neufs.length)return;
 JEU.fresh(f.un,neufs);ligne(f.nom+' a appris '+neufs.map(i=>liste[i].name).join(' et ')+' !');
 await BMCCompetences.ouvrir({nom:f.nom,liste,kit:f.sorts.slice(0,places),neufs,picto:i=>icone(JEU.icons.attacks[Registre[f.id].code][i]),
  appliquer:kit=>{JEU.learn(f.un,kit);f.sorts.splice(0,places,...kit)}});
}
