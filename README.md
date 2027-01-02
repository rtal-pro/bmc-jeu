# BMC — le jeu

Le marais audomarois (200 × 200 cases, le départ) et le village de la Côte d'Opale, jouables dans le navigateur. Le
jeu tient dans **une seule page HTML**, qui marche hors ligne : c'est elle qu'on ouvre sur l'iPad.

- **Le moteur** est fait main, en WebGL2 (`src/`). Une carte s'écrit en types de case : une grille, une légende et des
  objets (D1). Le moteur pose ensuite les pièces du jeu de tuiles.
- **Le jeu de tuiles** de la Côte d'Opale est dessiné par du code Python (`art/`). Il compte les sols, la falaise, les
  plantes, le rivage, les maisons, le marché, les intérieurs, les meubles et les habitants (D12, D15, D16).
- **La carte du marais** est fabriquée par du code Python (`art/maps/`) depuis son plan de masse,
  `art/maps/marsh_plan.py` : c'est là qu'on la retouche (D19). Son habillage est provisoire (tuiles de la côte)
  jusqu'aux lots 2 à 8 du cahier des charges, `docs/conception/2026-12-18-marais-audomarois.md`.
- Une seule direction artistique : **Pixel HD**, 32 points par case.

## Ce qu'il faut

- Python 3, avec `pip install -r requirements.txt` (numpy, Pillow). Contrôlé avec Python 3.14.
- Node, pour le rejeu des règles. Contrôlé avec Node 22.23.
- Pour les contrôles dans le navigateur : `npm install`, qui installe Playwright, et Google Chrome.

## Fabriquer

```sh
python3 -I art/build.py          # les pièces : art/out/*.png, src/da/pieces_index.js, src/da/painted_light.js
python3 -I art/maps/generate.py  # la carte du marais et son plan (marsh.png) ; l'assemblage le relance aussi
python3 -I outils/assembler.py   # la page du jeu, avec le catalogue de chaque biome : dist/bmc-jeu.html
```

`art/out/` et `dist/` sont fabriqués, et identiques d'une fabrication à l'autre : ils ne sont pas suivis par git.

## Mettre en ligne

Chaque envoi sur `main` est fabriqué et publié par Cloudflare sur biloutebagarreclub.fr/bestiole/ (Worker `bmc-jeu`, `wrangler.jsonc`, D80). Pour vérifier la
fabrication sans rien publier : `npx wrangler deploy --dry-run`.

## Contrôler

```sh
python3 -I art/test_build.py      # les pièces : tailles, couleurs, raccords, portes, lumière peinte
python3 -I art/kit/test_kit.py    # les outils de dessin
python3 -I art/maps/test_generate.py  # la carte du marais : tout s'atteint, chemins larges et sans escalier, parts
node outils/replay.mjs            # les règles de la côte rejouées, comparées à outils/references/empreinte-rejeu.txt,
                                  # six cartes faussées que le vérificateur doit refuser, et le marais accepté
node outils/run_page.cjs outils/check_pieces.js        # chaque pièce est dans la planche, avec son image
node outils/run_page.cjs outils/check_relief.js        # image et lumière en relief (références : outils/references/)
node outils/run_page.cjs outils/walk_village.js        # la promenade : escaliers, pontons, 5 intérieurs, panneaux
node outils/run_page.cjs outils/check_catalogue.js 2   # l'Atelier et le catalogue, aux deux tailles de l'iPad
node outils/run_page.cjs outils/check_hud.js 2         # mini-carte, images par seconde, voyages entre biomes
node outils/run_page.cjs outils/walk_marsh.js 2        # le marais : de la maison de Quinquin à chaque lieu
node outils/run_page.cjs outils/check_restart.js       # « Rejouer » : la question, la partie gardée ou effacée (D82)
node outils/run_page.cjs outils/check_story.js         # une quête principale est toujours en cours, et la suite se joue (D83)
node outils/run_page.cjs outils/check_loading.js 1 1180 620   # l'écran de chargement : tôt, sans se figer, et le jeu attend dessous (D91)
node outils/run_page.cjs outils/check_intro.js 1 1180 620     # l'animation du début : jouée pour une partie neuve, le jeu se charge derrière (D103)
node outils/run_page.cjs outils/check_phone.js                # un téléphone : plein écran au premier toucher, rien ne se chevauche, images jusqu'aux bords (D104)
node outils/run_page.cjs outils/check_care.js                 # les soins de Solange et de Maman : toute l'équipe, rien si elle va bien (D110, D111)
node outils/run_page.cjs outils/check_challenge.js            # le défi d'Émile : énigmes, duel perdu puis gagné, Samarou donné une seule fois (D112)
node outils/run_page.cjs outils/check_evolution.js            # l'évolution : la cinématique des bestioles de départ, entière ou passée (D113)
node outils/run_page.cjs outils/check_skills.js               # une attaque apprise : équipée, reportée, l'ultime (D114)
node outils/run_page.cjs outils/check_refuge_team.js          # ranger son équipe chez Solange : échanger, déposer, annuler (D115)
node outils/run_page.cjs outils/check_defeat.js               # toute l'équipe tombée face à une sauvage : Solange recueille Quinquin (D116)
node outils/run_page.cjs outils/check_relay.js                # changer de bestiole en combat : le film, la riposte, les maux, après un K.-O. (D117)
node outils/run_page.cjs outils/check_welcome.js              # l'arrivée d'une bestiole : la scène, sa fiche la première fois, équipe pleine (D118)
node outils/run_page.cjs outils/check_pastime.js              # le 421 de Félix : une partie entière, au doigt et au clavier (D120)
node outils/run_page.cjs outils/check_prize.js                # Dédou, gagné après trois victoires de suite (D121)
node outils/run_page.cjs outils/check_prize_fight.js          # Dédou au combat : attaques, relève, victoire (D121)
node outils/run_page.cjs outils/check_trainer_card.js         # la fiche de dresseur et le guide de l'honneur (D124)
node outils/run_page.cjs outils/check_honor.js                # l'accueil des habitants et les remises de Ginette (D125)
node outils/run_page.cjs outils/check_bed.js                  # dormir, chez Quinquin : l'heure change, rien d'autre (D129)
node outils/run_page.cjs outils/check_lantern.js              # la lanterne du marais, et Lumibave (D126) ; son combat : BEAST=193, check_prize_fight.js
node outils/run_page.cjs outils/check_map_return.js    # le retour à la carte, après de vrais combats : gagné, perdu, quitté, duel (D84)
node outils/run_page.cjs outils/check_levels.js        # les niveaux : 3 au départ, 1 à 3 pour les sauvages du marais (D92, D96)
node outils/run_page.cjs outils/check_lessons.js       # les leçons des habitants : proposées, jouées jusqu'au bout, avec les vraies valeurs (D97, D100 à D102)
```

Après un changement **voulu** :
- des règles : `node outils/replay.mjs --record` réécrit l'empreinte ;
- de l'image : effacer `outils/references/relief*`, puis relancer `check_relief.js`, qui reprend les références.

## Jouer

Ouvrir `dist/bmc-jeu.html`. Réglages dans l'adresse, utiles pour les essais :

| Réglage | Effet |
|---|---|
| `h=22` | l'heure du jour |
| `fige=1` | l'heure ne tourne pas |
| `pause=1` | rien ne bouge |
| `t=0` | l'horloge des animations, en secondes |
| `carte=opal-coast-village` | la carte où commence la partie (par défaut : le marais) |
| `x=15&y=33&d=1&z=4` | la case, la direction et l'étage du héros |
| `mesure=60` | la durée, en secondes, de la mesure des images par seconde de l'Atelier |
| `calques=blocage,etages,types,zones,objets` | les calques de lecture de la carte |
| `relief=0` | la lumière plate, sans relief (D11) |
| `compagnon=0` | sans Chiconou (D38 ; les images de référence de `check_relief.js`) |
| `atelier=1` | ouvre l'Atelier |

Le bouton **Atelier**, en haut à droite, sert au développement (D18) :
- la position du joueur : X, Y, sa case sur la grille de la carte, Z son étage, et s'il est dehors ou dans quelle maison ;
- l'heure ;
- le catalogue de la carte : toutes les pièces dessinées du biome, par famille ; toucher une pièce donne son nom ;
- les calques de lecture, la règle de pêche, le vérificateur ;
- les images par seconde, et les voyages d'un biome à l'autre.

La **mini-carte**, en bas à droite, montre toute la carte et le héros ; la toucher l'agrandit (D19).

## Où est quoi

| Dossier | Contenu |
|---|---|
| `src/core/` | la grammaire des cartes, les règles, les chemins, le vérificateur |
| `src/rendu/` | le rendu WebGL2 : pose des pièces, lumière, eau, heure du jour |
| `src/da/` | la planche d'images et l'index des pièces |
| `src/tilesets/` | les jeux de tuiles : la côte, les intérieurs |
| `src/biomes/` | les biomes : celui de la zone jouée (`level.js`, lu dans son dossier), le village et ses 5 intérieurs |
| `levels/` | une zone par dossier (D75) : habitants, objets, récoltes, quêtes, réglages, sols et décors ; `start.json` dit laquelle se joue |
| `src/app/` | la boucle de jeu, l'interface |
| `src/page/` | l'enveloppe HTML ; `src/ordre.json` dit l'ordre d'assemblage ; `bag_*` et `fight_*`, nos ajouts dans les écrans de Rodolphe |
| `zone 1/`, `Starter/` | ses livraisons (zip, grimoire), seules sources de ses écrans, icônes, sorts et bestioles : on y dépose, on ne recopie pas |
| `maquettes/` | son labo de combat V18 (`labo-combat-v18/index.html`, lu par `outils/fight_screen.py`) ; l'outil de zonage et ce qu'il a enregistré (`zonage-marais/`) |
| `outils/fight_screen.py`, `marsh_motion.py`, `bag_screen.py`, `spell_book.py`, `added_creatures.py` | ses écrans de combat et de sac, son grimoire, les bestioles livrées après : lus, retouchés par des retouches vérifiées, mis dans la page (D44 à D51) |
| `outils/intro_screen.py` | l'animation du début d'une partie, et sa version allégée `src/page/intro.mp4` (D103) |
| `outils/map_return.py` | son animation de retour à la carte, après un combat ou une rencontre (D84) |
| `outils/lesson.py` | les leçons livrées : M. Delattre à l'école, la grande sœur et Grand-père à la maison (D97, D100, D107), les soins de Solange et de Maman (D110, D111) ; les autres sont dans `residents.json` (D101, D102) |
| `art/` | le générateur des pièces : `kit/` dessine, `pieces/` dit quoi dessiner ; `charte.md` est la charte graphique |
| `art/maps/` | le générateur des cartes : le plan de masse du marais, le terrain, la pose, le plan en image |
| `outils/` | assemblage, catalogue, rejeu et contrôles |
| `site/` | la mise en ligne : fabrication pour Cloudflare, page en morceaux, Worker qui la sert |
| `docs/conception/` | la conception du village et du marais (cahier des charges, plan des lots) |
| `.claude/DECISIONS.md` | les décisions (D1 à D19) ; le code les cite (« voir D11 ») |

Ce dépôt a été tiré le 17/12/2026 du bac à sable des essais, rangé hors du dépôt dans `archives-2026-12-17.tar.gz`
(voir D17).
