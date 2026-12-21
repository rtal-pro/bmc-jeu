# Le marais : le chemin de ronde — conception (hors du cahier des lots, place à fixer par Rodolphe)

> 20/12/2026. À approuver par Rodolphe. Appelée « lot 6 » par erreur le 20/12 : dans le cahier (`2026-12-18-marais-audomarois.md`), le lot 6 est les 8 bâtiments animés ; « lot 6 » ci-dessous désigne ce chantier. Suite du lot 5 (`2026-12-18-marais-plan-lot5.md`) ; décisions D25 à D28
> (`.claude/DECISIONS.md`). Journal : `.superpowers/marais/progress.md`.

## L'intention

Rodolphe, 20/12 : « le héros monte vraiment, se balader et regarder la ville, et ensuite on ajoutera des décors et
objets dans les tours ». Monter sur la muraille, en faire le tour à pied, regarder la ville d'en haut. Les tours
s'ouvrent : des salles, vides d'abord, meublées dans un lot à part.

## Ce que Rodolphe a tranché (20/12)

- **Le héros monte vraiment** (approche A ci-dessous) : sur le dessus du mur, dans le même monde, dessiné relevé de
  3 cases.
- **La caméra dézoome en haut, en douceur** : un cran entier sur le chemin de ronde (sur l'iPad en paysage, un point
  passe de 3 à 2 pixels d'écran ; en portrait de 4 à 3), le second cran plus tard, au sommet des tours (« plus on monte,
  plus on voit loin »). Rodolphe demandait 3 crans « pour une impression de hauteur » ; en paysage il n'en existe que 2
  en pixels nets, et le second, mesuré, fait saccader (ci-dessous).
- **Une tour par coin, les crans gardés** : à chaque coin de l'enceinte, seule la tour de l'angle du milieu reste.
  C'est la finition du lot 5 (ci-dessous, « Ordre »), faite avant ce lot.
- **Toutes les tours rehaussées d'environ 2 cases** (« rehausser toutes les tours ») : le fût fait 4 cases
  (`TOWER_BODY_CELLS`, `art/pieces/marsh_ramparts.py:245`), le chemin de ronde 3 ; une porte au niveau du chemin de
  ronde (le héros fait plus d'une case et demie) mordait dans le toit. Les tours dépassent franchement du mur ; les
  mâchicoulis prennent place sous leur toit ou leur terrasse. Finition du lot 5, elle aussi.
- **Des créneaux** sur le mur (et des mâchicoulis sur les tours, lot 5) ; une muraille moins propre (lot 5).

## Buts

1. Le héros monte sur le mur par un escalier de pierre, marche sur le chemin de ronde, redescend par le même escalier
   ou par une tour.
2. Il est dessiné à sa hauteur, toujours entier : jamais recouvert par le dessus du mur qui le porte ; le parapet
   crénelé ne cache de lui que ce qui est derrière ce parapet.
3. Son ombre tombe sur le chemin de ronde ; la nuit, sa lanterne éclaire à sa hauteur.
4. Une tour s'ouvre : une salle ronde avec un escalier à vis, une porte sur la rue, une sortie sur le chemin de ronde.
5. La caméra recule quand il est en haut.
6. Le clic « y aller » vise le chemin de ronde quand on touche son image ; le trajet passe par l'escalier.

## Non-buts

- Meubler les tours (le lot suivant).
- Monter au sommet des tours (terrasses, poivrières).
- Toute l'enceinte praticable : d'abord un **tronçon témoin**, comme la porte témoin du lot 5 ; l'extension à toute
  l'enceinte vient après le verdict de Rodolphe (lot 6 bis).
- Quelque chose à faire là-haut (gardes, quêtes, pêche).
- Les portes de l'ouest, de l'est et du nord ne changent pas : Rodolphe les regarde d'abord en jouant.

## Anti-buts (ce qui ferait échouer le lot même si tout « marche »)

- Le héros qui disparaît sous le dessus du mur, ou dont les pieds dépassent par-dessus un parapet qui devrait les
  cacher.
- Descendre du mur ailleurs que par un escalier ou une porte (un pas dans le vide).
- Une caméra qui saute d'un coup, ou des pixels qui tremblent quand la vue défile.
- La Côte d'Opale qui bouge (rejeu `5135ec007ed9e0cb`, check_relief, walk_village).
- Une image calculée en plus de 2 ms en médiane (critère 3).

## Contraintes

- La charte (`art/charte.md`) : 32 points par case, lumière du nord-ouest, ombres violettes, jamais de noir ; le relief
  (normale, hauteur) accompagne chaque pièce ; 60 couleurs au moins par pièce.
- La géométrie du mur ne change pas (D25, D27) : 2 cases d'épaisseur, une face de 3 cases (`WALL_FACE_CELLS`), un
  dessus relevé de 3 (`WALL_HEIGHT`, `haut: 3`). Le dessus de la case (x, y) se dessine 3 cases plus haut à l'écran.
- Un fichier de code au plus 600 lignes ou 50 Ko (tests exclus). Mesuré le 20/12 : `art/maps/terrain.py` 580 lignes,
  `art/maps/generate.py` 526, `src/rendu/monde.js` 495, `src/app/main.js` 435, `art/pieces/marsh_ramparts.py` 437.
  Le neuf va dans des modules neufs (le générateur du chemin de ronde, les pièces de l'escalier, la salle de tour) ;
  un fichier qui passerait le seuil se découpe d'abord, dans un commit à part.
- Le moteur garde ses étages (`src/core/types.js`) : l'eau 1, le sol 3, l'escalier « libre » 0, le pont 15 ; le relief
  d'une case est `etage − 3` à partir de 4 (`src/rendu/monde.js:5`). Une case de la Côte d'Opale ne change pas de
  comportement.
- Le jeu est en pixels nets (`pixelNet: true`, `src/da/habillages.js`) : un point du dessin fait un nombre entier de
  pixels d'écran (3 sur l'iPad en paysage, 4 en portrait ; `mesurer`, `src/rendu/monde.js`).
- D26 (la percée) reste : une tour qui cache le héros en haut s'ouvre autour de lui.

## Les approches

| | Ce que c'est | Ce que ça coûte | Ce que ça perd |
|---|---|---|---|
| **A. Le héros monte vraiment** (retenue par Rodolphe) | Le dessus du mur devient un étage praticable ; le héros y est dessiné 3 cases plus haut. | Un lot entier : le moteur (déplacement, dessin, tri, ombre, clic, caméra), le générateur, les pièces. | Rien de ce qui existe. |
| B. Le chemin de ronde comme une maison | Monter l'escalier fait entrer dans une carte à part. | Presque rien au moteur. | En haut, on ne voit pas la ville vivre en dessous. |
| C. Des murs d'une case | Le dessus du mur au niveau du plateau de la Côte. | Rien au moteur. | La muraille devient une digue basse ; défait D25. |

## Ce qui est décidé du comment

### Ce que le moteur sait aujourd'hui (lu le 20/12)

- Le héros n'est jamais dessiné relevé selon son étage : son `haut` ne vient que du saut (`src/core/regles.js:299`).
  Le relief d'une case (`relief()`, `src/rendu/monde.js:5`) ne sert qu'aux arêtes d'ombre et aux berges
  (`src/rendu/pose.js:110-116`, `:292`) ; la lumière en relief (D11) lit le relief peint dans chaque pièce, jamais
  l'étage d'une case.
- Une image peut être dessinée relevée : les dessus de mur le sont (`haut: 3`, `src/tilesets/marsh.js`).
- Les décors et les personnages se dessinent dans un seul ordre, par `tri` (le y du pied par défaut,
  `src/rendu/monde.js:249-252`) ; les ombres portées sont posées avant tous les décors (`ombres(lO)`, `monde.js:396`).
  Le chemin de ronde du nord est un décor : son dessus est peint dans la colonne `marsh_curtain_inner_*` du rang 77.
- Passer d'un étage à un autre n'est permis que par une case « libre » (l'escalier) ou un pont
  (`etageIncompatible`, `src/core/regles.js:58`) ; un saut ne retombe que sur un étage compatible.
- Une porte (objet `porte` avec `vers`) fait passer d'un espace à un autre ; à l'arrivée, le héros prend l'étage de la
  case (`teleporter`, `src/core/regles.js:203`).
- Le clic « y aller » vise la case sous le doigt au ras du sol (`src/app/main.js:155`).

### Le chemin de ronde est un étage

Sur le tronçon, **un seul rang du mur devient praticable** : celui du côté de la ville (le rang 77 pour le mur du
nord), à l'**étage 6** (relief 3, cohérent avec `haut: 3`). Le héros marche au milieu du dessus, là où est peint le
chemin. Le rang du côté du fossé (76) garde ce qu'il est aujourd'hui (de l'eau sous l'image du mur,
`art/maps/ramparts.py:213-221`) : le calcul de l'eau près de la rive ne change pas. Mon choix.

Les règles d'étage existantes suffisent à interdire de descendre ailleurs : l'étage 6 est incompatible avec la rue
(étage 3), à pied comme en saut. Il reste compatible avec un escalier « libre » (0) et un pont (15) : un test vérifie
qu'aucune de ces cases ne touche le chemin de ronde hors des escaliers prévus. Les cases du mur hors du tronçon restent
bloquées. Les arêtes d'ombre du relief (`pose.js:110-116`) ne se posent pas au bord du chemin de ronde : le mur porte
déjà son ombre peinte (mon choix ; sinon une ombre de 1,65 à 2,15 cases au pied du seul tronçon).

### L'escalier a des marches

Un escalier de pierre contre la face du mur du nord vue de la ville, posé sur le talus d'herbe, le long du mur (d'est
en ouest). Il monte 3 cases de hauteur en marches de 0,75 case au plus : 3 cases d'escalier (0,75, 1,5, 2,25), puis
le chemin de ronde (3). Règle neuve : **une case peut déclarer sa hauteur** (`hauteur`, en cases) ; un pas entre deux
cases dont l'une déclare sa hauteur n'est permis que si les deux hauteurs diffèrent de 0,75 au plus (la hauteur d'une
case qui n'en déclare pas est son relief : 0 pour la rue, 3 pour le chemin de ronde). Ainsi le côté ouvert de
l'escalier ne laisse pas sauter dans la rue, et son pied y mène. Une case sans `hauteur` (la Côte, les escaliers
existants) garde la règle d'aujourd'hui.

### Le héros relevé

- **Une assise** : la hauteur du sol sous un personnage, en cases (la `hauteur` ou le relief de sa case), qui glisse
  d'une case à l'autre pendant le pas. Distincte du `haut` du saut, qui s'y ajoute. Le héros est dessiné relevé de son
  assise ; sa lanterne la nuit aussi ; la percée (D26) cherche son corps à cette hauteur.
- **Son ombre** : les ombres sont posées avant les décors, donc sous le dessus du mur qui le porte. L'ombre d'un
  personnage relevé se dessine avec lui, après le sol qui le porte : une étape d'ombre à part.
- **Le tri** : un personnage relevé se dessine juste après les pièces qui dessinent le sol où il se tient (la colonne
  du mur dont le dessus le porte a son pied 1 à 2 cases plus au sud que lui), et avant tout ce qui se tient devant lui
  à l'écran (le parapet du côté sud d'un mur, une tour plus au sud). Le mécanisme est laissé au constructeur. Il le
  prouve d'abord, par une capture, avant le reste du lot.
- **Son reflet** dans le fossé est coupé tant qu'il est relevé (mon choix). Sur le mur du nord, le fossé est derrière
  le mur et le reflet tomberait sur la ville. On le reprend à l'extension au mur du sud.
- **Le clic** cherche d'abord une surface relevée (chemin de ronde, marche) dont l'image est sous le doigt, puis le sol ;
  le trajet (`src/core/chemin.js`) suit les mêmes règles que le pas.

### Le parapet crénelé

Le bord du dessus du mur côté fossé devient un parapet crénelé (il remplace la couvertine), **une pièce à part** posée
sur toute l'enceinte, pas seulement sur le tronçon témoin (il s'arrête aux tours ; le dessus des portes garde le sien,
repris au lot 6 bis quand le chemin de ronde passera sur les portes) : c'est la finition des créneaux que Rodolphe demande, et une
pièce à part est ce qui permet au parapet du mur du sud de passer devant le héros. Côté ville, un muret bas (le
parados, D30, peint aujourd'hui dans le dessus par sa propre fonction) : on voit la ville par-dessus ; il deviendra lui
aussi une pièce à part. Sur le mur du nord, le parapet est derrière le héros.

### La tour ouverte

- Une salle ronde : un intérieur (`interieur: true`, comme ceux de la Côte, `src/biomes/opal_coast.js`), dont les murs
  suivent le cercle de la tour : brique, sol de dalles, un escalier à vis, une fenêtre de tir. Les pièces neuves
  vont dans un module à elles.
- Une porte au pied de la tour, sur sa face sud, côté ville, mène dans la salle. L'escalier à vis porte une `porte`
  vers la case du chemin de ronde contre la tour (étage 6) ; sur le chemin de ronde, une porte dans la tour (rehaussée
  au lot 5) ramène à la salle, au pied de l'escalier. Le mur arrive au milieu de la tour : cette porte se dessine dans
  le quart du cylindre que l'on voit, du côté d'où vient le chemin de ronde (sud-ouest pour une tour à l'est du
  tronçon), vue en biais. Mon choix : une salle par tour plutôt que deux (une salle basse et une
  salle haute) : l'intérieur est plat, l'escalier à vis suffit à dire qu'on monte.

### Le tronçon témoin

Le mur du nord (rangs 76-77), de son angle ouest (en x 73, un angle sans tour après la finition du lot 5 : la tour du
coin nord-ouest est celle de l'angle du milieu, en (69,5 ; 80,5)) à la tour ouest de la porte du nord :
le mur le plus long dont on voit la face côté ville (les murs nord des redans, rangs 80-81 et 87-88, en montrent une
aussi, plus courte), donc l'escalier contre elle. Un escalier, le chemin de ronde
jusqu'à la tour de la porte, cette tour ouverte. Mon choix ; Rodolphe peut en préférer un autre.

### La caméra

Quand l'assise du héros dépasse 0, l'échelle des pixels nets descend d'un cran entier (`ech − 1`, jamais sous 1) ;
elle remonte quand il redescend. Un cran dans les deux sens de l'iPad : en paysage 3 → 2 (moitié de ville en plus de
chaque côté), en portrait 4 → 3 (un tiers) — mon choix, c'est ce que « un cran » veut dire. La transition glisse en
douceur (environ une demi-seconde ; Rodolphe : « smooth transition dézoom »), par des échelles intermédiaires où les
points font 2 ou 3 pixels mêlés, et se pose sur l'échelle entière : au repos, l'image est toujours nette. Les images de
calcul se taillent pour la vue la plus large ; le clic et la mini-carte lisent la vue courante (`rendu.vue`). Le second cran (`ech − 2`) est
pour le sommet des tours, hors de ce lot.

Mesuré le 20/12 (essai jetable, échelle forcée dans `mesurer`, annulé ; iPad paysage 1180 × 820, dpr 2 ; calcul d'une
image, script seul, 300 images en marchant dans la ville près du mur du nord) :

| Échelle | Cases à l'écran | Médiane | Pire 5 % |
|---|---|---|---|
| 3 px par point (aujourd'hui) | 23,0 × 16,0 | 0,5 ms | 1,0 ms |
| 2 px (un cran, ce lot) | 34,6 × 24,0 | 0,5 ms | 2,2 ms |
| 1 px (deux crans, plus tard) | 69,1 × 48,0 | 2,4 ms | 14,5 ms |

Le second cran demande d'alléger le dessin du lointain avant d'être pris. Le critère reste la médiane sous 2 ms,
mesurée par `walk_marsh` en haut du mur (la médiane de `walk_marsh` dans le marais est de 1,4 ms : le parcours compte).

## Ce qui est laissé au constructeur

La place exacte de l'escalier sur le tronçon, ses dessins, le mécanisme du tri et de l'assise, le découpage des
modules, la forme de la salle sur la grille de l'intérieur, la durée de la transition de la caméra.

## Ordre

1. **La finition du lot 5, d'abord** (elle ne dépend pas de ce lot) : une tour par coin (la tour gardée prend le dessin
   de la tour d'angle, terrasse et drapeau, rayon 3,2 — mon choix) et les angles saillants de mur sans tour, toutes les
   tours rehaussées d'environ 2 cases avec leurs mâchicoulis, le pied du mur sali dans l'eau, plus de lierre, des
   fissures, le pavé herbu sur deux rangs en dégradé. Le tronçon témoin se construit sur l'enceinte simplifiée.
2. **Le lot 6, tracer d'abord** : le héros relevé et trié juste sur une case de chemin de ronde, prouvé par capture ;
   puis l'escalier et la règle des marches ; le parapet crénelé ; la tour ouverte ; la caméra ; la réception sur
   l'iPad (le héros sur l'escalier, sur le chemin de ronde de jour et de nuit, devant la tour, dans la salle, la vue
   reculée).
3. **Le lot 6 bis**, après le verdict : toute l'enceinte praticable (les murs du sud, de l'ouest, de l'est, le dessus
   des portes, les autres tours, le reflet du héros relevé).
4. **Le lot 7** : les décors et objets des tours.

## Ce qui rendrait cette conception fausse

- Le relecteur neuf (20/12) n'a pas trouvé d'autre affirmation fausse sur le code ; il a vérifié les longueurs de
  fichiers, `regles.js:58`, `:204`, `:299`, le clic, `haut: 3`, les rangs 76-77 et l'angle en x 73.
- Le tri : si un personnage relevé ne peut pas être dessiné après le dessus du mur sans passer devant une tour qui
  devrait le cacher, il faut un tri par couches, pas un réglage. Vu à la première capture.
- La règle des marches : si une case déclarant sa hauteur change un seul relevé du rejeu de la Côte, la règle est trop
  large.
- Le recul : si l'image passe 2 ms en médiane sur le chemin de ronde à 2 px par point (mesuré 0,5 ms en ville), ou si la
  transition par échelles intermédiaires fait trembler les pixels au point qu'on la voie.
