# Le marais, lots 0 et 1 : plan d'exécution

> Exécution : superpowers:executing-plans, par moi-même, sans git (le dossier n'en est pas un : pas de commit, une
> copie de `src/` avant le lot 0 dans le dossier temporaire du travail). Journal : `.superpowers/marais/progress.md`.

**But.** Le moteur tient une carte de 200 × 200 (lot 0), et le plan de masse du marais se joue, habillé des tuiles de
la Côte d'Opale (lot 1).

**Architecture.** Le sol se range par carrés de 16 × 16 cases et se dessine couche par couche, carrés visibles
seulement ; les décors se lisent par fenêtre. Une mini-carte et un compteur d'images s'ajoutent. Le plan de masse et
son générateur sont en Python, à côté de la fabrique des pièces ; la carte fine entre dans la page en bloc de données.

**Outils.** JavaScript sans module (assemblé par `outils/assembler.py`), WebGL2 ; Python 3 + numpy + Pillow ;
Playwright pour les contrôles de page.

**Cahier.** `docs/conception/2026-12-18-marais-audomarois.md`. Décision : D19.

## Contraintes de tout le chantier

- Aucun fichier de code au-delà de 600 lignes ou 50 Ko (la carte fine est une donnée).
- Noms du code en anglais (D7) ; commentaires et textes du joueur en français.
- Le moteur ne nomme aucun biome (D17).
- La Côte d'Opale ne bouge pas : rejeu `5135ec007ed9e0cb`, relief à 0 point d'écart sur ses 4 scènes, promenade
  22 étapes sur 22.
- La page ne défile pas à 1 180 × 820 ni à 820 × 1 180 ; 0 erreur dans la console.

## Ce que les tests ne couvrent pas et qu'il faut regarder à la relecture

1. Un toucher sur la carte de 200 × 200 : le calcul du trajet parcourt toute la carte (`explorer`) ; il ne doit pas
   figer l'image plus d'une image sur le PC.
2. Le héros au bord de la carte : la mini-carte et la caméra bornée ne doivent pas montrer de vide.
3. Un intérieur (Côte d'Opale) : la mini-carte se cache, le sol rangé par carrés dessine encore la pièce entière.
4. Le passage d'un biome à l'autre par l'Atelier, deux fois de suite : la carte se reconstruit sans fuite d'images.
5. Une carte générée sans le fichier `art/out/maps/marsh.json` : l'assemblage s'arrête avec un message, la page
   ne part pas sans marais.

---

## Lot 0

### Tâche 1 : le sol par carrés, les décors par fenêtre

**Fichiers.** Créer `src/rendu/carres.js` (dans `src/ordre.json`, après `rendu/gl.js`). Modifier `src/rendu/pose.js`
(poser les couches), `src/rendu/monde.js` (dessiner les carrés visibles, lire les décors par fenêtre).

**Interfaces.**
- `class ChunkedLot extends Lot` : `layer()` ouvre une couche ; `quad(...)` comme `Lot.quad`, rangé dans le carré
  de 16 × 16 cases qui contient le centre du carreau ; `seal()` trie les sommets par (couche, rangée de carrés,
  colonne) sans changer l'ordre d'une même case ; `drawVisible(x0, y0, x1, y1)` dessine, couche par couche, les
  plages des carrés qui touchent le rectangle (marge de 2 cases). Une plage par couche et par rangée.
- `windowByY(sortedItems, key, y0, y1)` : les bornes d'un tableau trié sur `key` (recherche dichotomique).
- `monde.js` garde ses conditions de tri à l'identique : seuls les éléments examinés changent, pas ceux retenus.

**Contrôle.** `check_relief.js` : 4 scènes à 0 point d'écart ; `replay.mjs` : empreinte inchangée ; une mesure :
sommets du sol dessinés par image sur la carte d'essai de 200 × 200, avant et après.

### Tâche 2 : le compteur d'images dans l'Atelier

**Fichiers.** `src/page/pied.html` ou `tete.html` (la section de l'Atelier), `src/app/main.js`, un nouveau
`src/app/mesure.js` si `main.js` passe 400 lignes.

**Ce qu'il montre.** Images par seconde sur la dernière seconde ; un bouton « Mesurer une minute » qui relève chaque
seconde pendant 60 s, puis affiche la moyenne, la pire seconde et le nombre de secondes sous 30. Seuil du cahier :
55 en moyenne, aucune seconde sous 30. `?mesure=5` raccourcit la mesure pour les contrôles.

**Contrôle.** Un contrôle de page lance la mesure raccourcie et lit trois nombres.

### Tâche 3 : la mini-carte

**Fichiers.** Créer `src/app/minimap.js` (dans `src/ordre.json`, avant `app/main.js`), son style dans `tete.html`,
son élément dans `pied.html` ; l'appeler depuis `main.js`.

**Interfaces.** `class Minimap` : `build(space, habillage)` calcule une image d'une case par point ; la couleur
d'une case est la moyenne des points de la pièce posée (sol peint, décor dessiné, bâtiment), lue une fois dans la
planche ; l'eau prend la couleur de son biome. `draw(heroX, heroY, time)` : le héros en point qui clignote ; les
objets `{ genre: "lieu", nom }` en repères. Un toucher l'agrandit en plein écran avec les noms des lieux ; un
second la referme. Cachée dans un intérieur.
- Place : en bas à droite, 160 points de côté ; sur écran tactile, au-dessus des boutons d'action.

**Contrôle.** Visible dehors, cachée dans l'épicerie ; le point du héros au bon endroit ; agrandie puis refermée ;
0 défilement, 0 erreur, aux deux tailles de l'iPad.

### Tâche 4 : aller d'un biome à l'autre depuis l'Atelier

**Fichiers.** `src/app/main.js`, la section de l'Atelier.

**Ce qu'il fait.** Un bouton par biome qui a un départ : « Aller au marais », « Aller à la Côte d'Opale ». Le héros
y est posé au départ de sa première carte, la carte se reconstruit, la mini-carte aussi.

**Contrôle.** Aller et retour, deux fois : 0 erreur, position lue dans l'Atelier.

## Lot 1

### Tâche 5 : le plan de masse et le générateur

**Fichiers.** Créer `art/maps/marsh_plan.py` (le plan), `art/maps/generate.py` (le générateur, découpé s'il
dépasse 600 lignes), `art/maps/test_generate.py`.

**Le plan.**
- `COARSE` : 50 chaînes de 50 lettres. `~` eau libre, `#` eau profonde, `r` roselière, `m` prairie humide,
  `g` gadoue, `b` bois, `p` potager, `f` îlot fleuri, `v` ville. Transcrit une fois de l'esquisse du 18/12, retouché
  ensuite à la main.
- Les canaux et les chemins sont des tracés (points de passage, largeur, genre « terre » ou « ponton ») : un canal de
  5 cases dessiné en lettres de 4 cases ferait un escalier.
- L'enceinte (`WALL_RECTS`, en redans), les 8 bâtiments, la fontaine, les lieux, les coins, les constructions, les
  cibles des pontons de pêche, le départ.

**Le générateur.**
- Les bords des zones se découpent par un bruit qui déforme la lecture de la grille grossière (jamais d'escalier de
  4 cases), des touffes de roseaux et de prairie s'ouvrent dans l'eau.
- Les chemins, les pontons, les potagers, l'enceinte et ses portes, les pontons de pêche, les passerelles des îlots
  secrets : les règles de l'esquisse.
- La traduction dans la grammaire du jeu (D1) : grille de lettres, légende, objets (bâtiments, panneaux, lieux,
  départ, barques), zones (le courant des canaux).
- Sortie : `art/out/maps/marsh.json`, `marsh.png` (l'image du plan, 5 points par case), `marsh-stats.json`.

**Tests** (`test_generate.py`), chacun nommé d'après sa règle :
- `test_same_plan_same_map` : deux générations, même JSON octet pour octet.
- `test_every_walkable_cell_is_reached` : 100 % des cases praticables atteintes depuis le départ (4 voisins, les
  pontons et les ponts compris).
- `test_landmarks_are_reached` : les 8 bâtiments (leur seuil), les 3 lieux, les 4 coins, les potagers, les
  constructions, les îlots secrets, les portes et la sortie ouest.
- `test_main_paths_are_two_wide`, `test_paths_are_not_stairs` (pente sous 30° sur au moins 95 % de la longueur),
  `test_no_absurd_detour` (≤ 1,6 fois la distance à vol d'oiseau, place → chaque lieu).
- `test_nothing_tall_on_a_path`, `test_water_is_below_land` (eau à l'étage 1, terre plus haut).
- `test_shares` : eau 30 à 40 %, roselières 15 à 25 %, prairie 12 à 25 %.

### Tâche 6 : le marais dans la page

**Fichiers.** `outils/assembler.py` (bloc `map-data`, arrêt si la carte manque), `src/biomes/registre.js`
(`MAP_DATA`, une carte sans grille n'est pas enregistrée), créer `src/biomes/marsh.js` (réglages : nom, eau, fond,
pourtour) et `src/tilesets/marsh.js` (les décors provisoires du lot 1 : la roselière qui bloque) ;
`src/biomes/opal_coast.js` perd `depart` ; `outils/replay.mjs` ne joue que les cartes de la côte et relit le marais
au vérificateur ; `README.md`.

**Habillage provisoire.** Eau et eau profonde du moteur ; prairie, bois, chemins, pavés, falaise de craie pour les
remparts, sable pour la gadoue, maisons de la côte pour les 8 bâtiments et les constructions, un panneau devant
chacun qui le nomme.

**Contrôle.** Le vérificateur accepte la carte du marais ; le rejeu garde l'empreinte de la côte ; la page démarre
dans le marais, devant la maison de Quinquin.

### Tâche 7 : réception du lot 1

- Un contrôle de page `outils/walk_marsh.js` : le départ, puis un trajet par toucher vers chaque lieu (le calcul de
  chemin du moteur, `viser`), des captures aux deux tailles.
- La mesure : préparation de la carte, calcul d'une image (médiane, pire 5 %), sommets dessinés ; notée dans
  `docs/MESURES.md`.
- Tous les contrôles de la côte (pièces, relief, promenade, catalogue).
- Une relecture unique de tout le lot 0 et 1 par un relecteur neuf.
- Envoi sur l'iPad : d'abord l'image du plan, puis la page du jeu.
