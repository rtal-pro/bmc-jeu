# Le marais, lot 9 : les habitants — plan d'exécution

> Exécution : superpowers:executing-plans, par moi-même, sans git (aucun commit sans la demande de Rodolphe).
> Journal : `.superpowers/marais/progress.md` (lignes « Lot 9: Task N »). Un relecteur neuf à la fin du lot.

**But.** Vingt-quatre habitants vivent dans le marais : chacun à son poste selon l'heure, quelques pas autour, des
répliques en ch'ti ; la journée dure 20 minutes.

**Architecture.** La distribution est une donnée, dans un seul fichier (`src/biomes/marsh_people.js`), que le biome
du marais déclare. Un moteur dans `src/core/residents.js` place les habitants dans `partie.pnjs` (ainsi le blocage,
la parole et le dessin des habitants de la Côte les servent tels quels), les fait marcher et changer de poste hors de
vue, avec son propre hasard. Le générateur de la carte écrit les repères qui manquent (portes de la ville, place,
cabane du garde, potagers).

**Outils.** JavaScript sans dépendance (moteur maison), Python et numpy pour les images et la carte, Playwright pour
la page.

**Conception.** `docs/conception/2026-12-21-marais-lot9-habitants.md`, validée par Rodolphe le 21/12/2026. Décision : D35.

## Contraintes de tout le lot

- La Côte d'Opale ne bouge pas : rejeu `5135ec007ed9e0cb` (D17), ses pièces identiques à l'octet.
- Une image se calcule en moins de 2 ms en médiane sur le PC (`walk_marsh`).
- Aucun fichier de code au-delà de 600 lignes ou 50 Ko ; un fichier qui doit les dépasser se découpe d'abord, dans
  un pas à part, sans rien changer à ce qu'il produit.
- Code neuf en anglais (D7) ; les champs que les habitants partagent avec ceux de la Côte gardent leur nom (`nom`,
  `tenue`, `texte`, `dir`, `mouv`, `pas`, `regard`).
- Le hasard des habitants ne prend rien à `p.alea`.
- Aucun objet tenu ; les tenues et les poses de la Côte ne changent pas.
- Travail visuel : pas de test d'aspect ; des captures, Rodolphe valide.
- Jamais affaiblir un test pour le faire passer. Un plafond de taille (`test_index_is_small`) se relève seulement
  après mesure, la mesure écrite au journal.

## Les tests : moins de tests (Rodolphe, 21/12/2026)

Rodolphe a choisi « Moins de tests » : aucun test ni contrôle neuf dans le dépôt. Le lot passe par les contrôles qui
existent — le rejeu (empreinte de la Côte ; le marais accepté au vérificateur, qui vérifie aussi les postes),
`test_build`, `test_generate`, `test_kit`, `walk_marsh` (2 ms), `check_relief`, `check_catalogue`, `check_ramparts` —
et par les captures, que Rodolphe juge. Ce que je fais tourner pour m'assurer d'une règle en cours de route reste
dans le brouillon de la session et n'entre pas dans le dépôt. Un plafond d'un test existant
(`test_index_is_small`) se relève seulement après mesure, la mesure au journal.

Choix de la marche : huit images (Rodolphe, 21/12/2026), fichier du jeu d'environ 18 Mo.

## Ce que coûte le lot (estimé, à mesurer à la tâche 4)

Une tenue de la Côte pèse 1 647 octets par fichier d'image (le pêcheur : 40 fichiers, 65 875 octets), une image de
la marche du héros 1 823 (64 fichiers, 116 693 octets). Une tenue d'habitant avec la marche à huit images :
20 × 1 647 + 64 × 1 823 ≈ 150 Ko ; vingt-quatre : ≈ 3,6 Mo d'images, ≈ 4,8 Mo dans la page (le base64 ajoute un
tiers). La page passerait de 13,2 à environ 18 Mo. Avec une marche à quatre images : ≈ 2,9 Mo de plus, environ 16 Mo.

## Ce que les tests ne couvrent pas et qu'il faut regarder

1. Le curseur de l'heure de l'Atelier qu'on fait sauter du matin au soir devant l'épicière : elle reste à son comptoir.
2. Le héros qui sort d'un bâtiment pendant qu'un habitant flâne devant la porte : la case d'arrivée est libre.
3. Un habitant qui arrive à son poste quand un autre y flâne : ils ne se superposent jamais.
4. Un nom long dans le cadre des répliques, à la taille de l'iPad.
5. Le garde de nuit : sa lumière, et celle du héros, ensemble devant la porte.

---

## Tâche 1 — Les repères de la carte

**Fichiers.** Créer `art/maps/landmarks.py`. Modifier `art/maps/generate.py` (3 lignes au plus, il en a 557),
`art/maps/test_generate.py`.

**Produit.** `landmarks(zone, blocked, passages, plan, placed) -> list[dict]`, des objets
`{"genre": "repere", "id": str, "x": int, "y": int}` ajoutés aux objets de la carte :

- `porte-marais`, `porte-eau`, `porte-ouest`, `porte-potagers` : pour chaque passage de `ramparts.gate_passages`
  (sud : le plus grand y ; nord : le plus petit ; ouest, est : x), une case côté ville, hors du passage, à 3 cases
  au plus de lui ; l'objet porte aussi `"passage": {"x", "y", "l", "h"}`, le rectangle du passage.
- `place` : une case libre de la place (`plan.SQUARE`), près de la fontaine.
- `cabane-garde` : la case libre devant la cabane du garde (`marsh_cabin_keeper`, 166, 40).
- `potager-<n>` : une case de terre de chaque potager (`plan.GARDENS`), dans l'ordre de `plan.GARDENS`.

- [ ] Écrire `landmarks.py`, l'appeler depuis `generate.py` ; régénérer la carte. Relever dans le brouillon que
  chaque id est là une fois, sur une case où l'on marche, hors du passage.
- [ ] `python3 -I art/maps/test_generate.py` : 0 échec. `node outils/replay.mjs` : empreinte identique, le marais
  accepté (un objet `repere` n'est ni dessiné ni bloquant : `src/core/carte.js` ne pose que bâtiments, meubles,
  panneaux et portes — à vérifier dans `src/rendu/pose.js`).
- [ ] Journal.

## Tâche 2 — Le moteur des habitants

**Fichiers.** Créer `src/core/residents.js` (dans `src/ordre.json`, après `core/chemin.js`). Modifier
`src/core/regles.js` (3 retouches, ci-dessous).

**Les données qu'il lit** (forme fixée ici, remplie à la tâche 5) — un habitant :

```js
{ id: "ginette", nom: "Ginette, l'épicière", tenue: "marsh_grocer", light: false,
  schedule: [ { from: 6, post: { map: "epicerie-bas", x: 4, y: 3 }, lines: "work" },
              { from: 12, post: { door: "epicerie", dx: 1, dy: 1 }, lines: "break" },
              { from: 20, post: null } ],
  lines: { work: ["…"], break: ["…"] } }
```

- `from` en heures du jeu (16.5 : 16 h 30) ; la liste est triée ; avant la première entrée vaut la dernière (la
  journée boucle).
- Un poste : `{ map, x, y }` (une case d'une carte, dans ses coordonnées), `{ door, dx, dy }` (la porte du marais
  dont `vers.carte` est `<door>-bas`, décalée), `{ landmark, dx, dy }` (un `repere` du marais, décalé), ou `null`
  (chez soi : hors du monde).

**Produit.**

- `addResidents(game, sources, hour)` : pour chaque biome des `sources` qui a des `habitants`, un `pnj` par habitant
  dans `game.pnjs`, avec `routine: { resident, entry, post, home, wait, talking }`, déjà au poste de `hour`. Un poste
  `null` met `espace` à `null`.
- `updateResidents(game, hour, view)`, une fois par image après `avancer` ; `view` :
  `{ espace, x0, y0, x1, y1 }` en cases. Il :
  - change de poste quand l'entrée de l'heure change, seulement si ni l'ancienne case ni la nouvelle ne se voient
    (autre espace que `view.espace`, ou hors du rectangle élargi de 3 cases) et si la nouvelle est libre ; il remet
    `texte` aux répliques de l'entrée ;
  - fait les quelques pas : attente de 240 à 600 images, puis une case libre tirée à 3 cases au plus du poste dehors,
    1 dans un intérieur (`esp.interieur`), atteinte par un parcours borné à ce rayon ; la marche est un `mouv`
    `{ genre: "marche", duree: 24, cases: 1 }` par case, `pas++` à l'arrivée, comme le héros ; avant chaque case, la
    case doit être encore libre, sinon il s'arrête et attend ; puis il se tourne une ou deux fois ;
  - ne bouge pas tant que `routine.talking` et `game.dialogue` ; puis remet `talking` à faux et reprend l'attente.
- `canStand(game, espaceId, x, y) -> boolean`, gardé par case : sur la carte, ni bloquée, ni eau, ni porte,
  escalier, pont ou ponton, ni seuil (une case visée par le `vers` d'une porte), ni dans le `passage` d'un repère,
  et pas une case dont l'occupation coupe ses voisines praticables entre elles dans une fenêtre de 7 × 7. Le
  vérificateur s'en sert (tâche 3) : une seule règle.
- `residentRandom(id, frame, salt) -> number` dans [0, 1) : un hachage, jamais `p.alea`.
- Libre veut dire : `canStand`, aucun `pnj` dessus ni en route vers elle, ni la case du héros ni celle où il va.

**Retouches de `src/core/regles.js`** (304 lignes) :

- `regarderAutour` saute les `pnj` qui ont une `routine` ;
- `pnjEn` trouve aussi un `pnj` en marche sur la case où il va ;
- `agirDevant` met `routine.talking = true` à un habitant à qui l'on parle.

Les habitants de la Côte n'ont ni `routine` ni `mouv` : rien ne change pour eux.

- [ ] Écrire `residents.js` et les trois retouches. Dans le brouillon, faire tourner le moteur sur le vrai marais
  (20 000 images, le héros qui va et vient) et relever : jamais deux sur une case ni sur le héros, des pas à 3 cases
  au plus du poste (1 dedans), le changement de poste seulement hors de vue, `p.alea` intact.
- [ ] `node outils/replay.mjs` : empreinte identique.
- [ ] Journal.

## Tâche 3 — Le vérificateur des postes

**Fichiers.** Modifier `src/core/verif.js` (161 lignes) ; la vérification elle-même dans `src/core/residents.js`
(ou `src/core/resident_posts.js` si celui-ci approche 600 lignes).

**Produit.** `verifyPosts(sources, mapId) -> faute[]`, au format des fautes de `verifier`
(`{ code: "poste", x, y, quoi, pourquoi }`, `quoi` : le nom de l'habitant), ajoutées par `verifier` au rapport de la
carte où tombe le poste. Une faute par poste : repère ou porte introuvable, hors de la carte, `canStand` faux (en
disant pourquoi : bloquée, passage, seuil, coupe), ou la case d'un autre poste du même moment ; et une faute par pièce
où plus d'habitants se tiennent au même moment qu'elle n'a de cases debout.

- [ ] Écrire `verifyPosts`, l'appeler dans `verifier`. Dans le brouillon, poser un poste sur une porte, un seuil, un
  couloir : le vérificateur nomme chacun.
- [ ] `replay.mjs` identique.
- [ ] Journal.

## Tâche 4 — Les images des habitants

**Fichiers.** Créer `art/kit/figure_head.py`, `art/pieces/marsh_characters.py`. Modifier `art/kit/figure.py`,
`art/kit/gait.py`, `art/kit/charter.py` (des rampes), `art/test_build.py` (le plafond de l'index, s'il le faut).

- [ ] **Découper d'abord** : `head`, `features`, `hat`, `rim_light` (lignes 390–496) passent de `figure.py` à
  `figure_head.py`, sans rien changer d'autre. Preuve : les sommes sha256 de toutes les images `art/out/*_[nsoe]_*`
  avant et après `python3 -I art/build.py` sont identiques (écrites au journal).
- [ ] Les habits neufs, sans toucher au dessin des anciens : champs d'`Outfit` `collar` (col blanc), `sash` (écharpe
  tricolore), `beard_style` (`"full"` par défaut, `"moustache"`) ; chapeaux `kepi`, `beret`, `toque`. Rampes neuves
  dans la charte (soutane noire, toile blanche du boulanger, bleu de la poste, drap des gardes…), jamais de noir pur.
- [ ] `gait.py` : `RESIDENT_POSES = {"idle": idle(), "blink": blink(), "walk": walk()}` (la marche du héros : huit
  images, deux pas).
- [ ] `marsh_characters.py` : les 24 tenues de la conception, sur le modèle de `characters.py`, noms `marsh_<métier>`
  (`marsh_priest`, `marsh_teacher`, `marsh_pupil_titine`, …, `marsh_guard_gustave`).
- [ ] Après `art/build.py` : les 24 noms × `idle`, `blink`, `walk` × 4 directions existent (relevé au brouillon) ;
  les images de la Côte ont les mêmes sommes qu'avant.
- [ ] `test_index_is_small` : mesurer l'index ; relever le plafond seulement de ce que coûtent les 24 entrées, la
  mesure au journal.
- [ ] `python3 -I art/test_build.py`, `art/kit/test_kit.py` : 0 échec ; `outils/assembler.py` ; mesurer la page
  (13 221 304 octets avant).
- [ ] Journal.

## Tâche 5 — La distribution et les répliques

**Fichiers.** Créer `src/biomes/marsh_people.js` (dans `src/ordre.json`, avant `biomes/marsh.js`). Modifier
`src/biomes/marsh.js` (`habitants: MARSH_PEOPLE`).

- [ ] Les 24 habitants de la conception, leurs emplois du temps (les cinq moments et les exceptions : boulanger 3 h –
  11 h, gardes jour et nuit avec `light: true`, tenancier 12 h – 0 h, ronde du garde du marais le soir autour de sa
  cabane, élèves sur la place de 16 h 30 à 18 h). Le maraîcher et la maraîchère aux deux potagers les plus proches de
  la porte des Potagers.
- [ ] Les répliques : deux à quatre par habitant et par entrée où on peut le trouver ; ch'ti franc qui se lit sans
  dictionnaire ; ni mission ni personnage de l'histoire. Un nom court au-dessus (`nom`).
- [ ] `replay.mjs` identique, le marais et ses intérieurs acceptés au vérificateur (postes compris) ; relevé au
  brouillon : chaque `tenue` est une figure peinte, chaque entrée non nulle a ses répliques.
- [ ] Journal.

## Tâche 6 — Dans la page

**Fichiers.** Modifier `src/app/main.js` (440 lignes).

- [ ] L'heure : `24 / (1200 * 60)` par image (ligne 212).
- [ ] Après `creerPartie` : `addResidents(partie, SOURCES, heure)`. Après `avancer` : `updateResidents(partie, heure,
  vue)`, `vue` tirée de `cam` et de `rendu.champVisible()`.
- [ ] Le dessin des `pnj` passe par `position(n)` (déplacement interpolé ; pour ceux de la Côte, `mouv` est nul : même
  case qu'avant).
- [ ] La nuit, un habitant `light` porte la lumière du héros (`rayon: 3.4`, `force: amb.nuit * 0.72`) dans `lampes`.
- [ ] `node outils/run_page.cjs outils/walk_marsh.js 2` : médiane sous 2 ms ; `check_relief`, `check_catalogue`
  passent ; la console est vide d'erreurs.
- [ ] Journal.

## Tâche 7 — La réception

- [ ] Captures, au PC, aux deux tailles de l'iPad : chaque habitant à son poste de jour ; la marche de chaque tenue
  (onglet « Habitants » du catalogue) ; un même coin de la ville à 10 h, 19 h et 23 h ; une bulle de réplique par
  habitant ; les cinq points de « Ce que les tests ne couvrent pas ».
- [ ] D35 dans `.claude/DECISIONS.md` (le moteur, ses règles, « Ne vaut plus si… ») ; mesures dans `docs/MESURES.md`
  (page, calcul d'une image, chargement).
- [ ] Toutes les suites : `npm run tests`, `npm run controles-page`, `check_ramparts`.
- [ ] Un relecteur neuf (deux axes, Standards et Spec) sur le lot ; corriger ce qu'il trouve.
- [ ] La page iPad (`docs/rapports/2026-12-21-marais-lot9-habitants.html`), vérifiée aux deux tailles, envoyée ; le
  jeu servi derrière le lien du tunnel mis à jour.
- [ ] Journal : « Lot 9: complete ».
