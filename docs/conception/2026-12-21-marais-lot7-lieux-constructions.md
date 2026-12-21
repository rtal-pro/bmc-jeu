# Le marais, lot 7 : les lieux et les petites constructions — conception

Écrit le 21/12/2026, la nuit, Rodolphe dormant : « Tu fais tout jusqu'au bout. Si tu as fini le lot 6, tu passes au
lot 7 ». Le cahier (`docs/conception/2026-12-18-marais-audomarois.md`, « Les lots ») : « Les lieux et les petites
constructions : les trois lieux des missions finis, les quatre coins, les cabanes en bois, les petits moulins aux
ailes qui tournent (le décor animé du lot 6), les ouvrages de l'eau. » Les formes viennent de la recherche
(`projet-l/recherche/2026-12-18-constructions-objets-marais-audomarois.md`, sections 1 à 3 et 8). Décision : D32.

## Ce que je comprends (à vérifier par Rodolphe)

- Les 14 constructions du plan de masse sont aujourd'hui des maisons de la côte posées en attendant (`STAND_INS`) :
  elles deviennent leurs vraies pièces, chacune la sienne.
- Les moulins bougent : les ailes tournent, la roue à palettes aussi. C'est le « décor animé » promis au lot 6.
- Les lieux sans repère en gagnent un : le grand arbre de Bourrasque (lieu D), la tonnelle de l'îlot fleuri (lieu C),
  l'observatoire de la roselière (coin E), la héronnière des saules (coin F), l'épave sous les nénuphars (coin G), le
  vieux lavoir (coin H). La cabane du pêcheur de Flotte se rapproche de son ponton (lieu A), celle du ramasseur de
  gadoue de sa mare (lieu B).
- Les ouvrages de l'eau : les deux vannes du plan (`WEIRS`) reçoivent leur dessin, une vanne à volant en travers du
  canal. Le pont-levis reste écarté (les ponts du lot 4 suffisent au passage) ; les objets posés et la faune restent
  au lot 8.

## Les pièces

Toutes les emprises (largeur × profondeur, en cases) vivent dans `art/maps/marsh_plan.py`
(`CONSTRUCTION_PIECES`), seule source : les pièces en tirent leur taille. Le pied d'une pièce est à 8 points du bas de
son image, comme les maisons.

| Pièce | Ce que c'est | Où |
|---|---|---|
| `marsh_mill_post` | moulin à vent sur pivot : caisse de planches sur son piètement, échelle et queue, 4 ailes à lattis qui tournent | lieu du moulin à vent |
| `marsh_mill_pump` | moulin de pompage, type de l'Aile : tour de planches brunes à pans, effilée, perche de queue, pieux autour, la vis au pied, 4 ailes qui tournent | canal est |
| `marsh_mill_water` | moulin à eau : maisonnette de brique et sa roue à palettes qui tourne dans son bief de planches | canal ouest |
| `marsh_cabin_fisher` | cabane du pêcheur de Flotte : planches goudronnées, filets qui sèchent, nasses | près de l'étang |
| `marsh_cabin_ferry` | cabane du passeur de bacôves : la cloche pour appeler le passeur, la perche | au bord du canal |
| `marsh_cabin_keeper` | cabane du garde : soubassement de brique, lanterne, tableau d'affichage | nord-est |
| `marsh_cabin_ruin` | cabane abandonnée : toit crevé, planches arrachées, lierre, orties | sud-ouest |
| `marsh_cabin_mud` | cabane du ramasseur de gadoue : planches crottées, brouette de vase, grèpes | près de la mare de Gadoue |
| `marsh_shelter_brick` | abri de parcelle en brique : cube rouge-orangé, pannes rouges, cheminée, porte verte | trois potagers |
| `marsh_shelter_planks` | abri de parcelle en planches à clins, outils contre le mur | trois potagers |
| `marsh_observatory` | observatoire : cabane de planches grises sur pilotis, toit d'une seule pente très débordant, trappes | coin E |
| `marsh_washhouse` | vieux lavoir : toit de tuiles sur poteaux de chêne, bassin de pierre à l'eau claire, pierres à laver | coin H |
| `marsh_great_tree` | le grand arbre de Bourrasque : un très vieux saule têtard géant, son tronc creux, sa couronne | lieu D |
| `marsh_flower_arbor` | tonnelle de roses et de clématites, banc, ruches de paille | lieu C |
| `marsh_heronry` | trois vieux saules, leurs nids de branchages, deux hérons | coin F |
| `marsh_wreck` | barque à demi coulée, moussue, nénuphars autour (un décor posé sur l'eau) | coin G |
| `marsh_sluice_ns`, `marsh_sluice_we` | vanne à volant en travers d'un canal, de face ou de profil selon le sens du canal (des décors posés sur l'eau) | les deux vannes du plan |

## Le décor animé

- Une pièce qui tourne déclare son mouvement (`turns` : nombre d'images, position de l'axe depuis son pied, cadence).
  Ses images sont des pièces à part, `<nom>_turn<k>`, dessinées autour de leur axe.
- Les ailes à 4 branches reviennent sur elles-mêmes au quart de tour : 6 images de 15° bouclent sans à-coup. La roue
  à 8 palettes revient au huitième de tour : 4 images de 11,25°.
- `art/build.py` écrit le mouvement dans l'index (`tourne`) ; `src/app/ambiance.js` pose l'image du moment sur la
  construction, seulement près du champ, triée juste devant elle (le héros passe derrière les ailes s'il est derrière
  le moulin). Aucune règle neuve au moteur : c'est une image posée comme une particule, qui ne vit qu'une image.

## La pose

- `CONSTRUCTIONS` donne à chaque construction sa pièce ; la pose ne change pas (au plus près du point voulu, sur la
  prairie ou la gadoue, l'abri dans un coin de son potager, tout reste atteint et le devant aussi).
- Les trois repères neufs entrent dans `CONSTRUCTIONS` avec les autres : l'observatoire près du coin E, le lavoir près
  du coin H, le grand arbre au lieu D.
- Les abris alternent brique et planches d'un potager à l'autre.

## Validation

Comme au lot 6 : pas de tests neufs, des captures que Rodolphe juge ; les suites existantes passent une fois à la fin.
