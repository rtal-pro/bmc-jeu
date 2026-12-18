# Le marais, lot 2 : les sols peints — plan d'exécution

> Exécution : superpowers:executing-plans, par moi-même, sans git. Journal : `.superpowers/marais/progress.md`
> (tâches 8 à 11, à la suite des lots 0 et 1). Un relecteur neuf à la fin du lot.

**But.** Les 20 sols du tableau « La variété des surfaces planes » du cahier, chacun avec ses carreaux de bord et ses
carreaux pleins, jamais deux carreaux pleins pareils côte à côte ; posés sur la carte par le générateur, avec des
humeurs à grande échelle ; une zone témoin envoyée d'abord ; le catalogue « Marais » dans l'Atelier.

**Cahier.** `docs/conception/2026-12-18-marais-audomarois.md` (« Les nouveaux jeux de tuiles », « La variété des
surfaces planes », lot 2). Décisions : D15 (sols peints), D18 (catalogue), D19 (plan de masse), D20 (ce lot).

## Contraintes de tout le lot

- Charte (`art/charte.md`) : 32 points par case, lumière du nord-ouest, au moins 60 couleurs par carreau plein.
- Aucun fichier de code au-delà de 600 lignes ou 50 Ko ; noms du code en anglais (D7).
- Le moteur ne nomme aucun biome (D17) ; la Côte d'Opale ne bouge pas : rejeu `5135ec007ed9e0cb`, ses sols gardent
  leurs carreaux, ses contrôles restent verts.
- Dessin original, par le code ; Sea of Stars ne sert que de référence de technique et de couleurs.

## Ce que les tests ne couvrent pas et qu'il faut regarder à la relecture

1. La grille : sur une grande prairie, l'œil devine-t-il encore la case (un motif qui revient, une ligne) ?
2. Le raccord entre deux humeurs d'un même sol (prairie humide → fleurie) : une transition, pas une marche.
3. Le poids de la page et son temps de chargement sur l'iPad (mesurés, budget fixé après la mesure).
4. Les sols à bande étroite (berge, talus) : leur dessin tient-il sur un ruban d'une ou deux cases ?
5. Les bords d'un sol sur l'eau : la berge recouvre-t-elle bien la rive dessinée par le moteur ?

## Tâche 8 — Les carreaux pleins à parité (D20), dans le kit et le moteur

- `art/piece_index.py` : un sol à parité (`{"coins": true, "parite": true}`) a 14 carreaux de bord et 32 pleins,
  `15_<k>_<p>` (k : matières des coins, 0 à 15 ; p : parité de la case, 0 ou 1). Même règle dans `src/da/pieces.js`.
- `art/kit/terrain.py` : `terrain_pieces(name, draw_tile, corners=True, details=…)` ; un plein à parité est le plein à
  coins, puis `details(canvas, labels, parity)` qui ne peint qu'au cœur du carreau (à 3 points des bords au moins).
- `src/rendu/pose.js` : le plein d'un sol à parité est `15_<k>_<(x + y) & 1>` ; une fonction pure le choisit.
- Tests : `test_parity_tiles_share_their_edges` (les deux parités d'un plein ont le même cadre de 3 points : couleur,
  relief) ; le test des bords qui se raccordent lit la liste des sols dans l'index (plus de liste à la main) ;
  `walk_marsh` vérifie sur toute la carte qu'aucun carreau plein n'a un voisin (nord, sud, est, ouest) identique.

## Tâche 9 — Les sols de la zone témoin, posés sur la carte

- Sept sols, `art/pieces/marsh_*.py` : prairie humide (`marsh_meadow`), chemin de terre (`marsh_path`), gadoue
  mouillée (`marsh_mud`), berge (`marsh_bank`), pavés de grès des rues (`marsh_street`), pavés de la place
  (`marsh_square`), gros pavés des cours (`marsh_yard`). Rampes nouvelles dans `art/kit/charter.py`.
- `src/tilesets/marsh.js` : les sols dans l'ordre de recouvrement ; `generate.py` les pose (la légende change de sols ;
  la berge est la terre au bord de l'eau ; dans l'enceinte : la place, les rues des portes à la place, les cours).
- `walk_marsh` capture la zone témoin (la place, la rue du sud, la porte, le chemin, la prairie, la berge).
- Envoi de la capture sur l'iPad ; la suite ne l'attend pas (full autonomie), elle reprend sa finition.

## Tâche 10 — Les treize autres sols, et les humeurs

- Prairie fleurie, prairie fauchée, pré pâturé, chemin herbeux à ornières, gadoue sèche craquelée, sol de roselière,
  sous-bois de saules, terre noire des potagers, talus des remparts, briques en épi, dalles de pierre, planches des
  pontons, terre battue du chemin de ronde.
- Les humeurs : `generate.py` partage chaque grande surface entre ses sols par un bruit doux (taches de 8 à 20
  cases) ; test `test_moods_are_patches` (pas de confettis : moins de 2 % des cases d'une humeur dans une tache de
  moins de 9 cases ; aucune humeur ne prend plus de 70 % de sa surface).
- Tests du générateur : chaque sol est posé, sauf ceux dont la place arrive plus tard (les planches : lot 4 ; la
  terre du chemin de ronde et les ruelles de briques : lot 5).

## Tâche 11 — Le catalogue « Marais », les contrôles, les mesures

- `outils/catalogue.py` : un catalogue par biome (D18) ; toute pièce est dans le catalogue d'un biome au moins.
- `art/test_build.py` : les pleins des 20 sols ont 60 couleurs chacun ; le nombre de pleins de chaque sol est celui du
  cahier au moins (16, ou 32 pour les cinq plus vus).
- Toute la suite, les captures regardées, `docs/MESURES.md` (poids de la page, temps de chargement), la page envoyée.
