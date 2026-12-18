# Le marais, lot 3 : l'eau — plan d'exécution

> Exécution : superpowers:executing-plans, par moi-même, sans git. Journal : `.superpowers/marais/progress.md`
> (tâches 12 à 16, à la suite du lot 2). Un relecteur neuf à la fin du lot.

**But.** Le tiers de la carte est de l'eau : qu'elle soit aussi travaillée que le village. Les huit eaux, chacune
reconnaissable ; l'eau qui entre au nord-ouest, traverse par les canaux et sort au sud-est ; ce qui flotte et suit
le courant ; les fonds des eaux claires ; le ciel, les nuages, les saules et les maisons qui s'y reflètent ; les
risées, la brume du matin, les chutes des vannes ; la ligne mouillée des rives. D'abord une **mare témoin** et un
bout de canal avec sa vanne, envoyés sur l'iPad ; puis toute l'eau ; puis **la grande fontaine** et la rosace de la
place (reportée du lot 2).

**Cahier.** `docs/conception/2026-12-18-marais-audomarois.md`, « L'eau, le cœur du marais » et le lot 3. Décisions :
D5 (le champ d'eau), D15 (sols peints), D17 (le moteur ne nomme aucun biome), D19, D20. Une décision D21 sera écrite
à la tâche 12 : l'eau d'une case vient de son sol, plus de son biome.

## Contraintes de tout le lot

- Le moteur ne nomme aucun biome ni aucune eau (D17) : il lit le style d'eau dans le motif du sol de la case.
- La Côte d'Opale ne bouge pas : rejeu `5135ec007ed9e0cb`, sa mer garde son écume et sa clarté, ses contrôles restent
  verts. Une capture de la côte avant et après la tâche 12, comparée.
- Une image se calcule en moins de 2 ms (critère 3 du cahier) ; mesuré avant et après chaque ajout au shader.
- Aucun fichier de code au-delà de 600 lignes ou 50 Ko : `shaders.js` (213), `pose.js` (295), `monde.js` (441) ont
  de la place, `generate.py` (392) aussi ; ce qui grossit trop se découpe d'abord, dans une étape à part.
- Dessin original par le code ; Sea of Stars ne sert que de référence de technique (reflets, risées, lumière).

## Ce que les tests ne couvrent pas et qu'il faut regarder à la relecture

1. La règle « eau magnifique » vue à l'œil : un reflet, une chose qui flotte, une chose qui bouge, sur chaque écran.
2. Le courant qui se lit : on doit voir d'où vient l'eau et où elle va, sans flèche.
3. Le raccord entre deux eaux (mare claire → canal) : une transition, pas une marche de couleur.
4. Le coût d'une image sur l'iPad (le PC ne dit rien de l'iPad) : lu dans l'Atelier.
5. La nuit : les lanternes et les fenêtres en traînées qui tremblent, sans que l'eau devienne un trou noir.

## Tâche 12 — L'eau d'une case vient de son sol (D21), et le courant de la carte

- Huit sols d'eau (motifs, `src/tilesets/marsh.js`), chacun avec son style `eau` : `marsh_pond` (mare claire),
  `marsh_deep_pond` (étang), `marsh_canal`, `marsh_ditch` (watergang), `marsh_duckweed` (eau à lentilles),
  `marsh_muddy_water` (eau trouble), `marsh_spring` (source du lavoir), `marsh_moat` (fossés de la ville).
- `pose.js`, `champEau` : style = `MOTIFS[sol].eau`, à défaut celui du biome (la côte ne change pas) ; le courant
  d'une case vient de la carte (`courant` par case, à défaut celui de la zone de pêche).
- `art/maps/` : le générateur donne à chaque eau son sol (genre, largeur, voisinage) et un champ de courant
  nord-ouest → sud-est qui suit les canaux et les fossés, plus vite dans les passages étroits et sous les ponts, nul
  dans les mares et l'étang ; écrit compact dans la carte (une lettre par case : direction et vitesse).
- Tests : chaque eau posée ; le courant d'un canal descend vers le sud-est sur toute sa longueur ; une mare dort ;
  le style d'une case est celui de son sol (contrôle dans la page) ; rejeu et contrôles de la côte inchangés.

## Tâche 13 — La mare témoin et le canal à vanne

- Le shader de l'eau : le ciel et ses nuages reflétés dans les eaux calmes (le bruit des nuages qui ombre déjà le
  sol) ; les risées (plaques de rides qui courent avec le vent) ; la brume du matin au ras de l'eau ; les fonds
  propres à chaque eau (vase et herbiers, galets, rien sous l'eau trouble).
- Les reflets du décor : les saules, roseaux, moulins, maisons et remparts du bord de l'eau, à l'envers, qui
  ondulent (le lot des reflets existe pour les personnages) ; mesurer le coût.
- Ce qui flotte et suit le courant : lentilles, feuilles de saule, brindilles, plumes, qui s'amassent contre les
  pieux et dans les anses ; les nénuphars posés (décor). Les chutes des vannes : remous à la case de l'ouvrage.
- La ligne mouillée : au bord de l'eau, la berge plus sombre et verdie (carreaux de berge du lot 2, côté eau).
- Capture de la mare témoin et du canal (deux tailles d'iPad), envoyée ; la suite ne l'attend pas.

## Tâche 14 — Toute l'eau de la carte

- Les huit eaux posées partout ; la vie au bord (grenouille qui plonge, ronds, gouttes) là où le moteur sait déjà
  faire des ronds (la pêche).
- `walk_marsh` : la règle « eau magnifique » contrôlée sur des écrans tirés dans l'eau (un reflet, une chose qui
  flotte, une chose qui bouge, dans le champ de l'écran).

## Tâche 15 — La grande fontaine et la rosace de la place

- La fontaine : bassin, vasque, jets, débordement, rides, reflets (une pièce peinte et une eau `marsh_spring`
  animée) ; la rosace de pavés au pied, dans la place (un sol ou un décor plat, au choix de la pièce).

## Tâche 16 — Contrôles, mesures, relecture

- Suite complète (`test_build`, `test_generate`, rejeu, `check_pieces`, `check_relief`, `walk_village`,
  `check_catalogue 2`, `check_hud 2`, `walk_marsh 2`) ; MESURES.md (coût d'une image avant et après, poids de la
  page, page prête) ; D21 relue ; un relecteur neuf ; une passe de correction ; page envoyée sur l'iPad.
