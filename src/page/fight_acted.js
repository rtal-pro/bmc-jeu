/* src/page/fight_acted.js — D112 : une bestiole livrée avec ses propres animations de combat (Samarou). Son script dit sa pose, sa place et
   ses effets à chaque instant ; ici, on choisit laquelle de ses séquences joue, et quand, d'après ce que fait le combat.
   ACTED, { code: { motion, sheet, poses } }, vient de sa livraison (outils/acted_motion.py). */
const Acted=(()=>{
const HIGH=100,LOW=.78;                       // le centre de son corps au-dessus du sol, et la taille du camp d'en face : ceux de son script
const scaleOf=camp=>camp?LOW:1,ids=new Map(Object.keys(ACTED).map(code=>[Registre.findIndex(one=>one.code===code),code]));
async function load(id,picture){
 const {motion,sheet,poses}=ACTED[ids.get(id)],atlas=await picture(sheet);
 return {motion,meta:poses,cuts:Object.fromEntries(motion.clips.map(clip=>[clip.id,clip])),poses:poses.map(({atlas:[x,y,width,height]})=>{
  const cell=document.createElement('canvas');Object.assign(cell,{width,height});
  cell.getContext('2d').drawImage(atlas,x,y,width,height,0,0,width,height);return cell;
 })};
}
/* la séquence d'une attaque : selon ce qu'elle est, pas selon le premier type de la bestiole ; rien : une étape sans geste */
const clipOf=blow=>blow.muet?null:blow.i===0?'physical'
 :blow.i===1?{Air:'air',Verdure:'verdure'}[blow.type]??'air':['esquive','precision'].includes(blow.eff)?'agility':'strength';
const acts=blow=>ids.has(blow.debut[blow.qui].id);
/* ses effets remplacent ceux du combat, sauf un sort lancé sur l'autre et les croix d'un soin */
const covers=blow=>acts(blow)&&(blow.i<2||blow.cible===blow.qui&&blow.eff!=='heal');
/* combien dure l'élan, pour que le coup porte au moment prévu par son script */
const lasts=(blow,usual)=>{
 const clip=acts(blow)&&clipOf(blow);if(!clip)return usual;
 return blow.i<2?1000*ACTED[ids.get(blow.debut[blow.qui].id)].motion.clips.find(one=>one.id===clip).impact:Math.max(usual,1100);
};
/* ce que le combat lui fait jouer : { clip, from, at } : la séquence, prise à from seconde, commence à l’instant at */
function cue(a,scene){
 const {action,start,ms,p:blow,gagnant}=scene,{k:camp,acted:{cuts}}=a,busy=a.play&&['physical','air','verdure'].includes(a.play.clip)?ending(a):0;
 if(action==='entree')return blow?.relais&&camp?null:{clip:'entry',from:0,at:start+(blow?.relais?0:600+camp*350)};
 if(action==='fin')return camp===gagnant?{clip:'victory',from:0,at:Math.max(start,busy)}
  :gagnant<0||a.play?.clip==='loss'?null:{clip:'loss',from:cuts.loss.impact,at:Math.max(start,busy)};
 if(action==='attaque'){
  if(blow.qui===camp)return {clip:clipOf(blow),from:0,at:start};
  return blow.cible===camp&&!blow.touche?{clip:'dodge',from:0,at:start+ms-1000*cuts.dodge.impact}:null;
 }
 if(action!=='impact')return null;
 if(!blow.fin[camp].forme)return {clip:'loss',from:cuts.loss.impact,at:blow.qui===camp&&!blow.muet?Math.max(start,busy):start};
 return blow.qui!==camp&&blow.cible===camp&&blow.touche&&(blow.i<2||blow.eff==='pifDown')?{clip:'hurt',from:cuts.hurt.impact,at:start}:null;
}
const ending=a=>a.play.at+1000*(a.acted.cuts[a.play.clip].duration-a.play.from);
function playing(a,now,scene){
 if(scene&&a.seen!==scene){a.seen=scene;const next=cue(a,scene);if(next?.clip)a.next=next}
 if(a.next&&now>=a.next.at||a.next?.clip==='entry'){a.play=a.next;a.next=null}
 if(a.play&&now>=ending(a)&&a.play.clip!=='loss')a.play=null;
 return a.play?{clip:a.play.clip,time:a.play.from+Math.max(0,now-a.play.at)/1000}:{clip:'idle',time:(now/1000+a.k*.9)%a.acted.cuts.idle.duration};
}
/* sans animations (réglage du joueur) : sa pose, à sa place */
function still({motion,cuts},clip){
 const {impact,duration}=cuts[clip],s=motion.state(clip,clip==='idle'?0:clip==='loss'?duration:impact??duration/2);
 return {...s,dx:0,turn:0,z:clip==='loss'?s.z:HIGH,alpha:1,charge:0,ring:-1,projectile:-1,ownHit:0};
}
function draw(ctx,a,now,{scene,base,target,ombre,stable}){
 const {clip,time}=playing(a,now,scene),{motion,poses,meta}=a.acted,side=a.k?1:0,point=([x,y])=>({x,y});
 const s=stable?still(a.acted,clip):motion.state(clip,time),b=motion.geometry(s,{side,scale:scaleOf(side),base:point(base),target:point(target)});
 if(clip==='dodge')s.projectile=-1;            // le projectile de sa démonstration : ici, l'adversaire a le sien
 ctx.save();
 ctx.globalAlpha=s.alpha;ombre(b.x,b.y,95*b.scale*(1-b.z/690));ctx.globalAlpha=1;
 motion.drawEffects(ctx,s,b,'back');
 motion.drawActor(ctx,poses[s.pose],meta[s.pose],b.x,b.y-b.z,b.scale,!!side,s.turn,s.alpha,s.ownHit);
 motion.drawEffects(ctx,s,b,'front');
 ctx.restore();
}
return {ids,load,covers,lasts,draw,middle:camp=>HIGH*scaleOf(camp)};
})();
