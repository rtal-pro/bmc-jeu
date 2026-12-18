# Le marais, lot 5 : les remparts et la ville pavée — plan d'exécution

> Exécution : superpowers:executing-plans, par moi-même, sans git. Journal : `.superpowers/marais/progress.md`
> (tâches 30 et suivantes, à la suite du lot 4 bis). Un relecteur neuf à la fin du lot.

**But.** Les murs de craie provisoires deviennent une enceinte de brique : des courtines qui sortent de l'eau des
fossés, des tours rondes, quatre portes dessinées d'une pièce et leurs ponts. D'abord le **front sud et la porte du
Marais**, la porte témoin (D25) ; Rodolphe fixe la finition ; puis toute l'enceinte.

**Cahier.** `docs/conception/2026-12-18-marais-audomarois.md` : « Ce que contient la carte » (la ville fortifiée),
« Les nouveaux jeux de tuiles » (le pavage, les remparts, les ponts), lot 5. Décisions : D15, D19, D22, D23 (un seul
pavé), D25 (les remparts sont des pièces hautes).

## Contraintes de tout le lot

- La charte (`art/charte.md`) : 32 points par case, lumière du nord-ouest, ombres violettes, lumières jaunes,
  jamais de noir ; le relief (normale, hauteur) accompagne chaque pièce.
- Les matières du cahier : courtines en brique jaune-beige, cordon et chaînes d'angle de pierre claire, tours en
  brique orangé-rose à cordon de briques en saillie ; lierre, mousse, coulures, briques de réparation.
- Les six règles de jouabilité passent ; rien de praticable ne se cache derrière un rempart, sauf le passage d'une
  porte (D25).
- La Côte d'Opale ne bouge pas : rejeu `5135ec007ed9e0cb`, check_relief, walk_village verts.
- Un fichier de code au plus 600 lignes ou 50 Ko : les pièces vont dans `art/pieces/marsh_ramparts.py` (courtines,
  tours) et `art/pieces/marsh_gates.py` (portes, ponts) ; le générateur dans `art/maps/ramparts.py`.
- Une image se calcule en moins de 2 ms en médiane (critère 3).

## Ce que les tests ne couvrent pas et qu'il faut regarder

1. Que la brique se lise brique à la taille de l'iPad (3 pixels d'écran par point), sans moirer.
2. Le raccord d'une colonne à l'autre sur toute la longueur d'un mur : aucune ligne verticale qui se répète.
3. Le reflet du mur et des tours dans le fossé, de jour et de nuit.
4. Le héros sous l'arche : sa tête passe sous la voûte, ses pieds restent visibles.
5. Les tours hautes au bord de l'écran : elles ne doivent pas apparaître d'un coup (fenêtre des décors).

## Tâche 30 — Les pièces du front sud

- `art/kit/charter.py` : deux rampes, `brick_yellow` (courtine) et `brick_rose` (tours).
- `art/pieces/marsh_ramparts.py` : la colonne de courtine `marsh_curtain_<g><d>_<n>` (g, d : la matière du joint
  ouest et du joint est, 0 ou 1 ; n : le tirage), 1 × 5 cases, pied au bas de l'image ; 4 couples × 4 tirages.
  Les tours `marsh_tower_corner` (rayon 3,2) et `marsh_tower_gate` (rayon 2,6, toit en poivrière d'ardoise).
- `art/pieces/marsh_gates.py` : la porte du Marais `marsh_gate_south` (brique, arche de pierre sur 4 cases,
  pignon à gradins, armoiries, deux lanternes) ; le pont de pierre des portes `marsh_stone_bridge` et son parapet.
- Tests (`art/test_build.py`) : RED d'abord — les pièces existent à leur taille ; deux colonnes qui partagent un
  joint se raccordent (l'écart au joint n'est pas plus fort qu'entre deux rangs de points du milieu d'une colonne),
  vérifié par mutation (une teinte de brique qui ne dépend plus du joint doit échouer).

## Tâche 31 — Le générateur habille le front sud

- `art/maps/ramparts.py` : les colonnes sur le rang sud du mur sud, hors des tours et de la porte, une matière par
  joint ; les tours et la porte du sud en décor sur la case de leur pied ; le pont de pierre ; les dalles sous l'arche
  (`marsh_slabs`, le seuil, D23 le permet) ; les cases cachées derrière l'image bloquées, sauf le passage.
- `src/tilesets/marsh.js` : un motif par couple de joints (ses tirages en `dessins`), les tours, la porte, le pont.
- Tests (`art/maps/test_generate.py`), RED d'abord : `test_south_front_is_dressed` (chaque case du rang sud porte
  sa colonne ; deux colonnes voisines ont la même matière à leur joint) ; `test_nothing_walkable_hides_behind_ramparts`
  (aucune case praticable sous l'image d'un rempart qui passe devant elle, hors du passage d'une porte) ;
  `test_gate_passage_walks_through` (on traverse la porte du sud à pied, du pont à la place).

## Tâche 32 — Le moteur montre les décors hauts

- `src/rendu/monde.js` : la fenêtre des décors s'étend de la hauteur du plus haut décor (`TALLEST_SPRITE_CELLS`),
  en bas pour l'image, en haut pour le reflet ; mesuré par le calcul d'une image.
- `outils/check_ramparts.js` : le héros passe la porte du sud (il est dessiné sous l'arche, puis devant elle) ;
  captures du front sud de jour et de nuit.

## Tâche 33 — La porte témoin chez Rodolphe

- Captures à la taille de l'iPad : le front sud vu du fossé, la rue de la porte à la place, le héros sous l'arche,
  la nuit. Une page iPad (skill voir-sur-ipad), mesures (`docs/MESURES.md`), journal.
- En attendant son verdict : ce qui ne dépend pas de la finition (tâche 34).

## Après la réception de la porte témoin

- Tâche 34 — Les murs de l'ouest et de l'est (le dessus et le chemin de ronde), les redans et leurs angles rentrants,
  toutes les tours : la mécanique, dessinée avec la finition reçue.
- Tâche 35 — Les trois autres portes (la Côte, l'eau, les potagers) et leurs ponts.
- Tâche 36 — La ville pavée : les raccords rue → pied de mur, les seuils de pierre, l'herbe dans les joints près des
  murs ; la seconde réception (l'enceinte entière).

## Tâche 34 — conception (écrite en attendant le verdict, 18/12)

Le mur est un relief : chaque case de mur (hors tours) porte un dessus à 3 cases de haut (`WALL_FACE_CELLS`) ; une
case de mur dont la voisine du sud n'est pas du mur montre sa face sud, de 3 cases. La vue de trois quarts ne montre
rien d'autre : une face tournée vers l'est ou l'ouest a une largeur nulle à l'écran. D'où trois cas, et eux seuls :

1. **Mur du sud** (le dehors au sud) : la colonne de courtine du front sud, telle quelle (pied mouillé, dessus avec
   la lèvre d'herbe au nord, la pierre de couronnement au-dessus de la face).
2. **Mur du nord** (le dehors au nord) : on voit sa face intérieure, côté ville. Une colonne « du dedans »
   `marsh_curtain_inner_<g><d>_<n>` : la même brique, son pied sur le pavé (un socle de pierre sec, sans algues),
   son dessus inversé (la pierre de couronnement et le parapet au nord, la lèvre d'herbe au-dessus de la face).
   L'image couvre 3 rangs au nord du mur : des fossés, rien de praticable (sinon bloqué, la règle de D25).
3. **Murs de l'ouest et de l'est** : le dessus seul, deux demi-chemins par rang (`marsh_wall_top_outer`, avec la
   pierre et le parapet côté fossé ; `marsh_wall_top_inner`, avec la lèvre d'herbe côté ville), relevés de 3 cases :
   un motif porte `haut: 3` et la pose le passe au décor (une ligne dans pose.js ; l'ombre portée et le reflet le
   suivent déjà, la percée et les grands décors aussi).

Les coins : un angle saillant est sous sa tour ; un angle rentrant (le pied d'un redan) prend le dessus d'un mur
qui tourne (`marsh_wall_top_corner_<sens>`, 4 sens) et, s'il donne au sud sur la ville ou le fossé, sa face. Les
joints de brique d'une face à l'autre suivent la règle du front sud (une matière par joint, tirée par le
générateur). Tests, RED d'abord : chaque case de mur hors tours porte exactement un dessin de dessus ou de colonne ;
une face n'existe que là où la case du sud n'est pas du mur ; rien de praticable sous une image (le test existant,
étendu à toute l'enceinte) ; on fait le tour de la ville au pied intérieur des murs sans être caché.

## Tâche 34 — réalisé (18/12, la mécanique ; la finition suit le verdict de la porte témoin)

La règle tient en D27. Écarts à la conception ci-dessus :

- Les dessus se nomment par leurs bords ouverts sur le fossé ou la ville (`moat_w`, `town_ne`, `moat_corner_sw`…) :
  9 motifs tirés de 5 dessins, les dessus de l'est en miroir. Ils se peignent par la distance au fossé et à la ville
  (art/pieces/marsh_walls.py `wall_top`), pas en deux demi-chemins.
- Les coudes des redans, que la conception ne voyait pas : au nord, le mur de l'ouest ou de l'est tombe sur la face
  d'un mur du nord. Sans coude, la couvertine du fossé barrait le chemin de ronde (7 colonnes visibles). Quatre
  colonnes de coude, aux joints de matière 0.
- Une tour d'angle ou de redan est portée par la case au nord de son pied : sur 4 tours du nord, la case du pied
  perdait son dessus de mur, et le corps de la tour se voyait par ce trou.
- Les tours des portes du nord, de l'ouest et de l'est attendent la tâche 35 : la tour sud d'une porte de l'ouest ou
  de l'est se tient devant son passage. Le mur s'arrête à leur disque (le sol « rempart » s'y voit encore, une falaise
  de craie).
- Les nénuphars évitent l'emprise de l'enceinte. La couche des décors passe à 62 caractères.

Contrôles : 66 tests du générateur, ceux des pièces et du kit ; check_ramparts (étape 5 : dessus relevés et retournés,
colonnes du dedans, 8 tours d'angle, 4 de redan) ; captures du coude d'un redan, du mur du nord, de l'angle sud-ouest.

## Tâche 35 — conception (écrite en attendant le verdict, 18/12)

Les trois portes qui restent, relues sur le plan : celle de l'ouest (65,5 ; 98,5) et celle de l'est (133,5 ; 101,5),
dans un mur qui court du nord au sud ; celle du nord (104,5 ; 76,5), dans le mur du nord. Chacune a ses deux tours de
2,6 (terrain.build_enclosure), qui attendent : le mur s'arrête à leur disque, le sol « rempart » s'y voit.

1. **Les huit tours de porte sont posées**, et le mur sous leur disque est habillé par la règle de D27 (dessus,
   colonnes, coudes) : la bande du chemin de ronde continue d'une tour à l'autre.
2. **Portes de l'ouest et de l'est** : le passage court d'est en ouest, sa voûte n'a pas de face tournée vers le sud.
   Vue de trois quarts, la porte est deux tours l'une derrière l'autre ; la tour du sud, dessinée devant, couvre le
   passage (5,2 cases de large pour 2 de passage) : le héros y passe dans la fenêtre de D26. Leurs pieds tombent à
   une fraction de case différente de ceux du front sud : deux motifs, la tour au nord et la tour au sud du passage.
3. **Porte du nord, vue de la ville** : entre ses deux tours, il reste les 2 cases du passage. Une pièce neuve,
   l'arche du dedans (`marsh_gate_north`, 2 cases de large, 5 de haut comme une colonne) : la face d'un mur du nord,
   au pied sec, percée d'une arche sombre, son dessus continue le chemin de ronde ; percée (D26). Le passage garde le
   pavé de la ville, assombri par l'ombre de sa voûte.
4. **Ponts** : celui de la porte du nord traverse le fossé du nord au sud, comme celui du sud : le pont de pierre du
   front sud, tel quel. Ceux de l'ouest et de l'est le traversent d'est en ouest : un pont de pierre vu de côté
   demande ses propres pièces (le parapet du sud de face, ses arches) ; en attendant, le pont de bois reste.

Tests, RED d'abord : les 8 tours de porte posées, chacune à son pied ; plus aucune case de mur nue hors de sous une
tour qui la cache (`waiting` disparaît des tests) ; la porte du nord et son pont posés ; on traverse chaque porte à pied
(un chemin du pont à la ville par le passage) ; rien de praticable caché, hors des rues des portes ; la percée
s'ouvre dans la porte de l'ouest. Captures : chaque porte vue du dehors et de la ville.

## Tâche 35 — réalisé (18/12)

Conforme à la conception ci-dessus, avec ces écarts (D28) :

- Le passage de chaque porte est devenu un rectangle entier (terrain.build_enclosure) : à l'ouest et à l'est, une
  colonne de mur se dressait dans le passage. La carte change de deux cases.
- Les tours d'une porte de l'ouest ou de l'est sont portées par la case au nord de leur pied (leur pied tombe sur le
  mur), et le rang au nord de leur passage reste nu sous la tour du nord : une colonne y aurait été dessinée devant
  elle. Deux motifs neufs, `marsh_tower_gate_n` et `marsh_tower_gate_s`.
- Le pont de pierre du nord se pose sur les rangs de planches qui ont l'eau du fossé d'un côté au moins : le morceau
  de planches entier courait sur le ponton et un canal ; « des deux côtés » ôtait au pont du sud son dernier rang.
- Le pied des tours dans la ville est pavé et bloqué (76 cases de sol des remparts, dont la falaise de craie se voyait
  au pied des tours du nord) : vu sur les captures.
- La rue de la porte du sud est ramenée aux 8 rangs que cache sa porte (elle exemptait toute la colonne jusqu'au nord
  de la carte, et aurait laissé marcher caché derrière les tours de la porte du nord).

Contrôles : test_generate 72/72 (6 tests neufs : tours de porte, traversée des quatre portes, pont du nord, passages,
porte du nord posée, pas de sol de rempart dans la ville) ; test_build (la porte du nord, prouvé par deux mutations) ;
check_ramparts, étape 6 (8 tours de porte et la porte du nord posées, les trois traversées à pied, la fenêtre dans
chacune) ; captures des trois portes, du dehors, de la ville et dans la fenêtre.

Reste pour la finition : le chemin de ronde qui court sur le bas d'une tour (vrai en projection, étrange à l'œil) ;
une bande d'eau plus claire à l'est du pont du nord (cause non cherchée) ; le pont de bois des portes de l'ouest et
de l'est ; l'arche du nord, sa clé et ses claveaux, selon le verdict.

## Tâche 36 — conception (écrite en attendant le verdict, 18/12)

Ce qui reste de la ville pavée, dans le cadre de D23 (un seul pavé : `marsh_yard`), sans toucher à la finition des
remparts que Rodolphe juge sur la porte témoin.

1. **La seconde réception, d'abord** : une page iPad de l'enceinte entière (les quatre portes, du dehors et de la
   ville, un angle de redan, le mur du nord, la fenêtre), envoyée avec la question encore ouverte : le verdict sur la
   porte témoin. La finition de toute l'enceinte le suit.
2. **Les seuils de pierre devant les portes des maisons** : déjà là, chaque maison peint le sien sous sa porte
   (art/kit/house_parts.py, `door` : une marche de pierre de 27 × 5 points). Rien à faire.
3. **L'herbe dans les joints près des murs** : une humeur du pavé (`marsh_yard_weedy`, le peintre du pavé avec plus de
   mousse et des touffes dans les joints), posée non par plaques au hasard mais sur le pavé à 2 cases au plus du talus,
   d'un mur ou d'un pied de tour ; hors des rues des portes et de la place.

Tests, RED d'abord : l'herbe des joints borde le talus et les murs (toute case de pavé qui les touche, hors des rues des
portes), jamais au milieu d'une rue ni sur la place ; le pavé herbu a les mêmes pierres que le pavé et plus de vert
dans ses joints, sans devenir une prairie. Capture : une rue au pied du mur.

## Tâche 36 — réalisé (18/12, la mécanique ; la seconde réception suit)

- Les seuils : déjà peints par chaque maison sous sa porte.
- L'herbe dans les joints : le pavé herbu (`marsh_weedy_yard`), humeur du pavé de la ville, mêmes pierres, une mousse
  grise mince dans les joints (art/pieces/marsh_paving.py) ; ses touffes (`marsh_joint_grass_a`, `_b`) semées par le
  moteur, 4 cases sur 10 (src/tilesets/marsh.js). Posé sur les 148 cases de pavé qui touchent le talus ou le mur, hors
  des parvis des portes et de la place (art/maps/soils.py).
- Écarté sur mesure : un vert vif, des plaques épaisses, des brins ou des touffes peints dans le carreau. Ils revenaient
  au même endroit de chaque case et dessinaient la grille (contraste répété de 14 à 19 pour un plafond de 12) ; la mousse
  grise retenue est à 10,0, le pavé seul à 10,2.
- Contrôles : test_build (le pavé herbu, ses touffes), test_generate 73/73 (l'herbe borde les murs), check_paving (le
  sol posé, 43 touffes pour 108 cases libres, dessinées) ; capture `pave-herbe`.
- Pour la finition : la bande herbue n'a qu'un rang, sans dégradé vers le pavé net ; les touffes sont petites.
