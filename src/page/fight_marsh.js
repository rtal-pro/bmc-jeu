/* src/page/fight_marsh.js — D106 : les bestioles du marais retravaillées pour le combat. Chacune passe de ses anciennes planches à
   ses cellules, des deux côtés. SHEETS et CONFIG viennent de la livraison (outils/marsh_motion.py) ; le nom « MaraisHD » aussi, ses
   retouches l'appellent ainsi. */
const MaraisHD={ids:new Set(Object.values(SHEETS)),config:CONFIG};
for(const [code,setup] of Object.entries(MaraisHD.config)){
 const id=Registre.findIndex(one=>one.code===code);
 setup.cells=setup.poses.map(([x,y,w,h])=>[SHEETS[code],x,y,w,h]);
 Planches.acteurs[id]=[false,true].map(flip=>({
  flip,flipVictoire:flip,times:setup.times,hd:setup.cells,
  ...Object.fromEntries(['idle','walk','attack','hurt','victory'].map(act=>[act,setup[act].map(pose=>setup.cells[pose])]))
 }));
}
