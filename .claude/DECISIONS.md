# Décisions — projet BMC

Une décision qui contraint du code s'écrit ici ; le code qui en dépend la cite (« voir D1 »).
Un désaccord remonte à ce fichier, jamais à une version de plus du code.
Les chemins `bac-a-sable/…` et `bmc_squelette/…` cités ici sont rangés depuis le 17/12/2026 dans `projet-l/archives-2026-12-17.tar.gz`
(D17) : `tar -xzf archives-2026-12-17.tar.gz bac-a-sable` les rend.

**D1 — Le moteur graphique est en carrelage, sur la base du 14 décembre. (16/12/2026, choisi par Rodolphe)** — *depuis le 17/12/2026, le jeu n'a plus qu'une DA, Pixel HD (D17).*

Une carte s'écrit en types de case, jamais en image peinte : une grille de lettres, une
légende (lettre → sol, décor, étage) et une liste d'objets (départ, bâtiment, porte,
personnage, déclencheur, zones de pêche, liens vers les cartes voisines). Le moteur lit ce
plan et pose les carreaux du catalogue choisi.

- Base : la grammaire du « Jalon 1 » (`Jalon 1 la grammaire des cartes.pdf`, huit décisions,
  onze types de case) et le moteur de la « Carte de test HD »
  (https://claude.ai/artifact/4hoSWHbwNgC5itkuMGShiC), dans le navigateur.
- Un biome est un catalogue de carreaux, au même titre qu'une direction artistique (DA) :
  changer de catalogue rejoue le même plan dans un autre lieu.
- Les images peintes du marais (B00 et ses masques, dans `bmc_squelette` et
  `wetransfer_bmc_godot_v001_…`) ne sont pas utilisées, ni comme base ni comme référence
  (précisé par Rodolphe le 16/12). La base visuelle est la Carte de test HD : ses DA
  interchangeables (HD, automne, rétro…), son heure du jour, ses dix zones d'essai et ses
  étages. Le « Non tranché : décors en tuiles ou en images peintes » de
  `bmc_squelette/.claude/DECISIONS.md` (D4) est tranché par D1.
- Reste ouvert : Phaser 4 (recommandé par le document « Fondations ») ou le moteur maison de
  la Carte de test HD. Le format de carte n'en dépend pas.

Écartés le 16/12 : Godot + carrelage (rien de visible sur l'iPad sans export web), Godot +
décors peints (40 biomes = 40 séries de peintures, un plan ne se rejoue pas ailleurs),
mélange carrelage invisible + fresque peinte (deux façons de faire à entretenir, non chiffré).

Ne vaut plus si : la DA exige un décor unique peint pour chaque lieu. On rouvre alors le
mélange : le carrelage porte les règles, la fresque se pose par-dessus.

**D2 — Les biomes se mélangent dans une même carte. (16/12/2026, choisi par Rodolphe)**

Le plan peut dire le biome case par case : une plage peut devenir port industriel sans
changer d'écran. Le moteur ne suppose donc jamais « un catalogue par carte ».

- Conséquence : deux biomes qui se touchent demandent un raccord. 40 biomes font 780 paires
  possibles (40 × 39 / 2) ; on ne fournit que celles qui se touchent dans une vraie carte,
  et le vérificateur refuse une frontière sans raccord.
- Comment raccorder sans dessiner des centaines de paires : le moteur de la Carte de test HD
  pose déjà les terrains en couches par priorité (sable, roche, herbe, haute), chaque
  terrain ne se raccordant qu'au vide (16 carreaux). Proposé dans le document de conception
  du bac à sable : garder ce principe, l'ordre de priorité devient une donnée du biome.

Écartés le 16/12 : un catalogue commun + un seul biome par carte (à la Saphir) ; laisser la
question ouverte.

**D3 — Vingt et un biomes, choisis pour être très différents les uns des autres. (16/12/2026, Rodolphe)** — *ses cinq biomes de bac à sable (Moria, Profondeurs, Forêt, Jungle, The Shire) sont retirés du jeu le 17/12/2026 (D17) ; ils restent dans l'archive `bac-a-sable/`.*

D'abord « quarante », puis douze, puis neuf de plus demandés par Rodolphe : terres en feu
post-apocalyptiques, jungle, autoroute, boîte de nuit, stade de foot, et quatre dans l'esprit
de Tolkien (Mordor, The Shire, Minas Tirith, la Moria). L'écart compte plus que le nombre.
Les douze premiers partent des huit populations de la bible ; la liste est à valider.
Tous les biomes sont présents et mélangés dans la carte du chapitre bac à sable.

- Mordor, The Shire, Minas Tirith, Moria et Balrog sont des NOMS DE TRAVAIL : on les emploie
  entre nous et dans le bac à sable, ils ne vont jamais dans le jeu publié. Les paysages s'en
  inspirent franchement : un paysage ou une ambiance ne se protègent pas (Rodolphe, 16/12,
  qui corrige ma première version, trop large). Seule limite : ne pas recopier trait pour
  trait un dessin précis d'un film (une tour, une créature telle qu'elle y apparaît).
- Le Balrog demandé n'est pas un biome mais une créature (« le géant de feu ») : il entre en
  conflit avec la décision 041 de la bible (légendaires « exclusivement inspirés du patrimoine
  nordiste ») ; à trancher.

**D4 — Un bâtiment s'ajoute par une seule fiche, sans toucher au moteur. (16/12/2026, Rodolphe)**

Exemple donné : « aujourd'hui j'ai envie d'ajouter un stade de foot dans la carte ». Une fiche
de bâtiment dit son emprise, ce qui bloque et ce qui se traverse, ses portes, ses lumières et
son dessin ; le vérificateur refuse une fiche incomplète. Aujourd'hui le moteur ne connaît
qu'un bâtiment (`maison`), et un nom inconnu donne un bâtiment invisible mais bloquant, que
le vérificateur ne signale pas : c'est ce que D4 interdit.

**D5 — Le bac à sable jouable prolonge le code du 14/12, découpé en modules. (16/12/2026, découle de D1)** — *le bac à sable est archivé le 17/12/2026 ; le jeu continue dans `bmc-jeu/`, sans la carte du 14/12 ni son empreinte (D17).*

Rodolphe a demandé la sandbox jouable « biome par biome, 5 par 5, en commençant par les 5
premiers » (Moria, Profondeurs, Forêt, Jungle, The Shire), sur la base qu'il a choisie en D1 :
la version jouable du 14/12. Son moteur est le moteur maison (WebGL2) ; le bac à sable le
prolonge donc, ce qui tranche *de fait* « Phaser 4 ou moteur maison » pour le bac à sable.
À confirmer par Rodolphe avant le jeu lui-même : le format des cartes n'en dépend pas.

- Code : `bac-a-sable/src/`, un module par fichier (aucun au-delà de 600 lignes), assemblé en
  une seule page par `bac-a-sable/outils/assembler.py` (l'iPad lit une page seule, hors ligne).
  Le découpage a été prouvé neutre : la page réassemblée est identique à l'octet près à
  `bac-a-sable/origine/carte-de-test-hd.html` (version en ligne 1797281366-1db5).
- Un biome = un fichier `src/biomes/<id>.js` : ses couleurs (rampes), ses terrains, ses
  décors, son eau, son ambiance et sa parcelle de carte. Le moteur lit des registres
  (`BIOMES`, `TERRAINS`, `MOTIFS`, `BATIMENTS`) et ne nomme plus aucun biome.
- Chaque case porte son biome ; l'eau prend la couleur, la clarté, le courant et l'écume du
  biome de la case, lissés d'une case à l'autre ; le courant suit la méthode des cartes de
  flux à deux phases (Valve, Vlachos 2010), qui ne se déchire pas avec le temps.
- Un bâtiment est une fiche du registre `BATIMENTS` (dessin, lueur, lampes, cheminée) : D4.
  Le vérificateur refuse un bâtiment dont la fiche n'existe pas.
- Non-régression : la carte du 14/12 reste jouable dans le bac à sable et doit poser
  exactement les mêmes carreaux, décors et lampes qu'avant (empreinte
  `bac-a-sable/outils/empreinte-origine.json`).

Ne vaut plus si : Rodolphe choisit Phaser 4 pour le jeu. Les fichiers de biome (données et
dessins) se portent ; le rendu WebGL est à réécrire.

**D6 — Vue isométrique, comme Dofus. (17/12/2026, choisi par Rodolphe)** — *remplacée par D9 le 17/12/2026.*

Remplace la vue de dessus du 14/12. Le plan des cartes (D1) ne change pas : la case (x, y)
se dessine en losange deux fois plus large que haut, au point écran
((x − y) · L/2, (x + y) · L/4), L étant la largeur d'un losange.

- Se garde : grille, légende, objets, étages, règles de déplacement, chemin, vérificateur.
- Se refait : le rendu (projection, ordre de dessin de l'arrière vers l'avant, falaises en
  faces verticales, eau, lumières), et le clic écran → case (projection inverse).
- À trancher au moment du rendu : quelles touches pour quelles directions (en isométrique,
  les axes de la grille sont des diagonales de l'écran).

Ne vaut plus si : sur l'iPad, on perd des cases cachées derrière les arbres ou les falaises
au point de gêner le jeu (pêcher, trouver un passage).

**D7 — Les noms du code sont en anglais et suivent les conventions du métier. (17/12/2026, Rodolphe)**

Rodolphe : « C'est pas possible d'avoir une variable qui s'appelle R. Le code a des
conventions, surtout dans le jeu vidéo. » Il a choisi l'anglais.

- Variables et fonctions en camelCase, classes en PascalCase, constantes en
  UPPER_SNAKE_CASE ; chaque nom dit ce qu'il contient (`settings`, pas `R`).
- Noms d'une lettre permis seulement pour : `i`, `j` (indices de boucle), `x`, `y`, `z`,
  `dx`, `dy` (coordonnées), `dt` (durée d'une image).
- Vocabulaire du métier : tile, tileset, atlas, sprite, layer, `update()` / `draw()`.
- Le code du 14/12 sort d'une compilation TypeScript (`__publicField`, `var X = class`,
  `/* @__PURE__ */`) : il est réécrit en classes JavaScript ordinaires.
- Restent en français : commentaires, décisions, textes affichés au joueur.
- Le renommage est prouvé neutre par l'empreinte (D5) : mêmes carreaux, décors et lampes.

**D8 — Les dessins sont des fichiers SVG (vectoriels), à l'essai. (17/12/2026, Rodolphe)** — *essai clos le 17/12/2026, voir D9.*

Le dessin par code (aplats, puis flou pour la DA « peinte ») plafonne loin de la finition
visée, celle de Dofus. Essai choisi : un coin de Forêt en isométrique, dessiné en SVG
(courbes, dégradés, contours colorés), jugé par Rodolphe sur l'iPad. Un fichier SVG s'ouvre
dans un logiciel de dessin : un illustrateur peut reprendre ou remplacer chaque dessin.

Ne vaut plus si : l'essai ne se voit pas nettement plus beau que la DA « peinte ». On passe
alors à un illustrateur, à partir d'un cahier des charges.

**D9 — Pas d'isométrique : un diorama 3D en plongée, style « HD-2D » (type Octopath Traveler), dessiné par le code. (17/12/2026, Rodolphe)** — *essai clos le 17/12/2026, voir D10.*

Le village de la Côte d'Opale en SVG isométrique (essai D8) : « je trouve ça très moche »,
« trop peu de détail », « pas d'isométrique en tout cas ». La sortie prévue par D8
(un illustrateur) est fermée : « je pourrais jamais payer un illustrateur ». Pas d'IA d'images
extérieure non plus : « c'est toi qui le fais, avec mon quota ».

- Vue : plongée en perspective, mise en scène en diorama (décor 3D, flou de profondeur façon
  maquette, lumière chaude, halos). Rodolphe a d'abord demandé « ce qui se fait de mieux
  actuellement », puis précisé : « type Octopath Traveler ».
- Les volumes (terrain, falaises, mer, murs, toits) sont en 3D, construits depuis le plan en
  cases (D1 tient toujours) ; les matières, façades, habitants et objets sont en pixel art,
  écrit pixel par pixel ou calculé par le code (pas de peinture : Claude ne sait pas peindre).
- On s'inspire du style, jamais des dessins, personnages ou décors de ce jeu (même règle que
  pour les paysages inspirés).
- À l'essai sur un seul coin du village (place du marché, épicerie, falaise), dans
  `bac-a-sable/essais/diorama-cote-opale/`, budget d'environ deux heures.

Ne vaut plus si : Rodolphe ne trouve pas l'essai nettement plus beau que l'isométrique SVG.
Dans ce cas, le dessin par le code a montré sa limite ; on en reparle avant tout autre essai.

**D10 — Le village de la Côte d'Opale entre dans le bac à sable jouable : en cases, vu de dessus. (17/12/2026, Rodolphe)**

Le diorama de D9 : « un peu plus jolie… mais pas très jouable », puis « je trouve pas le village
très grand, dans Rubis c'est pas pareil ». Ce n'est pas « nettement » plus beau : la sortie de D9
joue. Trois suites ont été proposées : rendre le diorama jouable (c'était ma recommandation),
repasser au moteur en cases, agrandir le plan d'abord. Rodolphe a choisi le moteur en cases.

- Vue : celle du moteur du 14/12 (D1, D5), de dessus, avec une caméra qui suit le héros. D6
  (isométrique) et D9 (diorama) ne s'appliquent plus au jeu.
- Le village devient une carte au format D1 (grille, légende, objets). Elle a ses portes vers
  des intérieurs, ses habitants et leurs répliques.
- Les essais `essais/iso-cote-opale` et `essais/diorama-cote-opale` sont jetables. Ils restent
  pour mémoire, et le bac à sable n'importe rien d'eux.
- La finition du dessin reste ouverte : on fait d'abord un jeu jouable.
- Suite décidée le 17/12 : le biome « Village Côte d'Opale » commence par une vitrine finie
  (`bac-a-sable/conception/2026-12-17-vitrine-cote-opale.md`), en Pixel HD et en Peinte.
  La référence de finition est **Sea of Stars**, choisie par Rodolphe. On reprend ses techniques
  (lumière, eau, couleurs chatoyantes), jamais ses dessins, ses personnages ni ses lieux.

Ne vaut plus si : une fois dans le village, avec Quinquin au milieu de l'écran, Rodolphe trouve
encore que « ce n'est pas comme dans Rubis ». Il faudra alors savoir si c'est la taille du plan
ou le dessin des carreaux, et on en reparle.

**D11 — Chaque dessin porte sa couleur, son relief et sa hauteur ; la lumière les éclaire en direct, et l'eau est transparente sur un fond dessiné. (17/12/2026, Rodolphe)**

C'est la base de Sea of Stars. Leur page Kickstarter (mars 2020, lue le 17/12) annonce « fully dynamic
lighting of sprites including normal mapping, pixel depth writing and shadow receiving ». Elle annonce aussi
une eau avec « transparency, refraction, reflection, absorption ». Rodolphe : « si on n'utilise pas les
mêmes techniques, on n'aura pas le même résultat ». La recherche est dans
`recherche/2026-12-17-rendu-2d-eau-lumiere-batiments.md`.

- Un dessin produit deux images, alignées point pour point :
  - sa couleur ;
  - son relief, c'est-à-dire la direction vers laquelle chaque point est tourné, et sa hauteur au-dessus du sol.

  C'est le code qui dessine, donc il connaît la forme : un mur est tourné vers le sud, une pente de toit
  vers le haut et le sud, un buisson est bombé.
- Un dessin sans relief garde exactement la lumière plate d'avant. Les biomes déjà faits et la carte
  du 14/12 ne changent donc pas.
- La lumière du soleil (selon l'heure) et celle des lampes se calcule à partir de ce relief et de la
  hauteur de chaque point.
- Sous l'eau, le fond est dessiné. L'eau le laisse voir près du bord et l'assombrit avec la profondeur.
- On passe d'abord par une preuve d'environ une journée : une maison et un bout de plage, montrés avant et
  après. Si elle convainc, la vitrine est dessinée sur cette base.

Ne vaut plus si : la capture avant/après ne montre pas de gain net, ou si l'iPad ne suit pas. Dans ces
deux cas, on retombe sur la lumière plate et on soigne seulement les palettes.

Portée, tranchée au lot 2 (17/12/2026, plan `bac-a-sable/conception/2026-12-17-lot2-rue-temoin-plan.md`,
approuvé par Rodolphe) : la planche de relief n'est fabriquée que pour Pixel HD, où vit le village ; les autres
habillages restent en lumière plate et ne doublent pas leur mémoire. Mise en œuvre : `src/da/habillages.js`
(`plancheRelief`), `src/rendu/shaders.js` (`FS_LUMIERE`), `src/rendu/monde.js` ; la lumière peinte de
référence n'a qu'une source, `LIGHT` de `art/kit/charter.py`, recopiée par `art/build.py` dans
`src/da/painted_light.js`.

Verdict, réception du lot 2 (17/12/2026, Rodolphe, sur `bac-a-sable/conception/lot2-comparaison.html` et le jeu) :
le relief est gardé, l'iPad est « fluide » (sans chiffre relevé). Réglages tranchés à la relecture du lot 2 :
- le soleil de l'heure garde la direction opposée aux ombres portées, mais à la hauteur de la lumière peinte
  (`monde.js`) : un sol à relief garde la luminosité d'un sol plat à toute heure, seuls les côtés varient.
  Sinon, à midi, tout le relief s'éclaircissait de 7 à 9 % ; contrôle : `check_relief.js` §4 ;
- un point à relief compte la distance à une lampe dans l'espace aussi, et garde la plus favorable des deux
  (`shaders.js`), ce qui éclaire le relief à hauteur de lanterne ; contrôle : `check_relief.js` §3 ;
- la lanterne d'une maison peinte est déclarée par sa pièce (`lamp` dans `art/pieces/`), jamais recopiée
  dans la carte ;
- l'image de relief de la scène n'existe qu'avec une planche de relief ; contrôle : `check_relief.js` §5.

Gains : soleil 0,5, enveloppe des lampes 0,4 (`monde.js`), réglés à l'œil.

**D12 — Le village de la Côte d'Opale se fabrique en pièces dessinées une fois par des scripts : carreaux de sol à raccords, pièces uniques, détails semés à la main. (17/12/2026, Rodolphe)**

Cette décision vient après les essais de finesse (`bac-a-sable/essais/finesse/`). Rodolphe : « On sait qu'on
arrive à plutôt bien travailler. Et c'est ce genre de résultat qu'on veut. » Il veut un village type Pokémon
Rubis, entièrement jouable, sans avoir à « tout le temps repasser dessus ». La conception est dans
`bac-a-sable/conception/2026-12-17-village-cote-opale.md`.

- Il avait le choix entre trois méthodes :
  - A, de grandes images peintes par zone ;
  - B, tout en pièces détachées ;
  - C, les deux à la fois.

  Il a choisi **C** :
  - les sols en carreaux à raccords, en plusieurs variantes ;
  - les gros éléments en pièces uniques ;
  - des détails semés à la main.

  Déplacer une maison ne demande qu'une ligne dans la carte.
- Chaque pièce sort d'un script Python qui produit une image fixe (PNG) et son relief, comme les essais.
  Tous les scripts partagent une seule boîte à outils et une seule charte : palettes, lumière, contours.
  Une retouche générale se fait donc à un seul endroit, puis on relance les scripts.
- La lumière reste peinte dans la couleur, venue d'en haut à gauche comme dans les essais validés. Le relief
  (D11) ne sert qu'aux variations : l'heure, les lampes, la météo.
- Le village n'existe qu'en Pixel HD (32 points par case). Rodolphe a dit « Pixel HD seul ».
- Seuls 5 bâtiments s'ouvrent : l'épicerie, l'atelier des récupérateurs, le refuge, le phare et la maison
  du chef. Les autres maisons restent fermées.
- La vitrine de ce matin (`conception/2026-12-17-vitrine-cote-opale*.md`) est remplacée.

Ne vaut plus si : au lot 2 (la rue témoin), les carreaux font « quadrillé » malgré les variantes et les
détails. On passe alors les sols de la zone en grande image (méthode A). Elle ne vaut plus non plus si les
images fixes font ramer l'iPad.

Réception du lot 1 (17/12/2026, Rodolphe) : « c'est une sandbox, elle a pour but de calibrer ce que l'on veut, ce n'est pas une map définitive… uniquement un showcase ». Le plan du village n'est pas retouché pour lui-même : ce qui doit durer, ce sont la charte, le générateur de maisons et la lumière.

**D13 — La maison du père est l'image de Rodolphe, posée telle quelle comme sol d'une carte où l'on se promène ; l'effet maquette est adouci. (17/12/2026, Rodolphe)** — *la maison du père est retirée le 17/12/2026 (« on annule le truc de la maison du père », Rodolphe) ; l'effet maquette adouci reste (D17).*

Rodolphe : « je veux la maison à l'identique », puis « la maison en objectif est rouge de face et je veux pouvoir me balader dans l'image ». Ses choix : « Décalquer votre image », flou « L'adoucir », herbe « testons ».

- L'image de la mission 01 (BMC_Histoire_01_V05, « Le poisson aux écailles médicinales », `art/sources/father_scene.png`) devient une seule pièce, `father_scene`, de 18 × 10 cases. Elle est ramenée à la grille du jeu sur une palette commune de 96 couleurs (`art/pieces/father_scene.py`) ; rien n'est redessiné. C'est une exception à D12 (« dessiné par des scripts »), pour cette scène seulement. L'image est à Rodolphe : la règle des dessins originaux n'est pas en jeu.
- Le biome `father_house` (`src/biomes/father_house.js`) : la grille dit seulement où l'on marche. Le père est peint (pas de tenue) et parle avec les mots du document ; la rivière se pêche depuis la berge et le ponton.
- Moteur : un objet `painted_ground` (une image posée à plat sous les personnages). Trois champs de biome : `zoom` (1,5 ici : l'image vue à peu près à sa taille), `cameraMargin` (0 : la caméra ne sort pas du cadre), `tiltShift` (0 : pas d'effet maquette). La planche prend la largeur de la pièce la plus large. Un personnage sans tenue n'est pas dessiné.
- L'effet maquette (D9, flou du haut et du bas de l'écran) passe de 0,7 à 0,35 en Peinte, Pixel HD et Automne. Mesure : sans lui, le haut de l'écran est 53 % plus net.
- `outils/check_relief.js` masque l'interface pendant ses captures ; ses références ont été reprises le 17/12. Preuve que la lumière n'avait pas bougé : les écarts étaient la barre des biomes (un bouton de plus) et des bords de troncs d'un pixel (planche élargie). Une saturation faussée de 2 points fait toujours échouer les 4 scènes Pixel HD.
- L'essai d'herbe en touffes (« testons ») reste à faire pour le village : ici, l'herbe est celle de l'image.

La scène vit (17/12, Rodolphe : « Faire vivre la scène »). L'image est découpée en morceaux, tous tirés de la même image réduite (`art/pieces/father_scene.py`) :
- le sol est évidé sur l'eau de la rivière, et seulement dans les cases ~ de la grille (lue dans `father_house.js`, sa seule source) : bleu franc et reflets blancs entourés d'eau. L'eau du jeu coule dessous (courant de haut en bas) et reflète ; nénuphars, roseaux, barque et ponton restent peints ;
- deux morceaux debout, les herbes hautes du bas à gauche et le buisson du bas : posés à leur place, ils recouvrent exactement le sol d'où ils viennent ; triés par leur pied (le bas de l'image), le héros passe derrière. La case derrière le buisson devient praticable ;
- la lueur des trois vitres, ajoutée la nuit, sans bleu (une lueur qui s'ajoute ne retire pas le bleu du verre) ; deux lampes au pied de la façade, force 0,45 (posées dans la fenêtre, elles éclairaient la façade comme en plein jour) ;
- des canards sur la rivière, des feuilles qui volent, des lucioles la nuit. Essayés et retirés : les papillons (jaune pâle sur herbe jaune-vert, des taches carrées) et la fumée (la cheminée est coupée par le bord haut de l'image).
Moteur : une pièce peut porter `scene_part` (sa pièce de sol, son rôle `standing` ou `night`, sa place) ; `src/da/pieces.js` en fait `SCENE_PARTS`, `src/rendu/pose.js` les pose. Un bâtiment sans dessin ne pose que ses lampes.

Limites connues : les saules, les poteaux du ponton et le buisson aux fleurs blanches restent à plat — le héros ne peut pas aller derrière eux (cases fermées ou trop loin), un morceau debout n'y changerait rien. Sur une case des herbes hautes, le héros disparaît jusqu'au chapeau. La lumière est plate (l'heure teinte l'image). La page passe de 392 à 860 Ko.

Ne vaut plus si : Rodolphe veut cette maison redessinée au style du village, ou veut aller derrière la maison (il faudrait l'image de l'arrière).

**D14 — Les objets du village sont cernés de presque noir, leurs couleurs sont plus franches, et leurs ombres ont des tons intermédiaires. (17/12/2026, Rodolphe)**

Rodolphe trouvait le village « terne » et « géométrique » à côté de son image de la maison du père : les cagettes de l'épicerie sont « des blocs marrons » sans clous, et les volets sont pauvres. Mesuré le 17/12 au même nombre de points par case :

- nos cagettes avaient 14 couleurs et aucun point sombre, contre 81 couleurs et 14 % de points sombres pour sa caisse ;
- notre volet avait 14 couleurs, contre 38 pour le sien ;
- la vivacité de l'épicerie était de 0,33, contre 0,76 pour son image.

Il a choisi « Cerne + couleurs » parmi trois pistes. Pendant le travail, il a ajouté : « il faut augmenter le nombre de couleurs ».

Ce qui change, en un seul endroit pour tout le village (`art/kit/charter.py`) :

- **Le cerne.** Un contour est presque noir. C'est la couleur voisine, réduite au cinquième et tirée vers le violet (`OUTLINE_FACTOR` (0,2, 0,18, 0,28) ; avant, (0,45, 0,42, 0,6), « jamais noir »). Il ne cerne plus seulement la silhouette d'une pièce, mais chaque objet d'une façade : encadrements, volets, porte, lanterne, jardinières, cageots et chaque légume (`art/kit/house_parts.py`).
- **Les couleurs franches.** `ramp()` multiplie par `VIVIDNESS` = 1,3 l'écart de chaque ton à son canal le plus fort. La saturation est multipliée d'autant, sans changer la valeur ni la teinte.
- **Les tons intermédiaires.** `canvas.to_ramp` ajoute deux tons mêlés entre deux tons voisins de la rampe (`RAMP_SUBSTEPS` = 3). `rampe[i]` désigne toujours le même ton, donc les pièces qui nomment un ton gardent le leur.
- **Les objets redessinés.** Les cageots ont trois planches avec des jours sombres, des montants cloués, le fil du bois et une étiquette ; dedans, des choux, des carottes ou des pommes, un par un et chacun cerné. Les cageots alternent. Les volets ont des planches, des traînées de peinture, deux traverses claires, des pentures et la lumière qui tombe du haut.

Résultat : cagettes 90 couleurs et 29 % de points sombres ; volet 25 couleurs et 22 % ; vivacité de l'épicerie 0,43, de la maison rouge 0,78 (son image : 0,76). Le test `test_village_objects_are_outlined_vivid_and_detailed` tient ces seuils. Les mesures sont dans `bac-a-sable/art/MESURES.md` ; la planche est `bac-a-sable/essais/maison_du_pere/cerne_couleurs_avant_apres.png`.

Limites connues :

- l'herbe, les chemins et les pavés du moteur ne passent pas par la charte, donc ils n'ont pas changé : ce sont eux qui restent flous à côté des objets cernés ;
- la vivacité de l'épicerie reste loin de son image, parce qu'un mur blanc ne se sature pas ;
- nos cageots font quinze points de large, donc le cerne y pèse deux fois plus que sur sa grande caisse ;
- la page passe de 860 à 888 Ko, parce que plus de couleurs se compressent moins bien.

Ne vaut plus si : Rodolphe trouve le cerne trop lourd ou les couleurs criardes (ce ne sont que trois réglages de `charter.py`), ou si le village passe en images peintes par une IA d'images.

**D15 — Un jeu de tuiles est un catalogue réutilisable, rangé à part des cartes. (17/12/2026, Rodolphe)**

Rodolphe, le 17/12 : « Le but, c'est qu'on réutilise les tilesets. » Plus tard, il veut un créateur de carte, où l'on pose des chemins, des bâtiments et des objets décoratifs « déjà avec leurs propriétés physiques, type un lampadaire, ça fait de la lumière et ça a une ombre ». Il a dit que ce n'était pas encore la demande.

Ce que cela impose :

- **Le catalogue.** Un jeu de tuiles est un fichier à lui : `src/tilesets/<nom>.js` pour ce que le moteur en connaît, et `art/pieces/<nom>_*.py` pour les dessins. Il déclare :
  - ses sols peints (18 tuiles, 30 avec les coins, 80 avec les coins sur les bords : voir plus bas) ;
  - ses décors (herbes hautes, escaliers, pontons) ;
  - ses bâtiments ;
  - ses tuiles de falaise.
- **La carte.** Une carte (`src/biomes/<carte>.js`) ne dessine rien. Elle nomme le jeu de tuiles, puis donne sa grille de lettres et sa liste d'objets.
- **Une nouvelle carte du même chapitre** ne demande aucun dessin.
- **Les propriétés physiques** vont avec l'élément, dans le catalogue, et pas dans la carte : ce qui bloque, la lumière, l'ombre, le vent.

Cas qui l'a fait trancher : la maison du père (D13), une image entière posée comme sol. Elle n'était réutilisable nulle part, et Rodolphe l'a abandonnée le 17/12.

Limites connues :

- la place au sol d'un meuble (`l`, `h`) est encore écrite dans la carte ;
- la lumière des maisons non peintes est encore dans leur fiche.

Elles passeront au catalogue avec le créateur de carte.

Ne vaut plus si : une carte a vraiment besoin d'un décor unique (une scène de cinématique), qui peut alors être une pièce unique du catalogue, jamais un sol entier.

*Complément du 17/12, sols de la Côte d'Opale.* Rodolphe : « la diversité des blocs pleins sont pas assez diverses. C'est trop répété », puis « j'ai l'impression qu'il n'y a que deux types de sable ».

- **Les tuiles à coins.** Un sol peut déclarer `coins: true`. Chaque case pleine reçoit alors l'une de 16 tuiles. Chaque coin de la case porte l'une de deux matières, tirée par `hacher(x, y, 7)` sur le coin de la grille. Deux cases voisines partagent donc leurs coins, et leurs tuiles se raccordent sans couture. Avec `bords: true` en plus, les tuiles de bord ont aussi leurs coins : 80 tuiles. C'est le cas de la craie, dont les bandes de falaise font toutes deux cases de haut. Règle de tirage : `src/rendu/pose.js` (`matieresDesCoins`) ; noms des tuiles : `art/piece_index.py` ; dessin : `corner_tile` dans `art/kit/terrain.py`.
- **Deux tirages d'une même recette.** Les deux matières d'un sol sont deux tirages, à graines différentes, de la même recette de dessin : mêmes couleurs, mêmes réglages. Deux recettes différentes donnaient « deux types de sable ».
- **Peu de contraste dans la tuile.** Tout détail isolé dans une tuile reste peu contrasté, sinon il revient au même endroit à chaque tuile et dessine un quadrillage. Le fort contraste vient des objets que le moteur sème au hasard : coquillages, fleurs, touffes.
- **Le bruit qui glisse.** Un bruit lissé a une pente nulle sur les lignes de sa grille, qui tombent au même endroit pour toutes les graines. Éclairé, il fait des bandes plates toutes les 32 points. `noise_2d(..., drift=True)` et `fbm(..., drift=True)` décalent cette grille selon la graine. Le bruit point par point ne glisse pas, car l'interpolation effacerait ses grains rares.
- **Plus de couleurs sans plus de bruit.** `to_ramp` et `to_ramps` prennent `substeps`, des dégradés plus fins. C'est ce qui porte les sols au-dessus de 60 couleurs.

Coût : la page passe de 888 Ko à 1 691 Ko, surtout à cause des 80 tuiles de craie (266 Ko) et des 90 tuiles des trois sols. Aucun budget de poids n'est fixé, faute d'une mesure du chargement sur l'iPad.

Limites connues :

- deux matières seulement par sol : sur une grande étendue, l'œil peut encore retrouver un motif ;
- les pavés n'ont pas de coins (`cobble_square`, 18 tuiles) ;
- le chemin et le sable restent proches en teinte, et c'est la lumière qui les sépare.

Ne vaut plus si : Rodolphe trouve encore les sols répétés à l'échelle du jeu (alors trois matières, ou des tuiles de 2 × 2 cases), ou si le poids de la page gêne le chargement sur l'iPad.

*Complément du 17/12, le jeu de tuiles complet de la Côte d'Opale.* Rodolphe : « il nous faut tout les tilsets COMPLETS et niquel ».

- **Tout ce qui est peint passe le seuil de 60 couleurs, test à l'appui.** `test_opal_pieces_have_sixty_colours` (`art/test_build.py`) compte les couleurs de chaque élément du jeu de tuiles. Il couvre les pièces de la côte, les 11 maisons et le phare de la carte, et toutes les pièces des trois modules d'intérieur, sols et murs compris. Les petites pièces semées (fleurs, coquillages) se comptent par famille.
- **La finition des petits objets.** `kit/finish.py` (`finish`) réchauffe le haut d'un objet, refroidit son bas et assombrit le contact au sol. Elle s'applique avant le cerne. Elle a fait passer le réverbère, les cagettes, les tonneaux, le banc, la pompe et la rambarde du ponton de 21–49 couleurs à 99–277.
- **Le phare est une pièce peinte** (`art/pieces/opal_lighthouse.py`). Ce n'est plus une maquette grise. Sa lanterne est une lampe (`lamp=`).
- **Des décors de catalogue.** `opal_tree` (trois arbres), `opal_buckthorn` (argousier) et `opal_pier` (ponton, `pont: { tuile, rambarde }`) sont dans `src/tilesets/opal_coast.js`. Les arbres bordent la carte (`hors`).
- **Le jeu de tuiles des intérieurs.** Il est réutilisable par toutes les maisons du chapitre : `src/tilesets/house_interior.js` pour le catalogue, `art/pieces/interior_room.py`, `interior_furniture.py` et `workshop_furniture.py` pour les dessins.
  - Un sol d'intérieur déclare `carreaux` (quatre carreaux qui se raccordent dans n'importe quel ordre, tirés par `hacher(x, y, 5)`) et `seuil` (le carreau sous la porte, avec un paillasson).
  - Un mur déclare `faces`, trois faces tirées par `hacher(x, 0, 6)` pour le fond de la pièce.
  - La carte nomme ce sol et ce mur dans sa légende.
  - Un meuble `mural: true` est accroché au mur du fond : il ne porte pas d'ombre.
  - Le genre `tapis` se pose à plat, et on marche dessus : les règles ne le voient pas.
  - Le rendu est dans `src/rendu/pose.js`. Sans motif peint, le moteur garde son plancher et sa cloison.
- **L'index des pièces s'écrit sans espaces** (`art/build.py`, `separators`). C'est ce qui le garde sous les 10 000 octets de `test_index_is_small` (8 782 octets avec les intérieurs).

Coût : la page passe à 2 162 Ko. Aucun budget n'est fixé, faute de mesure sur l'iPad.

Limites connues :

- les murs de côté des intérieurs ne sont pas dessinés, la pièce flotte sur le noir comme avant ;
- l'escalier du phare monte au plafond sans mener nulle part : l'étage de la lanterne n'existe pas encore ;
- une salle se meuble encore à la main dans la carte, cases comptées.

Ne vaut plus si : Rodolphe veut des intérieurs vus d'un autre angle (murs de côté, profondeur), ou si le créateur de carte prend la pose des meubles.

**D16 — Les personnages sont des pièces peintes, tirées d'une maquette en volumes vue de quatre côtés, et le moteur choisit leur image d'après leur mouvement. (17/12/2026, Rodolphe)**

Rodolphe : « Ce que j'aimerais maintenant, c'est qu'on travaille les personnages. […] Les animations de déplacement […] Avoir quelque chose de qualité professionnelle. »

- **Une maquette, quatre vues.** `art/kit/figure.py` pose une maquette en volumes : capsules pour les membres, ellipsoïdes pour la tête, tronc évasé pour le manteau. La maquette se règle par un corps (`Body`), une tenue (`Outfit`) et une pose (`Pose`). Elle est projetée vers le sud, le nord, l'ouest ou l'est, puis peinte avec la charte : lumière enveloppée et rebond du sol (`lighting`), reflet froid du ciel sur le bord à contre-jour, trait intérieur entre deux matières, cerne violet, ombre de contact. Le ciré et le caoutchouc brillent (`GLOSSY`).
- **Les poses sont des données.** `art/kit/gait.py` les définit.
  - Marche : 8 images pour deux pas.
  - Course : 8 images, appui 36 % donc un temps de vol.
  - Repos : 4 images de respiration où la tête et les mains suivent la poitrine avec une image de retard.
  - Clignement : 1 image. Saut : 4 images. Choc : 2 images. Pêche : 1 image.
  - Le chapeau et le sac traînent derrière le corps (`lagged`).
- **Une image est une pièce.** Elle se nomme `<personnage>_<direction>_<animation><numéro>`, par exemple `heros_e_walk3`, et elle a son relief. `art/pieces/characters.py` donne les tenues : le héros a 7 animations, chaque habitant a le repos et le clignement.
- **L'index n'a qu'une entrée par personnage** : `{"figure", "poses", "l", "h", "ax", "ay", "canne"}`. La règle qui en déduit les noms d'images existe deux fois, dans `art/piece_index.py` (`figure_frame_names`) et dans `src/da/pieces.js`. `art/build.py` vérifie que les noms déduits sont ceux des images peintes.
- **Le moteur choisit l'image** (`src/da/figures.js`, `figureFrame`).
  - Marche et course : d'après la distance parcourue (parité du compteur de pas + avancée du pas), jamais d'après l'horloge.
  - Saut et choc : d'après l'avancée du mouvement.
  - Repos : d'après l'heure, avec un décalage propre à chaque habitant (`figureSeed` de son id).
  - Le bout de la canne vient de l'index (`FIGURES.heros.canne`).
  - Un nom sans images peintes garde l'image unique d'avant (`<nom>_<direction>0`), comme la bestiole marine.
- **L'ancien dessin vectoriel des personnages est retiré** : `TENUES`, `BOUT_CANNE` et `personnage()` de `src/da/motifs.js`, ainsi que `tenue()` de `src/biomes/registre.js` et ses quatre appels.
- **La côte a ses tenues** : récupérateur, mécanicien, vieille dame. Le mineur et le forestier ne portent plus d'habitants de la côte, sauf le jardinier.
- **La planche s'élargit par paliers de 16 cases** au-delà de 8 192 points de haut (`HAUTEUR_MAX`, `src/da/habillages.js`). Une planche qui ne change pas de largeur garde la place de chaque pièce. La référence `foret-peinte-10h` de `check_relief` a été reprise : ses 4 030 points d'écart tenaient tous dans le héros et son reflet.

Coût :

- 272 images de 64 × 64 points (112 pour le héros, 20 pour chacun des 8 habitants), de 295 à 466 couleurs chacune, 927 Ko avec leur relief ;
- la page passe de 2 162 à 3 452 Ko ;
- l'index passe à 9 667 octets, pour un plafond de 10 000.

Limites connues :

- les jambes sont courtes face à la vitesse du jeu (une case en 0,27 s), donc les pieds glissent sur le sol, surtout de profil ;
- les habitants n'ont que le repos, car ils ne se déplacent pas encore ;
- le relief des personnages n'est pas jugé par un contrôle à part.

Ne vaut plus si :

- un habitant doit marcher : il faudra des images de marche par tenue, soit 112 images au lieu de 20 ;
- l'index dépasse son plafond : il faudra relever le plafond après mesure ;
- Rodolphe veut des personnages dessinés à la main, ou plus grands qu'une case et demie.

**D17 — Le jeu continue dans un dépôt propre, `bmc-jeu/`, qui ne garde que la Côte d'Opale ; le bac à sable devient une archive. (17/12/2026, Rodolphe)**

Rodolphe : « clean le toolset code d'Opal et puis mettre ça dans un dossier proprement » ; « Tu peux retirer Moria,
Profondeur, Forêt, Jungle, The Shire, Maison du Père et 14-12. […] tout ce qui est rétro, peinte, automne » ;
« reconstituer […] en copiant dans le nouveau dossier uniquement ce qu'on a besoin et de rejouer uniquement dans […]
le nouveau dossier ».

- **Copié, pas déplacé.** `bmc-jeu/` reçoit le moteur, le jeu de tuiles de la côte et le générateur. `bac-a-sable/`
  reste tel quel, en archive, à deux exceptions près, toutes deux déplacées avec un renvoi d'une ligne à l'ancienne
  place :
  - ce registre (venu de `projet-l/.claude/`) ;
  - la conception du village (`docs/conception/`), que la carte cite.
- **Retiré** :
  - les biomes Moria, Profondeurs, Forêt, Jungle et The Shire ;
  - la maison du père (D13) ;
  - la carte du 14/12 et son empreinte (D5), le voyage entre biomes ;
  - les directions artistiques Peinte, Rétro et Automne : il ne reste que Pixel HD ;
  - le mineur ;
  - les essais, et les fichiers de réglage qui servaient aux essais.
- **Options du moteur retirées.** Elles n'étaient plus lues par la côte, ou ne faisaient rien en Pixel HD :
  - l'échelle et le décalage au hasard des décors (`ech`, `jeu`) ;
  - le ponton vertical, les parois, les pieds et les faces de rocher ;
  - `releve`, `sousDecor`, `haute` ;
  - le zoom, le souterrain, l'ombre douce et l'ombre tramée ;
  - la cadence de l'eau, le gouffre.
- **Gardé exprès** :
  - les réglages `pixelNet` et `eauPaliers` : ce sont ceux de Pixel HD ;
  - toutes les rampes de couleurs : le pinceau ramène chaque point d'un dessin du moteur à la plus proche de *toutes*
    leurs couleurs, donc en retirer une change l'image.
- **Les cartes faussées** (`CARTES_FAUSSES`) quittent le moteur pour le rejeu (`outils/replay.mjs`). Six cartes
  faussées sur le village, chacune nommant sa faute.
- **Ce qui a changé, prouvé** :
  - Les cases autour d'un intérieur ont un sol nul au lieu de « cloison ». Cela change 22 relevés du rejeu sur
    15 796 et aucun point de l'image : l'intérieur de l'épicerie est identique au point près.
  - La planche d'images passe de 640 × 5 368 à 576 × 3 992 points, et toutes ses pièces y changent de place. Les 31
    pièces immobiles du dehors rendent la même image au point près. Les 12 qui ondulent au vent changent de 84 à 140
    points sur 967 600 selon la scène (écart moyen 0,013 niveau au plus) : c'est le point voisin de la planche, déjà
    décrit dans le contrôle du relief (D11).
- **Contrôles propres au dépôt** (commandes dans `README.md`), avec des références neuves prises dans le dépôt :
  - le rejeu (empreinte `5135ec007ed9e0cb`) ;
  - le relief (quatre scènes de la côte, `outils/references/relief/`) ;
  - les pièces, la promenade du village et le catalogue.
- **Le catalogue du jeu de tuiles** est une page : `outils/catalogue.py` → `dist/catalogue.html`. Il refuse de se
  fabriquer si une pièce n'est rangée dans aucun onglet. *(Remplacé le soir même par D18 : le catalogue s'ouvre dans
  la page du jeu, depuis l'Atelier.)*

Ne vaut plus si : on rouvre un autre biome ou une autre direction artistique. On le reprend alors dans l'archive
`bac-a-sable/`, rangée dans `projet-l/archives-2026-12-17.tar.gz` avec `bmc_squelette/` le soir même (choix de Rodolphe : un fichier
compressé plutôt qu'une suppression ; contenu vérifié par décompression, 3 696 entrées identiques). Il entre par les
registres (`BIOMES`, `TERRAINS`, `MOTIFS`) sans toucher au moteur (D4, D5).

**D18 — L'Atelier est le tableau de bord du développement ; le catalogue du biome s'y ouvre, dans la page du jeu. (17/12/2026, Rodolphe)**

Rodolphe : « garder ce petit bouton atelier dans BMC jeu, puisqu'on est encore en phase de développement. Celui-ci
va pouvoir nous permettre de voir le catalogue lié à notre map, gérer l'heure […] avoir aussi la position du joueur
en X, Y et Z […] ou s'il est dans une maison. »

- **La position du joueur.** X, Y : sa case sur la grille de sa carte, les coordonnées de `src/biomes/*.js`. Z : son
  étage. Le lieu : « Dehors » ou « Dans une maison », puis le nom de la carte. Calculée par `playerPosition`
  (`src/app/ui.js`).
- **Le catalogue** est celui du biome où se tient le joueur. Il s'ouvre par-dessus le jeu : sur « Sols » dehors, sur
  « Intérieurs » dans une maison. Tant qu'il est ouvert, le jeu s'arrête : ni pas, ni image, ni clavier. « Fermer »
  ramène à l'Atelier, la partie là où elle était.
- **Une seule source par chose.**
  - Les onglets et la place des pièces : `outils/catalogue.py` (`layout()`). L'assembleur les met dans la page, dans
    le bloc `catalogue-layout`, sans image.
  - Les images : celles du jeu (`PIECE_IMAGES`), donc aucun octet d'image en plus.
  - L'assemblage s'arrête si une pièce fabriquée n'a pas d'onglet, ou si une pièce du catalogue n'a pas d'image dans
    le jeu.
- **La page autonome `dist/catalogue.html` disparaît.** Deux visionneuses auraient divergé.
- **L'Atelier tient sur l'écran de l'iPad sans défiler** : 696 points de contenu pour 744 en paysage. Le Vérificateur
  s'y résume en une ligne quand toutes les cartes sont acceptées ; le détail ne s'affiche que pour une carte refusée.
- Contrôle : `outils/check_catalogue.js`.

Écartés :
- un lien vers une page catalogue à part : il ne marche pas dans le fichier envoyé sur l'iPad, et l'aller-retour perd
  la partie ;
- un Atelier sur deux colonnes en paysage : il cacherait le héros, au centre de l'écran.

Ne vaut plus si :
- le jeu sort de la phase de développement : l'Atelier quitte alors la page du joueur ;
- un biome a besoin d'un catalogue par carte plutôt que par biome.

**D19 — Le marais audomarois se fabrique par un plan de masse écrit à la main et un générateur ; la carte fine est une donnée, pas du code. Le jeu démarre dans le marais. (18/12/2026, Rodolphe)**

Rodolphe : « ok vas-y, on part sur le plan de masse » ; puis, le cahier des charges complété (`docs/conception/2026-12-18-marais-audomarois.md`) : « Go full autonomie tu as tout ce qu'il faut ne me dérange pas ».

- **Le plan de masse** (`art/maps/marsh_plan.py`) est la seule source de la carte : une grille grossière de 50 × 50 lettres (une lettre pour 4 × 4 cases), les tracés (chemins, canaux, pontons) par leurs points de passage, les objets posés à la main (bâtiments, portes, lieux, départ).
- **Le générateur** (`art/maps/generate.py`, numpy) en tire la carte fine de 200 × 200 cases dans la grammaire de D1 : grille de lettres, légende, objets, zones. Il est déterministe : le même plan donne la même carte, octet pour octet. Il écrit `art/out/maps/marsh.json`, l'image du plan `art/out/maps/marsh.png` et ses chiffres `art/out/maps/marsh-stats.json` ; tous trois sont fabriqués, non suivis.
- **Une retouche se fait dans le plan**, jamais dans la carte fine, puis on relance.
- **La carte fine entre dans la page en bloc de données** (`map-data`), par l'assembleur, comme le catalogue (D18). Le registre la lit (`MAP_DATA`, `src/biomes/registre.js`) ; le fichier du biome (`src/biomes/marsh.js`) ne garde que ses réglages. Une carte sans grille n'est pas enregistrée : la page marche sans le marais.
- **Les règles de jouabilité** (cahier, « Les règles qui gardent la carte jouable ») sont des tests du générateur (`art/maps/test_generate.py`) ; le vérificateur du jeu relit aussi la carte.
- **Le jeu démarre dans le marais** : la Côte d'Opale n'est plus le biome de départ (D10). Pendant le développement, l'Atelier mène d'un biome à l'autre.
- **La Côte d'Opale ne bouge pas** : le rejeu ne joue que ses cartes et garde son empreinte `5135ec007ed9e0cb` (D5, D17).
- **Le moteur à l'échelle de 200 × 200** (lot 0) : le sol est rangé par carrés de 16 × 16 cases et une image ne dessine que les carrés à l'écran, couche par couche (l'ordre de recouvrement des sols ne change pas) ; les décors, les arêtes d'ombre et les pontons se lisent par fenêtre. `src/rendu/carres.js`.

Écartés : la carte écrite lettre par lettre (40 000 cases, chaque retouche de forme à la main) ; un éditeur de carte sur l'iPad (un outil entier avant la première carte).

Ne vaut plus si : un éditeur de carte arrive et la carte se retouche à la main case par case ; ou la carte fine doit porter des choses que le plan ne sait pas dire (alors le plan s'enrichit, la carte fine reste générée).

**D20 — Les sols du marais ont 32 carreaux pleins « à parité » : jamais deux carreaux pleins pareils côte à côte. (18/12/2026, cahier du marais)**

Le cahier du marais (« La variété des surfaces planes ») demande 16 carreaux pleins par sol, 32 pour les cinq plus vus,
et qu'aucun carreau plein ne soit posé à côté du même.

- **Un sol à parité** (`{"coins": true, "parite": true}` dans l'index) garde les 14 carreaux de bord d'un sol à coins
  (D15) et a 32 pleins : `15_<k>_<p>`, k les matières des quatre coins (0 à 15), p la parité de la case (x + y) & 1.
  Deux cases voisines (nord, sud, est, ouest) n'ont jamais la même parité : leurs pleins diffèrent toujours.
- **Les deux parités d'un plein ont le même cadre** (3 points le long de chaque bord) : elles se raccordent à tous
  leurs voisins comme un plein à coins. Elles ne diffèrent qu'au cœur du carreau, par des détails (cailloux, fleurs,
  traces, flaques) tirés pour chaque (k, p) : la parité ne dessine pas de damier.
- **Côté code** : `art/piece_index.py` et `src/da/pieces.js` (les noms), `art/kit/terrain.py` (`details`),
  `src/rendu/pose.js` (le choix du plein). Les sols de la Côte d'Opale ne changent pas.

Écartés : 32 pleins tirés au hasard (deux voisins identiques restent possibles, environ une case sur deux cents) ;
trois matières par coin (81 pleins par sol, le triple du poids pour une variété que les détails donnent déjà).

Ne vaut plus si : un sol a besoin d'une variété orientée (un dessin qui suit le sens d'une rue) que la parité ne sait
pas porter ; ou le poids de la page force à revenir à 16 pleins.

*Amendement (18/12/2026, lot 2, zone témoin)* — **le plein sans matière a 4 tirages par parité** : `15_0_<p>`, p de 0
à 7, p = parité + 2 × tirage (le tirage : hasard de la case). Sur un ruban d'une ou deux cases (chemin, berge, rue,
ponton), aucun coin n'est entouré de pleins : tous les pleins y sont `15_0`, et la parité seule n'en donnait que deux,
en damier — mesuré sur la carte : 83 % des pleins de berge, 39 % des pleins de chemin ; vu sur la capture (les mêmes
traces d'oiseau toutes les deux cases). Un sol à parité a donc 38 pleins. Le nombre de tirages est écrit dans l'index
(`"parite": 4`, `piece_index.PLAIN_DRAWS`), lu par le moteur. Écarté : des décalcomanies posées par le moteur
(variété sans limite, mais une couche et un dessin de plus à chaque case).

*Amendement (18/12/2026, lot 2, T10)* — **une humeur est une variante d'un sol, posée par plaques sur lui**
(`humeurDe` dans `src/tilesets/`). Le cahier veut qu'une grande surface change d'humeur par plaques sans marche entre
elles (une prairie fleurie ici, fauchée là). Une case d'humeur porte aussi son sol de base : il est peint dessous sans
bord (`src/rendu/pose.js`, `groundLayers`), et l'humeur s'y fond par un seuil brouillé point par point, sans liseré ni
ombre (`art/kit/terrain.py`, `mood_cover`). Une humeur est déclarée après son sol (`registre.js` refuse l'inverse).
Une humeur faite de pièces entières (dalles, plaques craquelées) peint son sol de base dessous : là où une pièce
manque, le bord du carreau est celui du sol de base, que voit le voisin. Le générateur partage la surface par des
bruits doux, en plaques de 9 cases au moins (`art/maps/soils.py`, `MOODS`, `test_moods_are_patches`).
Écarté : une transition peinte entre chaque paire de sols (14 carreaux par paire, et chaque paire à dessiner).
Ne vaut plus si : deux humeurs d'un même sol doivent se toucher avec un bord visible (une haie, une clôture) — c'est
alors un décor, pas une humeur.

*Amendement (18/12/2026, relecture du lot 2)* — **ce que la relecture a changé à l'humeur et aux rubans.**
- *La relation est écrite une fois* : dans la pièce (`terrain_pieces(..., mood_of=base)`, `art/kit/terrain.py`). L'index
  la porte (`"humeurDe"`), le moteur la lit dans `PIECE_INDEX` (`registre.js` refuse un `humeurDe` écrit dans un jeu
  de tuiles), le générateur aussi (`soils.py`, `piece_index.moods`). Test : `test_mood_relation_is_written_once`.
- *Une humeur ne peint jamais son sol de base* : elle prend les poids de coins de ce sol (même graine) et ne descend
  jamais sous son seuil (`mood_cover(..., floor)`) ; une humeur faite de pièces (dalles, plaques) ne peint que ses
  pièces, la base est posée dessous par le moteur. Peindre la base dessous mettait le bord de la base (terre qui
  s'effrite, vase gorgée) au milieu de l'humeur. Tests : `test_moods_stay_inside_their_base`,
  `test_mood_edges_are_cut_from_the_full_tile` (tous deux rouges sur l'ancien dessin, prouvé par mutation).
- *Un pavé à cheval sur deux carreaux est entier ou absent des deux côtés* (`marsh_paving.laid`) : un morceau qui
  franchit un bord est jugé sur ce bord, aux seules rangées où il le franchit ; un morceau qui en franchit deux, sur
  le coin qu'ils partagent. L'ancien jugement coupait des pavés en deux au raccord, cour comprise
  (`test_stones_are_whole_across_seams`, rouge sur l'ancien jugement).
- *Ce qui revient à chaque case a peu de contraste* : l'image moyenne des pleins (au poids de leur fréquence sur la
  carte), floutée sur 7 × 7 points, a un contraste d'au plus 9 pour un sol naturel, 12 pour un pavage irrégulier ;
  les motifs réguliers (dalles, rues, place, briques, planches) n'ont pas de plafond (`test_marsh_grounds_hide_the_grid`).
  Le contraste fort va aux détails, qui changent d'un plein à l'autre. Écarté : des plaques portées par la matière
  des coins — vu sur l'aperçu, elles dessinent des carrés alignés sur la grille.
- *Un sol en ruban a au moins deux cases de large* : berge à 2 ou 3 cases de l'eau, sol de roselière à 2 cases des
  roseaux, talus à 2 cases du mur, et les bouts qui ne touchent aucun coin plein rendus à leur sol
  (`soils.with_full_corners`). Sur un ruban d'une case, les quatre carreaux de chaque case sont des bords : ni
  parité ni détails (`test_narrow_soils_get_full_tiles`, au moins 70 % des cases touchent un coin plein).
Ne vaut plus si : le moteur pose des décalcomanies (des plaques posées à des places tirées, hors de la grille) —
les plaques pourraient alors revenir dans le fond.

**D21 — L'eau d'une case vient de son sol : un sol d'eau porte son style, la carte porte le courant de chaque case. (18/12/2026, cahier du marais, lot 3)**

Le cahier veut huit eaux reconnaissables dans un même biome (mare claire, étang, canal, fossé, lentilles, eau trouble,
source, fossés de la ville) et une eau qui coule du nord-ouest au sud-est en suivant les canaux. Jusqu'ici l'eau
prenait son style au biome (une seule eau par biome) et son courant à la zone de pêche (une bande de 8 cases).

- **Un sol d'eau** est déclaré par un jeu de tuiles avec `waterSoil(nom, { profond, eau })` (`src/biomes/registre.js`) :
  il est liquide, du type « eau calme » ou « eau profonde », et son style `eau` (couleurs peu profonde et profonde,
  clarté, écume) remplace celui du biome. Les sols `eau` et `eau_profonde` du moteur n'ont pas de style : la Côte
  d'Opale garde celui de son biome, rien n'y change.
- **Le courant de chaque case** est une donnée de la carte, écrit comme la grille : `courants: { legende, grille }`,
  une lettre par case, la légende donnant `[x, y, remous]` (cases par seconde ; « . » : l'eau dort). Le générateur
  le calcule (`art/maps/waters.py`) ; `src/core/carte.js` le pose sur les cases ; `src/rendu/pose.js` le préfère au
  courant de la zone de pêche, qui reste pour les cartes écrites à la main.
- **Le moteur ne nomme aucune eau** (D17) : il lit le style et le courant ; les noms sont ceux du jeu de tuiles.
- **Le style porte aussi cinq réglages de 0 à 1** (relecture du lot 3) : `miroir` (le ciel, les nuages et les décors
  du bord s'y reflètent), `herbier`, `lentilles`, `bulles`, `flotte` (`src/rendu/shaders.js`, FS_EAU). Absent, un
  réglage vaut 0 : la mer de la côte, qui n'en déclare aucun, garde exactement son image (check_relief). Un décor ne
  se reflète que dans une eau à miroir (`src/rendu/pose.js`), et un motif peut refuser son reflet (`reflet: false`).
- **Une fontaine est un décor dont la pièce déclare son jet** (relecture du lot 3) : sa lèvre, ses coupes, la bouche
  du jet, en cases, écrites une fois dans la pièce (`spout`, art/pieces/marsh_fountain.py) et passées par l'index
  (`jaillit`, `PIECE_SPOUTS`) ; le jeu de tuiles ne les recopie pas (test_build). `src/app/ambiance.js` en sème les
  gouttes et les rides quand elle est à l'écran ; l'eau de son bassin reste le style de son sol.
- **Une eau qui ne déclare rien qui flotte n'a rien qui flotte, pas un point** ; ce qui flotte et les lentilles passent
  d'une couche du courant à l'autre chacun à son heure, jamais toute la nappe ensemble (outils/check_water_shader.js,
  qui rend les fonctions mêmes de FS_EAU).

Écartés : un style d'eau par zone de pêche (les zones sont des rectangles grossiers, une mare et son canal s'y
mêlent) ; le courant tiré à la volée des tracés de canaux par le moteur (la carte fine est une donnée, D19 : le moteur
ne relit pas le plan).

Ne vaut plus si : une eau doit changer d'aspect sans changer de sol (une crue, la nuit) — le style viendrait alors
d'un état du monde, pas du sol.

**D22 — Le décor d'une case peut venir d'une couche à part de la carte, comme son courant. (18/12/2026, cahier du marais, lot 4)**

Le marais porte vingt végétaux, trois ouvrages de bois et six légumes, posés case par case par le générateur
(art/maps/flora.py). Les écrire dans la légende demanderait une lettre par couple (sol, décor) : l'alphabet n'y suffit
pas, et la légende deviendrait illisible.

- **Une carte peut porter `decors`** : une légende (lettre → nom de décor) et une grille, une lettre par case, « . »
  pour une case qui garde le décor de sa légende — la même grammaire que `courants` (D21). `src/core/carte.js` la lit :
  le décor de la couche remplace celui de la légende, et son type fait celui de la case (un décor « mur » bloque).
- **Le générateur ne pose une plante qui bloque que là où elle ne coupe aucun passage** (can_block : ses voisins
  praticables restent reliés autour d'elle), jamais sur un chemin, une rue, un ponton, ni devant une porte, un lieu,
  le départ ; le praticable reste atteint à 100 % (art/maps/test_generate.py).
- **Le sens d'un ouvrage de bois est une donnée de la carte** : le générateur, qui connaît la tangente de chaque route
  et le sens de chaque ponton de pêche, écrit `…_eo` pour une planche qu'on traverse d'est en ouest
  (art/maps/flora.py, board_directions) ; un pont est un seul ouvrage, du sens du plus long côté de son cadre. Le
  motif couché (`pont.couche`) porte la tuile et la rambarde couchées ; `src/rendu/pose.js` pose la rambarde
  couchée au nord et au sud, debout à l'est et à l'ouest, et seulement face à l'eau (la case voisine a un sol
  liquide et n'est d'aucun ouvrage) : une rambarde ne barre jamais un chemin (amendé après la relecture du lot 4 :
  « où l'ouvrage s'arrête » en posait 279 face à la terre, dont une clôture à la porte est ; outils/check_works.js
  le contrôle sur toute la carte). Le moteur ne devine pas le sens : compter les suites de cases échoue sur un pont de deux cases
  de large ou sur un coin de route élargi (outils/check_works.js).
- Les cartes écrites à la main (la côte) n'ont pas de couche : rien n'y change.

Écartés : une lettre de légende par couple (sol, décor) (l'alphabet s'épuise : 31 lettres libres pour plus de 60
couples) ; le sens d'un ouvrage deviné par le moteur (essayé : les ponts larges et les coins se posaient de
travers) ; des objets « meuble » pour chaque plante (un objet par case, des dizaines de milliers d'objets, et un meuble
bloque toujours : une plante sur l'eau ou qui se traverse ne pourrait pas en être un).

Ne vaut plus si : un décor doit changer en jeu (une plante coupée, un potager récolté) — il deviendrait un état du
monde, pas une donnée de la carte.

**D23 — Le marais se range : un seul pavé en ville, des ouvrages droits, une flore clairsemée. (18/12/2026, Rodolphe en jouant la carte, lot 4 bis)**

Rodolphe a joué la carte à la fin du lot 4 (docs/conception/2026-12-18-marais-avis-lot4.md) : « trop de mélange, très
brouillon », « il faut rationaliser tout ça ». Ce qui en découle, et que le code cite :

- **Un seul pavé dans la ville** : les pavés irréguliers (`marsh_yard`, choisi par Rodolphe sur planche) dans toutes
  les rues, ruelles et cours ; la place garde son éventail (`marsh_square`), la fontaine sa rosace, le pied des murs
  son talus. Les pavés en rangs (`marsh_street`) et les dalles (`marsh_slabs`) restent au catalogue, hors de la carte.
- **Un ouvrage de bois est droit** : un platelage a 2 cases de large et tourne à angle droit ; un pont est un
  rectangle en travers de son canal ; un ponton de pêche part droit de la rive et finit par une plateforme ; aucun
  ouvrage ne touche un ouvrage d'une autre sorte. Le plancher d'un platelage est d'un seul tenant (ses longerons
  seulement sur ses bords dehors).
- **Les garde-corps sur les ponts seulement** (mon choix, Rodolphe n'a pas tranché : « pourquoi il y a des
  rambardes ? ») : les pontons et les platelages sont des planches nues au ras de l'eau.
- **Une flore clairsemée** : les nénuphars en petits groupes épars posés de travers (4 à 5 % de l'eau calme, jamais
  à moins de 2 cases d'un potager) ; les roseaux et les hautes fleurs en touffes aux bords défaits ; la densité de
  (122, 146) pour modèle ; autour des mares, une bordure d'herbe verte.
- **La berge du Watergang** (les grands canaux) : une bande d'herbe rase de 2 cases, continue, où l'on marche.
- **La berge des grandes mares** (Rodolphe, 18/12, après le lot 4 bis, à cocher : « toutes les grandes mares ») : chaque
  mare de plus de 40 cases d'eau a, elle aussi, sa berge fauchée de 2 cases qu'on longe, reliée par un sentier fauché
  si les roseaux l'enferment (art/maps/shores.py). Elle prend les roseaux de la rive : les roselières passent de 16 à
  13 % de la carte (le cahier en visait environ 20 %) ; les îlots de roseaux au milieu de l'eau restent. L'herbe rase
  reste nue ; ses bords fleurissent (hautes fleurs du côté de la terre, sagittaires et butomes dans l'eau du bord).
- **La gadoue a un sens** : humide au cœur et au bord de l'eau, craquelée sur son pourtour sec, puis la terre d'à côté.
- **Précisé à la relecture du lot 4 bis** : le bout d'un ponton de pêche regarde le large, un dessin par sens (la
  poutre de tête et l'échelle du côté de l'eau ; aucun longeron entre deux planchers de la plateforme) ; la berge
  brune ne borde que les canaux et les roseaux (autour d'une mare seule, la prairie va jusqu'à l'eau) ; « clairsemée »
  se compte dans toute fenêtre de 8 × 8 cases, où qu'elle tombe : au plus 3 espèces d'accent sur la terre, 2 sur l'eau.

Écartés : garder les cinq pavages du cahier (rue, place, ruelles, cours, quais) — Rodolphe : « c'est un village ou
c'est une ville ? il faut de la cohérence » ; une rambarde de corde tenue par un pieu à chaque bout (proposée, non
retenue faute de réponse ; elle reste possible).

Ne vaut plus si : Rodolphe redemande des rues différenciées (le lot 5 peut rouvrir les seuils et les quais, d'une
seule pierre).

**D24 — Le potager est une parcelle travaillée, cernée d'un fossé net. (18/12/2026, Rodolphe en jouant la carte, avis 19 et 20)**

Rodolphe : « le contour des potagers, j'aime pas du tout les planches ; il nous faudrait quelque chose de plus mode
fossé qui départage bien » ; « un joli contour de la terre, même à gauche de la maison, comme si ça avait été
travaillé » ; les nénuphars du bord « passent au-dessus de la terre du potager » ; « on pourrait marcher [sur les
légumes], il va falloir pouvoir les cueillir ». Ce qui en découle, et que le code cite :

- **Le fossé départage** : deux cases d'eau tout autour, nues (ni planche, ni nénuphar, ni morène, ni plante dressée).
  Dedans, l'allée d'herbe rase d'une case qui fait le tour de la terre ; dehors, une berge d'herbe rase d'une case, qui
  le sépare du marais (l'eau, les roseaux, le bois, la gadoue y deviennent pré fauché ; un canal, un chemin, un ouvrage
  restent ce qu'ils sont).
- **On passe le fossé à pied sec** : une levée de terre de 2 cases, droite, en travers, face à l'allée ; jamais de
  planches (la passerelle des fossés quitte la carte et le jeu de tuiles). Un chemin qui longeait le fossé est rendu à
  l'eau.
- **La terre est coupée net** : un rectangle au milieu de l'allée, moins l'abri et son liseré d'herbe ; son bord suit
  la case, droit, avec une lèvre de terre retournée, et elle est posée par-dessus l'herbe (src/tilesets/marsh.js) :
  c'est elle qui dessine le contour. Sous l'abri et autour de lui, de l'herbe, jamais de terre à nu.
- **Les légumes se traversent** (type `sol`) : on marche dans les rangs ; ils pourront se cueillir (un lot à venir).
- **Rien de plat ne flotte contre une rive** : nulle part un décor posé à plat sur l'eau (nénuphar, morène) n'a de la
  terre parmi ses 8 voisines — le bord d'une terre déborde sur la case d'eau voisine (art/pieces/marsh_earth.py,
  `PATH_REACH`), le décor passerait dessus.

Écartés : redessiner les passerelles (c'est la planche elle-même qu'il refuse) ; une bordure de planches ou de plessis
(l'osier tressé des potagers) — le plessis reste à lui montrer sur planche ; un potager plus grand (les fossés de 14 ×
12 cases tiennent entre les routes du plan ; l'allée prend sur la terre : 32 cases cultivées environ sur 80).

Ne vaut plus si : la cueillette (lot à venir) demande un potager qui change en jeu ; Rodolphe veut des potagers qu'on
n'atteint qu'en barque.

**D25 — Un rempart est fait de pièces hautes posées case par case, comme un bâtiment, et non d'un sol peint. (18/12/2026, lot 5, mon choix)**

Le cahier voulait que les remparts reprennent la mécanique de la falaise de craie (un sol peint qui dessine sa face
dans sa case). Un sol ne dessine que dans sa case : sur un mur de 2 cases d'épaisseur, sa face ferait au plus
2 cases, à peine plus haute que le héros (53 points), comme un muret. La charte a déjà la réponse : « l'image d'un
bâtiment déborde vers le haut de son emprise ». Ce qui en découle, et que le code cite :

- **La courtine** (un mur droit d'est en ouest) : sur chaque case de son rang sud, une colonne d'une case de large et
  de 5 de haut (art/pieces/marsh_ramparts.py) : sa face de brique, de 3 cases (`WALL_FACE_CELLS`), qui sort de l'eau
  sur un cordon de pierre, puis son dessus, le chemin de ronde, sur les 2 cases de l'épaisseur. Son pied est le bord
  sud du mur : la face se reflète dans le fossé, le dessus recouvre les cases de la ville qui sont derrière.
- **Les colonnes se raccordent comme les sols à coins** : chaque joint vertical entre deux colonnes porte l'une de deux
  matières, tirée par le générateur ; une colonne est dessinée pour le couple de ses deux joints (4 couples), en
  plusieurs tirages chacun. Une brique à cheval sur un joint a la même teinte des deux côtés.
- **Les tours et les portes sont des pièces d'un tenant**, posées comme décor sur la case de leur pied ; leur emprise
  reste celle du plan (les cases du rempart bloquent).
- **Rien de praticable ne se cache derrière un rempart** : une case dont l'image d'une courtine, d'une tour ou d'une
  porte couvre le sol en passant devant elle est bloquée, sauf le passage d'une porte, où le héros passe sous l'arche
  (cahier : « le haut de la porte se dessine par-dessus lui »). C'est la règle de la charte pour les toits.
- **La porte témoin est la porte du Marais, au sud**, et non la porte de la Côte : la vue de trois quarts ne montre
  que les faces tournées vers le sud ; à l'ouest, un mur ne montre que son dessus et la porte de la Côte sa tranche.
  Le mur du sud, vu du fossé, montre tout ce que la finition doit fixer : la brique, la pierre, le pied dans l'eau
  et son reflet, les tours, la façade de la porte.

Écartés : des murs plus épais sur le plan (4 cases : la face tiendrait dans le sol, mais la ville et les fossés
reculeraient partout) ; une courtine dessinée d'un seul tenant par mur (une pièce par carte : le dessin dépendrait
du plan, contre D19) ; une colonne tirée au hasard par le moteur (deux colonnes voisines ne se raccordent pas : une
brique à cheval change de teinte au joint).

Ne vaut plus si : le moteur apprend à dessiner un volume (une hauteur par case), ou si Rodolphe veut des murs bas.

**D26 — Un rempart qui cache le héros s'ouvre autour de lui. (18/12/2026, lot 5, mon choix)**

D25 laisse le héros passer derrière la porte, dans sa rue : le pignon, le toit et les tours le couvraient en entier sur
4 à 6 cases de marche (capture du 18/12 en (101, 122) : rien du héros ne se voyait). Le moteur ne savait que dessiner
par-dessus. Ce qui en découle, et que le code cite :

- **Un motif « percee »** (`percee: true`, src/tilesets/marsh.js : les courtines, les tours, la porte) s'ouvre quand
  son image cache plus du tiers du corps du héros (`PERCEE_COVER`, src/rendu/monde.js), posé au moins un quart de
  case devant lui (`PERCEE_FRONT`). Le corps est la boîte que le générateur garde hors des remparts
  (art/maps/ramparts.py : 0,6 case de large, 1,55 de haut).
- **La fenêtre est une ellipse douce autour du corps** (src/rendu/shaders.js, `uPercee`) : ce qui se tient devant le
  héros y descend au quart de son opacité, puis revient plein sur le bord ; ce qui est derrière lui, et le héros,
  ne changent pas ; ni les ombres ni les reflets. Le relief du rempart ne s'écrit plus dans la fenêtre : le héros
  garde sa lumière.
- **Les grands décors sont cherchés à part** (src/rendu/pose.js, `grandsFixes`) : un décor plus haut que 4 cases ou
  plus large que 3 de part et d'autre de son pied est rangé dans une liste à lui, cherchée dans une fenêtre à sa
  mesure ; les autres gardent la fenêtre étroite. Mesuré : élargir la fenêtre pour tous faisait passer le calcul d'une
  image de 1,4 à 2,2 ms en médiane (critère 3 : sous 2 ms) ; à part, 1,4 ms.

Écartés : une silhouette du héros dessinée par-dessus tout (elle teinterait aussi ses parties visibles, faute d'un
tampon de profondeur) ; le rempart entier rendu translucide (une porte de 8 cases qui pâlit d'un coup) ; une porte
plus basse (la façade perdrait son pignon, que le cahier demande).

Ne vaut plus si : Rodolphe trouve la fenêtre laide en jouant ; le moteur gagne un tampon de profondeur (la silhouette
redevient possible) ; un autre décor qu'un rempart doit s'ouvrir (le marquer « percee » suffit).

**D27 — Le mur de l'enceinte est un relief de 3 cases : une face au sud, un dessus partout ailleurs. (18/12/2026, lot 5, tâche 34, mon choix)**

D25 posait le front sud en colonnes ; le reste de l'enceinte (les murs de l'ouest, de l'est et du nord, les redans)
ne montre presque pas de face en vue de trois quarts. La bande du mur (2 cases, art/maps/ramparts.py `wall_plan`) se
lit comme un relief, et chaque case reçoit ce que l'œil en voit. Ce qui en découle, et que le code cite :

- **Une case de mur dont la voisine du sud n'est pas du mur montre sa face** : une colonne de 5 cases (3 de face, 2 de
  dessus). Au pied mouillé si le sud est le fossé (`marsh_curtain_`, D25), au pied sec si c'est la ville
  (`marsh_curtain_inner_`, art/pieces/marsh_walls.py). La case au nord d'une colonne est couverte par son dessus (le
  rempart nu, `RAMPART_CORE`).
- **Toute autre case porte un dessus de mur**, une case relevée de 3 (`haut: 3`, src/rendu/pose.js), sans ombre
  portée. Son nom dit ses bords ouverts : nord, ouest, est (`moat_w`, `town_ne`…), tous sur le fossé ou tous sur la
  ville ; sans bord ouvert, le coin qui touche le fossé (`moat_corner_sw`). La couvertine borde le fossé, la lèvre
  d'herbe borde la ville, le chemin de ronde passe à mi-distance (distance de Tchebychev : la couvertine fait un angle
  droit). Les dessus de l'est sont les miroirs de ceux de l'ouest (`retourne: true`, src/tilesets/marsh.js).
- **Au coude d'un redan, le dessus d'une colonne continue le chemin de ronde** : la colonne du dedans dont le mur
  continue au nord prend un coude (`corner_nw`/`corner_ne` : la couvertine au seul coin du fossé ; `lip_e`/`lip_w` :
  la lèvre du côté de la ville), aux joints de matière 0 (`elbow_motif`, `curtain_motifs`).
- **Une tour d'angle ou de redan est portée par la case au nord de son pied** (pos y entre 1 et 2) : la case du pied,
  dessinée devant la tour, garde son dessus de mur. Les tours de porte gardent la case de leur pied (la porte témoin).
- **Le mur passe sous les tours** : une case sous le disque d'une tour, dessinée avant elle, peut rester nue.

Écartés : un sol « rempart » peint par le moteur pour les murs sans face (la falaise de craie de ce sol, sans
couvertine ni chemin, ne raccorde pas avec le front sud) ; une colonne par case pour tout le mur (une face plein sud
sur un mur qui court du nord au sud) ; des dessus peints par `finish()` (le dégradé de hauteur, repris à chaque case,
y peignait des bandes : une teinte chaude uniforme à la place).

Ne vaut plus si : Rodolphe rejette la porte témoin (le mur suit son verdict) ; le moteur apprend un volume par case ;
une porte du nord, de l'ouest ou de l'est (tâche 35) pose un pied de tour sur la rue.

**D28 — Une porte de l'ouest ou de l'est n'est que ses deux tours ; celle du nord se voit de la ville par une arche vide. (18/12/2026, lot 5, tâche 35, mon choix)**

Les trois portes qui restaient, mécanique seule : leur style suit le verdict de Rodolphe sur la porte témoin (D25).
Ce qui en découle, et que le code cite (art/maps/terrain.py, art/maps/ramparts.py, art/pieces/marsh_walls.py) :

- **Le passage d'une porte traverse tout le mur, en rectangle** (`build_enclosure`) : un chemin qui arrivait en biais
  ne mordait qu'une case du premier rang, et une colonne de mur se dressait dans le passage, en (65, 97) et (134, 100).
- **Une porte de l'ouest ou de l'est n'a pas de pièce de porte** : son passage court d'est en ouest, ses arches font
  face à l'ouest et à l'est, sans largeur à l'écran en trois quarts. Ce sont ses deux tours, la tour du sud devant le
  passage : le héros y passe dans la fenêtre de D26. Le pont de bois reste (un pont de pierre vu de côté demande ses
  pièces).
- **Une tour de porte dont le pied tombe sur le mur est portée par la case au nord de son pied**, comme une tour
  d'angle (D27) : `marsh_tower_gate_n` (pos y 2) et `marsh_tower_gate_s` (pos y 1,2). Le mur sous une tour de porte
  dont l'image se dessinerait avec elle ou après (son pied n'est pas plus au nord) reste nu : le rang au nord du
  passage d'une porte de l'ouest ou de l'est.
- **La porte du nord vue de la ville** (`marsh_gate_north`) : la face du dedans sur les 2 cases du passage, son dessus
  qui continue le chemin de ronde, une arche vide. En trois quarts, tout ce que l'on voit par l'arche du mur sud d'une
  voûte est son sol : le pavé du passage sous l'ombre de la voûte (le tapis de la porte du sud, posé sur 2 × 2 cases),
  et le héros qui la passe.
- **La rue d'une porte est son passage prolongé de 8 cases de part et d'autre** (`GATE_REACH`) : le héros y passe
  caché, dans la fenêtre. Celle de la porte du sud n'est plus toute la colonne jusqu'au nord de la carte.
- **Le pont des portes du nord et du sud est de pierre** sur les rangs de planches qui ont l'eau du fossé d'un côté au
  moins, du passage vers le dehors (`lay`) ; au-delà, le ponton du nord continue.
- **Le pied d'une tour dans la ville est pavé, et bloqué** : le sol des remparts y montrait sa falaise de craie.

Écartés : une arche vue de côté pour les portes de l'ouest et de l'est (non chiffrée ; elle contredirait la
projection de tous les autres murs) ; une voûte peinte dans l'arche du nord (on n'en voit que le sol) ; le pont de
pierre sur tout le morceau de planches (au nord, il courait 9 rangs, sur le ponton et un canal).

Ne vaut plus si : le verdict de Rodolphe sur la porte témoin change le style des portes ; une porte de l'ouest ou de
l'est doit se reconnaître du dehors (alors une arche de côté, au prix de la projection) ; le moteur apprend un volume
par case.

**D29 — La finition de l'enceinte : une tour par coin, des tours plus hautes, un mur sale. (20/12/2026, lot 5, tâches 37 à 42, choix de Rodolphe et les miens)**

Le verdict de Rodolphe sur la porte témoin et l'enceinte (20/12) : « les tours des virages se superposent trop », la
muraille est « un peu trop propre », « un mur qui touche l'eau est toujours un peu sale ». Ses choix : une tour par
coin, crans gardés ; rehausser toutes les tours. Ce qui en découle, et que le code cite (art/maps/terrain.py,
art/maps/ramparts.py, art/pieces/marsh_walls.py) :

- **Une tour par coin** (tâche 37, choix de Rodolphe) : des trois angles saillants d'un coin de l'enceinte en redans,
  seul celui du milieu (ni x ni y extrême, `build_enclosure`) porte une tour, au rayon et au dessin d'une tour d'angle
  (3,2). 12 tours au lieu de 20, portes comprises ; la tour de redan disparaît. Mesuré avant : au coin nord-ouest,
  trois tours à 5,7 et 8,1 cases, une tour cachée jusqu'à 29,8 % par celles d'après ; après, aucune au-delà de 5 %.
- **Un angle saillant sans tour se dessine** (mon choix) : au nord, trois dessus de coin (`moat_nw`, `moat_n`,
  `town_corner`) ; au bout d'un front du fossé, deux colonnes (`end`, `turn`, à l'ouest et à l'est) dont le dessus
  tourne la couvertine et le chemin de ronde (`elbow_motif`, côté fossé), le bout cerné de pierres d'angle. Un dessus
  posé sous un dessus retourné est peint retourné : à chaque raccord, les deux côtés lisent la même colonne du bruit.
- **La couche des décors a 85 lettres** (`flora.LETTERS`), des signes ASCII qui passent dans le JSON et la balise
  `<script>` de la page. 77 en usage après la tâche 40, 79 après la relecture.
- **Des tours plus hautes, et leurs mâchicoulis** (tâche 38, choix de Rodolphe) : le fût passe de 4 à 6 cases
  (`TOWER_BODY_CELLS`), 3 cases au-dessus du chemin de ronde, la place d'une porte au lot 6 (64 points pour un héros de
  50). En haut du fût, une couronne de 4 points en saillie sur des consoles tous les 8 points d'arc, des jours sombres
  entre elles, tenue dans le volume par le dessous (`floor_at`) ; la terrasse crénelée est posée dessus, la poivrière
  déborde au-dessus. Le cordon de briques du fût descend à la hauteur du cordon de pierre de la courtine (80 points).
- **Le pied sale** (tâche 39) : sous un bord déchiqueté tiré d'un bruit périodique sur la case (de 7 à 15 points, au
  grain de 3 points), la vase et les algues assombrissent le pied ; au-dessus, une laisse claire ; le vert monte dans
  les joints en s'effilochant. Une tour a le même pied que la courtine (les algues jusqu'à `WET_FOOT`).
- **Le lierre et les fissures sont des pièces posées devant la face** (tâche 40, `art/pieces/marsh_wall_dressing.py`,
  `art/maps/wall_dressing.py`), non peintes dans la colonne : une nappe passe d'une colonne à l'autre, le générateur en
  règle la part (28,5 % des colonnes de courtine, mesuré ; 25 à 40 % exigés). Une pièce est un décor de la case de
  devant, son pied au pied de la face (`pos` y 0,002 : dessinée juste après la colonne) ; elle est déclarée du type de
  sa case (`_eau` sur le fossé, `_sol` sur le talus) : la carte ne change pas de jeu. Ses tirages sont les dessins de
  son motif (le moteur choisit). Deux jeux de fissures : la face du fossé et celle de la ville n'ont pas leurs rangs de
  briques calés pareil. Les tours portent les leurs dans leur dessin (une fissure, des brins de lierre).
- **Le pavé herbu sur deux rangs** (tâche 41, choix de Rodolphe : « deux rangs en dégradé ») : le rang qui touche le
  talus ou le mur garde `marsh_weedy_yard`, le suivant prend `marsh_weedy_yard_light`, une humeur du même pavé (D23 :
  un seul pavé) — le même bruit de mousse à un seuil plus haut (la moitié de la mousse, aux mêmes joints), un semis de
  touffes à 0,2 au lieu de 0,4. Mesuré : 1,3 % de points verts au pavé net, 5,1 % au second rang, 8,9 % au premier.
- **Ce que la relecture du lot a changé** (tâche 42, deux relecteurs neufs) : une tour dont le pied ne touche pas
  l'eau (aucune case d'eau sous son disque, au rang de son pied) prend un motif « _dry », dessiné sans vase ni algues
  (`marsh_tower_gate_dry`) — les deux tours de la porte du nord, sur le pavé ; une tour à moitié dans le fossé reste
  sale. Deux fissures d'un même rang jamais à moins de 6 colonnes, même par-dessus une face coupée. La face vue de la
  ville a 4 tirages par couple de joints comme celle du fossé (le cahier en veut 16) : le quatrième est un rapiéçage
  de briques claires. Les rayons des tours ont une seule source, le plan (`art/maps/terrain.py`), que lisent les
  pièces. Mesuré après : 35 colonnes de lierre sur 130 (26,9 %), 14 fissures, 79 lettres de décor sur 85.

Écartés : supprimer les redans (Rodolphe : « crans gardés ») ; garder trois tours par coin, plus petites ou plus
écartées (non chiffré : les redans ne laissent que 5,7 et 8,1 cases entre les centres). Le lierre peint dans les
colonnes, comme avant (non chiffré : une colonne ne peut pas montrer une nappe qui passe le joint, et le générateur
n'en réglerait pas la part) ; une variante de motif par tirage (non retenu : 18 lettres au lieu de 8).

Ne vaut plus si : Rodolphe veut d'autres tours aux angles ; le plan de masse des redans change.

**D30 — Le dessus du mur et la patine de ce qui l'entoure. (21/12/2026, lot 5, deuxième finition, choix de Rodolphe et les miens)**

Le verdict de Rodolphe sur la finition (21/12) : il manque un garde-corps côté ville, « est-ce normal qu'il y ait un
chemin de terre et de l'herbe sur les remparts ? », et les tours, les portes, les toits n'ont pas été patinés. Ses
choix : des dalles avec de l'herbe aux joints ; un muret bas côté ville ; les créneaux maintenant ; la patine des toits,
des portes et des tours ; tout maintenant, avant les lots suivants. Ce qui en découle (art/pieces/marsh_wall_walk.py) :

- Un seul peintre pour tous les dessus (colonnes du fossé, colonnes du dedans, dessus de l'ouest et de l'est, coudes,
  bouts) : un relief par point du dessus (le sol à 0, les merlons, le muret), et un rayon par point de l'image qui
  trouve ce qu'il voit, un dessus ou une face tournée au sud. Il remplace la lèvre d'herbe, le chemin de terre et la
  couvertine lisse.
- Le sol : des dalles de 16 points, posées sans décalage pour qu'aucune ne chevauche le joint de deux cases (une
  teinte par dalle peut alors changer d'une pièce à l'autre sans cran de couleur : le défaut de raccord de la tâche 37
  disparaît) ; de la mousse et des touffes dans les joints, comme les terrasses des tours d'angle.
- Le parapet côté fossé : des merlons de 12 points au-dessus de l'appui des créneaux, une période de 32 points (un
  merlon par case), des créneaux de 10 points, la brique du mur sur leur face. Sur le bord qui donne au nord, on voit à
  travers les créneaux (mesuré au point près).
- Le muret côté ville (le parados) : 6 points de haut, moitié du merlon (« moitié moins haut que le parapet »), brique
  couronnée de pierre. Mon choix : peint dans le dessus par sa propre fonction, pour qu'au chemin de ronde il devienne
  une pièce à part, dessinée devant le héros.
- Un bord du dessus qui donne au nord (le muret du mur du sud, le parapet du mur du nord) est épaissi de sa hauteur :
  relevé, il sortirait sinon de l'image par le haut.
- La patine : mousse et lichen sur les ardoises des poivrières, des coulures sous leur débord ; du lichen sur les
  terrasses ; du lierre, une fissure et le pied sale (dans l'eau) aux portes, et les fissures du mur permises près
  d'elles ; plus de lierre sur les tours et plusieurs dessins par sorte de tour, ceux de l'ouest et de l'est d'une
  porte toujours différents.
- La validation : sur captures, par Rodolphe (« tu me montres des screenshots et c'est moi qui valide ») ; pas de
  tests neufs ; les suites existantes une fois, à la fin. Sept tests de art/test_build.py décrivaient l'herbe et la
  couvertine : réécrits sur le nouveau dessin, sans rien relâcher de ce qu'ils gardaient (pas d'herbe, le parapet au
  fossé, le muret à la ville, les créneaux à jour, les raccords) ; un raccord de dessus tombe sur un joint de dalles
  et se compare au saut d'un joint à l'intérieur d'une case.

Ne vaut plus si : le chemin de ronde rend le héros praticable sur le mur (le muret devient alors une pièce à part) ;
Rodolphe juge les dalles, le muret ou les merlons sur captures.

**D31 — Le lot 6 : seize bâtiments à deux niveaux, leurs intérieurs, et la ville en rues et jardins. (21/12/2026, demande de Rodolphe, mes choix)**

Rodolphe, la nuit du 21/12, en partant : 16 bâtiments tous différents, dont les 8 du cahier à métier reconnaissable ;
pour chacun un intérieur très fourni, un escalier qui marche et un étage dont l'usage dépend du métier ; de beaux
sols et murs ; la ville faite de rues et de chemins entre les maisons ; « tu fais tout jusqu'au bout », lots 7 et 8
ensuite, sans lui poser de question. Conception : `docs/conception/2026-12-21-marais-lot6-batiments.md`.

- Les intérieurs, prévus par le cahier après le lot 8, sont avancés au lot 6 à sa demande.
- Les 16 bâtiments et leurs emprises vivent dans `art/maps/marsh_plan.py` (BUILDINGS), seule source ; la ville y
  gagne ses rues (STREETS) et le reste devient jardins.
- Un bâtiment = une pièce peinte par un générateur neuf (`art/kit/marsh_house.py`), deux niveaux de façade sous le
  toit ; les maisons de la côte ne figurent plus la ville.
- Un niveau d'intérieur = une carte (`<id>-bas`, `<id>-haut`). L'escalier se prend en marchant sur sa première
  marche : une `porte` du moteur, comme la porte de la rue. Aucune règle neuve au moteur.
- Le moteur dessine les murs de côté et de devant d'un intérieur par leur dessus (`_cap`), et la face du fond prend
  la hauteur de sa pièce : les intérieurs de la Côte y gagnent leurs murs.
- Les meubles neufs sont peints en parallèle, un fichier par famille et par main ; la liste des noms et des tailles
  est celle de la conception.
- Validation sur captures par Rodolphe ; le parcours (entrer, monter, redescendre, sortir) est vérifié en jouant la
  page.
- La pose (`art/maps/town.py`) : chaque bâtiment exactement sur son emprise, sa porte sur le rang du bas, à sa
  colonne ; le départ devant la porte de la maison de Quinquin. Les rangs de façades ne touchent jamais la bande de
  3 cases au pied du rempart (le tour de ville du lot 5, test_town_walks_around_inside_its_walls) : le rang du sud
  s'arrête au rang 117. Le pavé reste aux rues du plan, à la place, au pied des remparts (4 cases), aux ruelles de
  1 à 2 cases entre deux voisins et au seuil de chaque porte ; le reste de l'enceinte est prairie fauchée, avec
  quelques arbres plantés loin des toits et des seuils.
- Deux tests de la carte suivent la ville : le seuil d'un bâtiment est devant sa vraie porte (il était devant son
  milieu, quand les bâtiments n'avaient pas de porte) ; la part de prairie du cahier ne compte pas les jardins de
  l'enceinte (ils n'existaient pas : elle ne relâche rien de ce qu'elle gardait).
- Le rang du sud est peu profond (4 cases, 5 pour la chapelle) : son toit couvre 3 rangs au-dessus de son emprise, et
  il cachait la rue du Sud. Il laisse une colonne libre de chaque côté des tours de la porte du Marais (leurs cases
  bloquées, x 95 à 99 et 104 à 108) : la chapelle et l'école y mordaient, et le tour de ville au pied des murs passait
  par elles. Chantier 9 cases, chapelle 7, école 6, boulangerie 5. La maison de Quinquin s'arrête au rang 107 : son
  coin touchait en diagonale l'angle du rempart en redan (70, 109), et le tour de ville passait par là. Aucun panneau
  au pied des remparts (4 cases, `town.RAMPART_MARGIN`) : celui de Quinquin et celui du chantier bouchaient la seule
  colonne libre entre leur façade et le mur.
- Le modèle de blocage des tests de la carte (`blocked_by_objects`) suit le moteur (`src/core/carte.js`) : une porte
  ouvre sa case, même sur l'emprise d'un bâtiment. `outils/walk_marsh.js` lit le départ devant la porte de la maison
  de Quinquin dans la carte, au lieu d'une case écrite à la main (79, 102, celle d'avant D31).
- Le décor animé du cahier (lot 6, « Les bâtiments animés ») commence par la fumée des cheminées : une maison déclare
  les bouches de ses souches dans sa pièce (`smoke`, calculées par `art/kit/marsh_house.py` depuis la géométrie qui
  dessine les souches, une seule source) ; `art/build.py` les écrit (`fume`), `src/app/ambiance.js` y sème des
  bouffées qui montent, penchent sous le vent et s'effacent, seulement près du champ. Aucune règle neuve au moteur :
  les particules existaient.

Ne vaut plus si : Rodolphe veut moins de bâtiments posés ou d'autres métiers ; un escalier doit montrer le héros entre
deux étages (il faudrait alors une règle du moteur) ; le cahier des intérieurs (après le lot 8) en décide autrement.

**D32 — Le lot 7 : les constructions et les repères des lieux, leurs ailes et leurs roues qui tournent. (21/12/2026, demande de Rodolphe, mes choix)**

Rodolphe dormant : « Tu fais tout jusqu'au bout. Si tu as fini le lot 6, tu passes au lot 7 » ; à valider sur
captures. Conception : `docs/conception/2026-12-21-marais-lot7-lieux-constructions.md`.

- Les 14 constructions du plan de masse quittent les maisons de la côte qui les figuraient (`STAND_INS`, retiré) :
  chacune a sa pièce (`marsh_plan.CONSTRUCTIONS` : genre, pièce, point voulu, nom). Cinq repères s'y ajoutent : le
  grand arbre de Bourrasque (lieu D), la tonnelle de l'îlot fleuri (lieu C), l'observatoire de la roselière (coin E),
  la héronnière des saules (coin F), le vieux lavoir (coin H). Les abris alternent brique et planches d'un potager à
  l'autre. La cabane de Flotte et celle du ramasseur de gadoue se rapprochent de leur lieu (A, B).
- Ce qui se pose sur l'eau est un décor dont la case reste de l'eau (comme la sagittaire), pas un bâtiment : une
  emprise de bâtiment changerait l'eau en mur. Les deux vannes à volant (`SLUICE_PIECES`, portée `SLUICE_SPAN` tirée
  de la largeur des canaux) et l'épave du coin G (`WRECK`, sur l'eau de mare libre la plus proche du coin,
  `waters.wreck_cell`).
- L'emprise de chaque pièce vit dans `marsh_plan.CONSTRUCTION_PIECES`, seule source : le générateur la pose, les
  pièces (`art/pieces/marsh_mills*.py`, `marsh_cabins*.py`, `marsh_landmarks*.py`) en tirent leur taille. Ancre : le
  bord ouest de l'emprise, le pied à 8 points du bas de l'image (comme les maisons, D31).
- Aucune construction ne se pose sur le pourtour d'un lieu (2 cases) : un repère se tient à côté de son lieu, jamais
  dessus.
- Ce qui tourne : une pièce déclare `turns` (nombre d'images, axe en cases depuis son ancre, cadence) ; ses images
  sont des pièces `<nom>_turn<k>`, ancrées sur l'axe. `art/build.py` l'écrit (`tourne`), `src/da/pieces.js` le range
  (`PIECE_TURNS`), `src/app/ambiance.js` pose l'image du moment sur la construction, près du champ seulement, triée
  juste devant elle. Aucune règle neuve au moteur : c'est une image posée comme le héros ou le bouchon. Les ailes à
  quatre branches bouclent au quart de tour (6 images de 15°), la roue à 8 palettes au huitième (4 images).
- Le catalogue gagne l'onglet « Constructions » (`outils/catalogue.py`, `outils/check_catalogue.js`).
- Deux réglages du générateur après la première pose, sans toucher aux tests : la tonnelle, sur l'îlot fleuri, garde
  ses fleurs (`clear_around` ne fauche pas `FLOWERS` : sa pelouse émiettait la prairie fleurie, test_moods_are_patches,
  14 cases en miettes pour 13 permises) ; les touradons poussent sur 5 % de la roselière ouverte au lieu de 4 % (la
  clairière de l'observatoire en laissait 18 pour 20, test_every_plant_grows).
- L'ancre de la vanne de profil (`marsh_sluice_we`) est le bas de la dernière case d'eau, là où `waters.sluices` la
  pose ; elle se calcule depuis la géométrie de la pièce (`WE_ANCHOR_Y`, `art/pieces/marsh_sluices.py`).

Ne vaut plus si : Rodolphe veut d'autres constructions ou d'autres places ; une construction doit s'ouvrir (il lui
faudrait un intérieur, comme D31) ; le moteur gagne la rotation des images (les ailes n'auraient plus besoin de
plusieurs images).

**D33 — Le lot 8 : les objets posés par scènes, le contrôle « pas d'écran vide », la faune qui bouge. (21/12/2026, demande de Rodolphe, mes choix)**

Rodolphe dormant : « Tu fais tout jusqu'au bout » ; à valider sur captures (« il se promène et cherche un coin vide »).
Conception : `docs/conception/2026-12-21-marais-lot8-foisonnement.md`.

- Un objet est un décor d'une case (D22), posé par `art/maps/objects.py` après tout le reste du générateur : il ne
  déplace rien, sauf sur la lisière d'une roselière ou d'un bois, où il prend la place d'une plante du fond. 32 pièces neuves (`art/pieces/marsh_objects_garden.py`, `_fishing`, `_meadow`,
  `_town`) et l'arrosoir existant. Trois se traversent (`PASSABLE` : andain, grand nid, appelants, ce dernier sur
  l'eau calme) ; les autres bloquent, sous la règle des passages (`can_block`, comme la flore).
- Les scènes d'abord, là où quelqu'un s'en sert : outils et cageots dans le potager de chaque abri ; objets de pêche
  au pied de chaque ponton ; ce que le métier laisse près de chaque cabane, moulin et repère, à 4 à 6 cases (D23 garde
  3 cases dégagées autour d'une construction) ; potrelles près des vannes ; une trouvaille par îlot secret, jamais
  la même ; dans la ville, sur les pelouses seulement (toute la ville est rue, D25).
- Rien sur un passage (chemin, ponton, rue, route), devant une porte, un lieu, le départ, un panneau, une barque, au
  pied des remparts, ni au cœur d'un îlot secret. Seul ce qui se traverse (un andain) se pose aux abords d'une
  construction (3 cases, D23) et sur les berges : halage, berge fauchée, les deux cases qui quittent une grande mare
  (`objects.kept_walkable`) ; la pêche au pied d'un ponton fait exception sur les berges.
- Puis le comblement « pas d'écran vide » : l'écran est mesuré en jeu (18,4 × 12,8 cases en paysage, l'inverse en
  portrait), pris à 19 × 13 et 13 × 19 (`objects.VIEWS`), centré sur le héros et poussé dans la carte à ses bords.
  Tant qu'une case où le héros peut se tenir voit un écran sans objet ni construction (bâtiment, tour, porte de
  l'enceinte, fontaine, panneau, barque, vanne, épave), un objet de son coin est posé au plus près : la terre d'abord,
  l'herbe fauchée ensuite, l'eau en dernier. Au plus 3 nids de cigogne. Mesuré : 365 objets, 0 écran vide.
- La couche des décors passe de 85 à 147 lettres possibles (`flora.LETTERS` : ASCII puis À–ÿ, sans × ni ÷) : la
  carte compte maintenant 115 décors distincts.
- Deux tests au générateur (`art/maps/test_generate.py`) : `test_no_empty_screen` (aux deux sens, un objet ou une
  construction, et une chose qui bouge : eau, fontaine, plante ou arbre au vent, cheminée qui fume, ailes qui
  tournent) et `test_scenes_are_laid` (abris, pontons, îlots).
- La faune est un module du moteur, `src/app/faune.js`, appelé par `src/app/ambiance.js` : des images posées près du
  champ, sans état. Le marais est découpé en blocs de 8 × 8 cases ; chacun tire ses bêtes de son numéro et du temps
  (`hacher`) : canards sur l'eau libre, poisson qui saute, libellules au bord de l'eau le jour, papillons sur les
  fleurs le jour, et leurs rides (la particule « onde »). Seul un biome qui porte le drapeau `faune`
  (`src/biomes/marsh.js`) en a. Ses 18 images : `art/pieces/marsh_fauna.py`.
- Le catalogue gagne les onglets « Objets » et « Faune » (`outils/catalogue.py`, `outils/check_catalogue.js`).
  `window.__demo.trames()` et `window.__demo.images()` donnent le compteur d'images et les images de la dernière,
  pour capturer une bête à un instant voulu. Les papillons ouvrent les ailes 9 images sur 12 (fermées, une tache).

- Ce qui bouge sur les bâtiments (cahier, « Les bâtiments animés », que le lot 6 avait commencé par la fumée) : une
  pièce déclare `moves` (`art/pieces/__init__.py` : nom, images, point depuis son ancre, cadence, et `frames` pour des
  images partagées) ; `art/build.py` l'écrit (`bouge`), `src/da/pieces.js` le range (`PIECE_MOVES`),
  `src/app/ambiance.js` pose l'image du moment sur un bâtiment ou sur un décor jamais vu en miroir, triée juste devant
  lui. La pièce fixe perd la partie qui bouge ; ses images la portent (`art/pieces/marsh_house_moves.py`, 172 images ;
  `art/pieces/marsh_banners.py`, 8). 19 mouvements sur 15 maisons : drapeau de la mairie, stores de l'épicerie et de
  la boulangerie, neuf enseignes pendues, moulinet du Minot, fleurs de la maison d'habitant, volet de Quinquin,
  étincelles de l'atelier, pigeons du refuge, cloche de l'école ; et l'étendard des quatre tours de porte. Les
  fonctions partagées du kit (`flag`, `flower_box`) gagnent un paramètre dont la valeur par défaut redonne l'ancien
  dessin : la Côte d'Opale ne change pas.
- Une lanterne de décor (`lamp` d'une pièce posée en décor jamais vu en miroir, comptée depuis son ancre) s'allume
  la nuit comme celle d'un bâtiment (`src/rendu/pose.js`, `poserDecor`) : les deux portes de la ville en ont une.
- Pas fait : le jacquemart de la porte d'eau (il faudrait que le moteur frappe les heures) ; le pont-levis qui se
  lève au passage d'une barque (il n'y a pas encore de barque qui navigue : les habitants viendront après le lot 8).

Ne vaut plus si : Rodolphe veut d'autres objets ou d'autres scènes ; un objet doit s'ouvrir ou se ramasser (ce serait
un objet du jeu, plus un décor) ; la faune doit fuir le héros ou réagir (il lui faudrait un état, que ce module n'a
pas) ; l'écran de l'iPad change de taille (`objects.VIEWS` se remesure en jeu).

**D34 — La géométrie fixe d'un espace se construit une fois et se garde quand on le quitte. (21/12/2026, plainte de Rodolphe, mon choix)**

Rodolphe : « quand je sors des bâtiments il y a un gros temps de chargement ». Mesuré sur le PC (Playwright, une
vraie porte du Minot) : entrer coûte 25 ms ; sortir fige le jeu 1,95 s, dont 1,85 à 1,88 s dans
`rendu.definirEspace(marais)`, qui refaisait toute la géométrie fixe du marais (`src/rendu/pose.js`,
`construireEspace` : 570 000 sommets du sol, décors posés, arêtes d'ombre, champ d'eau).

- Cette géométrie ne dépend que de l'espace et de l'habillage : aucune case ni aucun objet d'un espace ne change en
  cours de partie (les seules écritures sont au chargement, `src/core/carte.js`). Quitter un espace la range donc
  telle quelle (ses lots, ses listes, ses textures : `FIXED_GEOMETRY_KEYS`, `src/rendu/monde.js`) ; y revenir la
  reprend, sans rien recalculer ni renvoyer à la carte graphique.
- Redéfinir l'espace courant le reconstruit, comme avant : la promenade (`outils/walk_marsh.js`) s'en sert pour
  mesurer le coût d'une construction.
- Un nouvel habillage (`definirHabillage`) jette tout ce qui était gardé, lots et textures libérés.
- La mémoire ne grossit pas pour le marais : son lot de sol restait déjà alloué, vidé puis rempli de nouveau ; s'y
  ajoutent les lots d'un intérieur (quelques centaines de sommets) et, si l'on y va, ceux de la Côte d'Opale.

Ne vaut plus si : une case ou un objet d'un espace change en cours de partie (un objet ramassé, une porte qui
s'ouvre) : il faudrait alors oublier la géométrie gardée de cet espace, ou n'en refaire que la partie touchée ; ou si
l'on ajoute assez d'espaces extérieurs pour que la mémoire de l'iPad ne suffise plus à tous les garder.


**D35 — Les habitants du marais : une distribution en données, un poste par moment, le changement hors de vue, leur propre hasard. (21/12/2026, demande de Rodolphe, ses choix et les miens)**

Rodolphe : « les PNJ … liés au bâtiment … un garde par entrée … un pattern pour simuler quand même une activité le
jour et la nuit. Pas quelque chose de trop compliqué … Et quelques dialogues aussi. » Ses choix : « Poste + quelques
pas », « Ralentir à 20 minutes », « Un par bâtiment », le ch'ti « bien prononcé » ; aucune mission, des quêtes
secondaires possibles plus tard. Conception : `docs/conception/2026-12-21-marais-lot9-habitants.md` ; plan :
`docs/conception/2026-12-21-marais-plan-lot9.md`.

- La distribution est une donnée, dans un seul fichier : `src/biomes/marsh_people.js` (24 habitants : identifiant
  stable, nom, tenue, emploi du temps, répliques par moment, `light`) ; le biome la déclare (`habitants`). Un emploi
  du temps est une liste triée `{ from, post, lines }` lue en boucle ; `post: null` = chez soi, hors du monde, jamais
  montré. Une quête pourra remplacer les répliques d'un habitant par son identifiant.
- Un poste se nomme par une case d'intérieur (`map`), par la porte d'une maison (`door`, décalage), ou par un repère
  que le générateur écrit (`art/maps/landmarks.py` : les quatre portes de la ville côté ville, la place, la cabane du
  garde, les six potagers). Le repère d'une porte porte aussi le rectangle de sa rue : son passage prolongé de 8 cases
  de part et d'autre, où le héros passe caché par la porte du sud (D26). Le matin commence à l'heure du métier, pas à
  6 h pour tous : l'école, la mairie, l'apprenti et Pépère Marcel à 7 h ou 8 h (mon choix, après la conception).
- Le moteur (`src/core/residents.js`) fait des habitants des `pnj` de `partie.pnjs` : le blocage, la parole et le
  dessin des habitants de la Côte les servent. À son poste, un habitant attend 4 à 10 s, puis fait quelques pas (3
  cases au plus dehors, 1 dans un intérieur) sur des cases où il peut se tenir : ni porte, escalier, pont, ponton,
  seuil, rue d'une porte de la ville, case qu'une maison cache, ni case qui coupe le passage ; jamais sur la case du
  héros, celle où il va, ni une case du trajet qu'il suit au doigt ; jamais là où il ferait un mur avec les autres
  habitants (`residentCells`). Celui que le héros vient voir (un toucher sur lui) l'attend ; touché en marche, le
  toucher vise la case où il va (`viser`, `src/core/chemin.js`) et il s'y arrête. Les cases qu'une maison cache au
  quart (948, emprises comprises) sont mesurées au point près par le générateur, comme pour les remparts
  (`behind_buildings`, `art/maps/landmarks.py` → `behindBuildings` de la carte) ; le héros, lui, peut toujours y
  passer (ce qu'il faisait avant le lot). Il se tait et se fige quand on lui parle, tourné vers
  le héros ; parlé en plein pas, il finit son pas puis se tourne. Pendant un pas (0,4 s), il tient deux cases : un mur
  d'un instant reste possible, sans effet sur un trajet au doigt (il n'entre pas dans ses cases).
- Il change de poste seulement quand ni l'ancienne place ni la nouvelle ne se voient (l'écran, trois cases de marge),
  et seulement vers une case libre qui ne coupe rien ; s'il est vu, il continue. Au chargement, chacun est au poste
  de l'heure. Au même poste d'un moment à l'autre (un garde à 22 h, le tenancier à 18 h), il prend tout de suite les
  répliques du nouveau moment, même vu.
- Son hasard vient d'un hachage de son identifiant et du numéro de l'image : `p.alea` n'est jamais touché, le rejeu de
  la Côte garde `5135ec007ed9e0cb` (D17).
- Le vérificateur des cartes refuse un poste mal placé (`src/core/resident_posts.js`) : ancre introuvable, case où il
  ne peut se tenir, deux habitants au même poste à la même heure, une pièce coupée par les habitants présents
  ensemble ; et deux fautes de données que le plan voulait relever au brouillon, gardées parce qu'elles ne coûtent
  rien : une tenue sans images, un moment sans répliques.
- Une journée du jeu dure 20 minutes (`src/app/main.js`, 24 / (1200 × 60) par image), sur les deux biomes.
- La recherche de chemin d'un toucher lit les cases des personnages dans un ensemble rangé une fois (`pnjCells`,
  `src/core/regles.js`) et non plus en parcourant la liste à chaque case : avec les 24 habitants, la liste passait de
  17 à 41 personnages, et un toucher de 7,2 à 12,4 ms en moyenne (`walk_marsh`, mêmes conditions).
- La nuit, une lumière suit les quatre gardes des portes (celle du héros, `src/app/ambiance.js`), poussée seulement
  près de l'écran : les lampes du jeu sont comptées (`src/rendu/monde.js`).
- Les images : 24 personnages (`art/pieces/marsh_characters.py`), au repos, clignant, et marchant au pas sur
  8 images (`RESIDENT_POSES`, `art/kit/gait.py`). Habits neufs par des champs dont la valeur par défaut redonne
  l'ancien dessin (`collar`, `sash`, `beard_style`, `skirt_length`) et trois chapeaux (`kepi`, `beret`, `toque`) ;
  `art/kit/figure.py` découpé d'abord (`art/kit/figure_head.py`) ; les 504 images des personnages de la Côte
  identiques à l'octet.
- Les 1 248 images des habitants font passer la planche commune au-dessus de 8 192 points de haut : elle s'élargit
  (1 152 → 2 304 points, règle de D16), chaque pièce change de place. Avec l'horloge plus lente (la première
  image avance moins l'heure), trois références de `outils/check_relief.js` ont été reprises : dunes 10 h, dunes
  22 h, devant l'épicerie à 17 h. Preuve que rien d'autre ne bouge : la page du lot privée de ces images et rendue
  à l'ancienne horloge redonne au point près les écarts de la page d'avant (100, 96, 288 points ; moyennes 0,0139,
  0,0037, 0,0153). Seuils inchangés.
- Pas fait : marcher d'un poste à l'autre sous les yeux du joueur, les habitants entre eux, les objets tenus, la
  maison de Quinquin et celle du Minot (elles sont à l'histoire).

Ne vaut plus si : une quête s'attache à un habitant (ses répliques deviennent celles de la quête, son poste peut
devoir se figer) ; Rodolphe veut voir les habitants aller au travail (il faudrait un chemin et des horaires de trajet,
et le changement hors de vue tomberait) ; une pièce doit tenir plus d'habitants que le vérificateur n'en accepte ;
le héros doit pouvoir pousser un habitant ou lui demander de s'écarter.

**D36 — Sous le toit d'une tour de porte, on passe. (21/12/2026, demande de Rodolphe, mon choix pour le reste)**

Rodolphe, devant la porte du sud en (103, 119) : « les toits des tours de l'entrée, on devrait pouvoir passer en
dessous ». Le générateur bloquait toute case où une image de rempart couvre le quart du héros (`HIDDEN_SHARE`,
lot 5), sauf la rue d'une porte : le sol de la ville que couvre le cône d'une tour de porte était un mur. Depuis D26,
la fenêtre autour du héros le montre à travers un rempart. Ce qui en découle, et que le code cite :

- **Une case que couvre une tour de porte, hors du pied rond de cette tour, se marche** (`roofed`,
  `art/maps/ramparts.py`) : le héros y passe dans la fenêtre de D26. Le pied de la tour (son disque, le même calcul
  que son pavé), les courtines, les dessus de mur, la porte et les tours d'angle bloquent comme avant.
- **Rien d'autre n'y change** : ni flore, ni objet, ni repère d'habitant (`clear`, `footing`, `landmarks.py`) ; la
  carte porte ces cases (`underTowers`) et aucun habitant ne s'y tient (`src/core/residents.js`) : il y serait caché.
- `test_generate.test_nothing_walkable_hides_behind_ramparts` dit la règle nouvelle : rien de praticable n'est
  caché à plus de moitié par un rempart, sauf dans la rue d'une porte et sous une tour de porte hors de son pied ; et
  ces cases existent (la demande est tenue).
- Mon choix : les huit tours des quatre portes, pas seulement celles du sud ; pas les tours d'angle (Rodolphe ne les
  a pas nommées).

Ne vaut plus si : Rodolphe veut aussi passer sous les tours d'angle ; la fenêtre de D26 disparaît ; un habitant doit
pouvoir s'y abriter (il faudrait la fenêtre pour lui aussi).

**D37 — Le lot 10 : la nuit qui s'allume, les rayons, le marais qui réagit, les barques. (21/12/2026, choix de Rodolphe, les miens pour le reste)**

Rodolphe veut « des choses qui se font sur les nouveaux jeux 2D HD » pour un effet waouh. Sur six propositions, il
garde la nuit qui s'allume, les rayons et la poussière dorée, le marais qui réagit au héros et les barques sur les
canaux ; les fenêtres s'allument « à l'heure, chacune la sienne » ; le lot se fait « tout d'un coup », une page de
captures à la fin, sans test neuf ni suite (mémoire « valider par captures »). Ce qui en découle, et que le code cite :

- **Tout est du décor sans état** : une fonction de l'heure, du temps et de `hacher`, comme la faune (D33). Rien ne
  touche `p.alea` ni la partie ; la Côte d'Opale ne bouge pas (son rejeu `5135ec007ed9e0cb`). Seules les bêtes
  effrayées et les grenouilles qui ont plongé gardent une date, dans le module de la faune, pour ne pas reparaître
  aussitôt.
- **La lumière ne prend aucune des 16 places des lampes.** Les rais, la poussière et les lucioles passent par la
  couche des lueurs (ajoutée à l'image, `lotLueurs`, src/rendu/monde.js) ; les vitres, la lune et les étoiles par un
  **code lumière** écrit dans l'image du relief, que la passe d'éclairage (FS_LUMIERE) lit à la place de la nuit :
  R = G = 0 et la force dans B ; alpha 1 pour la lampe chaude d'une fenêtre (écrit par FS_LOT), alpha 0,25 pour
  l'éclat froid de l'eau (écrit par FS_EAU). Un dessin posé devant écrase le code : les vitres cachées restent
  cachées. La lune n'est pas un disque fixé à l'écran (il suivait le héros, « on dirait un deuxième personnage ») :
  un grand reflet brisé, accroché au décor, qui glisse deux fois moins vite que lui et revient toutes les 30 × 22
  cases.
- **Les fenêtres** : plutôt qu'une liste de vitres par maison, chaque bâtiment a son **image allumée**
  (`marsh_house_<id>_lit`, art/pieces/marsh_house_lights.py), trouvée dans le dessin même — la zone vitrée que rend
  chaque fenêtre et chaque vitrine pendant qu'on la peint, et non la couleur exacte du verre (qui ne trouvait que
  l'ombre du petit bois : « des barres de néon », relecture de Rodolphe) : ses vitres à la couleur égale de la lampe, et autour, en code lumière, le halo du mur et la flaque de lumière au sol devant les baies du
  rez-de-chaussée. Elle se pose sur la maison (src/app/lights.js) au crépuscule et s'éteint à l'heure de la maison,
  tirée entre 22 h et minuit ; l'estaminet veille jusqu'à 1 h 30, la boulangerie rallume à 3 h 30 ; la chapelle n'en
  a pas (son clocher n'est pas une vitre).
- **Les rais de soleil** tombent d'un arbre sur seize, le matin (6 h – 9 h 30, plus forts dans la brume) et le soir
  (16 h 30 – 20 h, orangés, penchés de l'autre côté) ; dans les intérieurs, le rai de chaque fenêtre et la tache de
  sa croisée sur le plancher, de 7 h à 19 h, pâlis vers midi.
- **Le marais réagit** : à moins de 3,2 cases, le canard s'envole loin du héros ; à moins de 2, la grenouille
  plonge (« ploc ») ; les insectes s'écartent ; les pas restent dans la boue (le réglage `traces` d'un sol,
  src/tilesets/marsh.js), et le héros qui court y fait gicler la vase. Il ne peut pas entrer dans l'eau : pas
  d'éclaboussure au gué.
- **Les barques** (src/app/boats.js) suivent les plus longs biefs droits d'eau libre, trois rangées de large sans
  pont ni décor, à dix rangées au moins l'une de l'autre : quatre dans le marais, chacune menée à la perche par son
  batelier debout (art/pieces/marsh_boatmen.py), aucun habitant de la ville ; demi-tour au bout du bief ; la nuit,
  amarrées sans lui.

Ne vaut plus si : la fluidité de l'iPad tombe sous 55 images par seconde à cause de ces effets (alors les plafonner) ;
Rodolphe veut monter dans une barque (elle devient une règle de la partie, et sort du décor).

**D38 — Chiconou suit Quinquin, hors des règles. (26/12/2026, demande de Rodolphe, mes choix)**

- **Il refait les pas du héros avec un pas de retard** (src/app/companion.js) : il passe toujours où le héros est passé,
  escaliers, ponts et sauts compris, sans recherche de chemin.
- **Il ne bloque personne** : il n'est pas dans `p.pnjs`, le héros le traverse (Chiconou s'écarte en le croisant), et
  le rejeu des règles ne le connaît pas. Il suit sur toutes les cartes, maisons comprises.
- **Il salue** au début de la partie, quand on le touche, ou à Espace face à lui.
- **Ses images et ses durées restent dans l'archive de son dessinateur** (Starter/BMC_Chiconou_V01.zip), lue par
  art/pieces/marsh_companion.py, qui les réduit de 64 à 46 points : à sa taille d'origine il était aussi grand que
  Quinquin (« trop grand », Rodolphe) ; il fait maintenant 71 % de sa hauteur, comme dans la page d'essai du dessinateur.

Ne vaut plus si : Chiconou doit combattre, pêcher ou bloquer un passage (il entre alors dans les règles) ; plusieurs
créatures suivent à la fois ; le joueur choisit son compagnon.

## D39 — Les actions de Quinquin : outils, butin, sac (26/12/2026)
Rodolphe a tranché : un objet cassé revient après un temps de jeu ; l'outil est choisi selon la cible mais aussi à la main
(bouton rapide, sac) ; canne au départ, épuisette donnée par le père, serpe donnée par Solange contre une cueillette.
- Un dessin de décor a une seule règle (`src/core/harvest.js`) : absent de la table, il ne se casse pas. La carte n'est
  pas touchée : le décor cassé est un état de la partie, gardé dans le navigateur. Ceci précise D33 (« un objet qui
  s'ouvre n'est plus un décor ») : il reste un décor, le jeu retient seulement ce qu'il est devenu.
- Les gestes sont hors de `src/core/regles.js` : le rejeu garde son empreinte. `peutPecher` reste la seule règle qui dit
  où l'on pêche ; la pêche de `regles.js` ne sert plus qu'au rejeu.
- Les images des gestes sont un second personnage peint, `heros_act`, de 3 × 3 cases : un outil dépasse des 2 × 2 cases
  du héros.
- La DA des objets et des effets est celle du labo de combat (`BMC_Labo_Combat_Zone01_V03.zip`) : couleurs franches,
  cerne presque noir, reflet blanc, éclats en étoile. Entre deux poses clés, les images sont calculées
  (`fluid`, art/kit/action_poses.py).
- Petite bête ou bestiole : le même geste. La proie dit elle-même ce qui suit (`caught`, `preySources` dans
  src/app/main.js) : une petite bête va au sac, une bestiole ouvrira sa rencontre. Aucune bestiole n'est encore branchée.
- La faune juge l'allure du héros (src/app/faune.js) : elle fuit s'il court ou marche, se calme s'il s'arrête, se laisse
  approcher à pas de loup. Mesuré par outils/check_catching.js.
- Les images de `heros_act` ne sont pas dans la planche mais passent une à une par un seul emplacement : la planche doit
  rester sous 16 777 216 points, au-delà un iPad d'avant iOS 18 la rend vide. Elle en fait 16,3 millions : le prochain lot
  d'images devra sortir d'autres personnages de la planche.
- Cahier : docs/conception/2026-12-26-actions-quinquin.md.

## D40 — Quinquin est celui de l'Histoire V05 ; l'épuisette ouvre un duel (27/12/2026)
Rodolphe a tranché : « mets Quinquin en sweat rouge, il doit être identique à la bible », et « ok pour le duel ».
- La référence est l'image de l'Histoire V05 (`BMC_Histoire_01_V05.docx`, les quatre premières images) : bob rouge à liseré
  blanc, sweat à capuche rouge (chevron, deux bandes par manche, cordons), avant-bras nus, jean à revers clair, bottines
  marron à semelle crème, cheveux châtains en mèches, yeux bleus, pansement sur la joue droite, sac de cuir et natte
  roulée. La Bible illustrée ne montre pas Quinquin. Les images Godot (béret blanc, foulard) et le GIF du réveil, d'une
  autre tenue, ne comptent plus. Le ciré jaune (D16) disparaît du héros.
- Son corps, ses poses et sa taille ne changent pas : seule la tenue est neuve (`art/kit/figure_hoodie.py`).
- Prendre une bestiole au filet ouvre un duel, elle n'est pas capturée d'un coup. Approchée à pas de loup, elle est
  surprise : `caught({ surprised })` (src/app/actions.js) le dit au duel, qui donnera l'avantage. Le duel lui-même arrive
  avec le combat, qui n'est pas encore dans cette branche.

## D41 — Quinquin est celui du pack de pêche ; les objets se cachent dans ce qui se casse (28/12/2026)
Rodolphe a tranché : chapeau de paille, « absolument identique » à ses fichiers. Remplace la tenue de D40 ; le duel de D40 demeure.
- Marche, course et gestes sont ses images, point pour point (`art/pieces/hero_pack.py`, lues dans `zone 1/BMC_Quinquin_Peche_V03.zip`).
  Rien n'est repeint. Il n'a pas dessiné de serpe : couper se fait à la main.
- Aucun objet n'est à nu sur la carte. Il est caché à la case où Rodolphe l'a posé (`maquettes/zonage-marais/objets-places.json`,
  seule source) : dans le décor déjà là, dans un arbre que l'on secoue, sinon dans son tonneau (`cachettes.json`, `cachettes.py`).
  Posé où rien ne se casse (un rempart), il va dans la cachette libre la plus proche ; son fichier ne change pas.
- Un coup suffit : au pied, à la canne ou à l'épuisette, selon l'outil en main. Les durées et les éclats sont ceux de son pack
  (`src/app/stash.js`). L'objet attend qu'on le ramasse ; il n'est donné qu'une fois, et la partie s'en souvient.

## D42 — Les bestioles sauvages vivent sur la carte ; seul le joueur engage (28/12/2026)
Demande de Rodolphe, conception `docs/conception/2026-12-28-bestioles-sauvages.md`. Marcher ne déclenche jamais rien.
- Leurs places sont tirées dans les zones de Rodolphe (`maquettes/zonage-marais/zonage.json`, seule source) par `habitats.py`, à la
  fabrication de la carte. Tous les nombres (présence, durées, distances) sont dans `src/wild/settings.js`, provisoires.
- Leurs images sont celles du labo (`art/sources/marsh_wild.png`, 64 points), réduites à 50 % : un peu plus petites que Chiconou (71 %), choix de Rodolphe. Elles restent hors planche : huit
  emplacements, remplis à la demande (`showStrip`), donc huit bestioles au plus à l'écran.
- Une cachée sort à son horloge, pas au passage du joueur. Dans l'eau, on ne voit qu'une ombre : elle attend la pêche.
- L'appât (`src/wild/bait.js`) est permanent. Vient une bestiole dont la zone couvre l'endroit et dont le type l'aime.
- Adopter suit les règles de la V18 ; un rôle inconnu a une agressivité moyenne (48). Épuisette et Combattre sont verrouillés.
- La sauvegarde du sac garde aussi les adoptées, le respect et les places vides (`profile.wild`).

## D43 — La pêche est celle de la V03 ; l'épuisette suit la V18 (28/12/2026)
Rodolphe : « continue avec la pêche et l'épuisette », puis « go autonomie ». Remplace la pêche de D39 (tenir, relâcher, ramener).
- Règles, tirages, durées, gestes, jauge et mots viennent de `zone 1/BMC_Quinquin_Peche_V03.zip` (`src/core/fishing.js`,
  `src/app/angling.js`). Sans appât, un objet (10 % de trésors) ; avec la Bouillette, une bestiole.
- Ce qui mord dépend de l'endroit : les bestioles pêchables dont la zone couvre le bouchon (`zonage.json`). Une ombre à 4 cases au plus
  vient au bouchon, et c'est elle qui mord. Hors zone, la Bouillette ne prend rien et le jeu le dit.
- L'épuisette (V18) : à 50 % de Forme ou moins ; l'essayer ferme l'adoption ; un raté ajoute 20 d'agressivité.
- Provisoire, choisi sans Rodolphe (`src/wild/settings.js`) : une prise de la ligne arrive à 50 % de Forme ; les chances par rareté
  (70, 55, 40, 25 %) ; 30 % de fuite après un raté ; la surprise, à pas de loup, retire 15 d'agressivité.
- Restent dans son labo : la « Première pêche » volée par la marmotte (elle attend la mission 1) et la variante de couleur (0,5 %).
- Face à l'eau, l'outil « Auto » pêche. Les vers et sauterelles ne servent plus d'appât.

## D44 — Le sac est l'écran de Rodolphe, tel quel (28/12/2026)
Rodolphe : « continue avec le sac […] les mêmes styles […] c'est super important ». Remplace le sac de D39.
- Sa page, son style, ses scripts et ses images sont lus dans `zone 1/BMC, les écrans du jeu (2).zip` à l'assemblage
  (`outils/bag_screen.py`) et affichés dans un cadre à part. Rien n'est recopié ni redessiné ; les retouches sont la liste `PATCHES`.
- L'état de son écran est branché sur la partie (`src/app/bag_screen.js`) : objets, briques, ligne de pêche, villes, quêtes.
- Ses règles : 99 au plus de chaque objet, un seul des appâts, outils de capture et bricoles.
- Choisi sans Rodolphe : ce qui n'est pas dans ses 42 objets (planches, clous, poissons de D39) devient des briques, au tiers du prix ;
  les plantes de Solange vont dans la poche Quête ; les petites bêtes prises au filet repartent ; l'équipe est Chiconou seul ; le menu
  du haut (Bestiaire, Épicerie) est remplacé par « Fermer le sac ».

## D45 — Le combat est le labo V18 de Rodolphe, tel quel (28/12/2026)
Rodolphe a choisi la V18 et rebranché sa clé. Elle est copiée dans `maquettes/labo-combat-v18/`. Remplace la V03 comme référence.
- Sa page, son moteur, ses animations, ses images et sa musique sont lus dans son `index.html` à l'assemblage (`outils/fight_screen.py`)
  et affichés dans un cadre à part. Rien n'est recopié ni redessiné ; les retouches sont la liste `PATCHES`. Seules les bestioles du
  marais et dix décors sauvages sont embarqués (17 Mo sur 40).
- « Combattre » ouvre l'écran (`src/app/fight_screen.js`). La Forme, l'humeur et l'adoption fermée passent de la rencontre au combat,
  et reviennent si l'on quitte. Aliments et outils de capture sont ceux du sac.
- Ses règles : la bestiole est au niveau de celle de Quinquin (jusqu'à D92 : elle a le sien) ; Forme pleine à chaque combat ; une équipe de cinq, Chiconou compris (D46), les
  suivantes au refuge. Dès la première recrue, son écran de préparation permet de choisir qui se bat et ouvre le Refuge.
- Choisi sans Rodolphe : Chiconou commence au niveau 5 (celui de son sac ; 1 depuis D92) ; une bestiole battue revient après une demi-journée ; perdre
  ne coûte rien ; une prise de la ligne se bat sur le ponton ; en ville, au village et au bois, le décor suit le sol.

## D46 — Le bestiaire et l'épicerie sont ceux de Rodolphe, tels quels (28/12/2026)
Rodolphe : « branche le bestiaire et l'épicerie ». Même page, même zip et même cadre que le sac (D44) ; retouches dans `PATCHES`.
- Le bestiaire s'ouvre par le menu du sac. Capturées : Chiconou et les recrues ; aperçues : celles que l'on a vues à l'écran, hors de
  l'eau (`profile.wild.seen`). « Mettre en équipe » vaut pour le combat. Seules les images du marais sont embarquées.
- L'épicerie ne s'ouvre que chez Ginette, quand elle a fini de parler (`src/core/errands.js`). Prix et articles sont les siens.
- Choisi sans Rodolphe : l'équipe compte cinq bestioles, Chiconou compris et toujours présent ; le combat garde donc quatre recrues
  au lieu de cinq ; la Forme montrée partout est celle du combat ; Fricadou reste dessiné au comptoir de l'écran.

## D47 — Retours d'essai du 28 décembre : tailles fixes, équipe, santé, pêche à la jauge, serpe, encarts

Demandé par Rodolphe après avoir joué. Remplace la pêche de D43 (menu, choix de l'appât) et la « pleine Forme hors du combat » de D46.

- **Écrans** : la source devient `zone 1/BMC, les écrans du jeu (1).zip` (commit 6c5010c), avec le numéro de chaque starter au milieu du cadre.
  Nos ajouts vivent à part (`src/page/bag_fit.css`, `bag_fit.js`, `bag_team.js`). Le cadre remplit la fenêtre et garde sa taille ;
  rien ne défile, une liste trop longue se feuillette. Le sac dit le moment de la journée ; la nuit est celle des bestioles (`WILD.dusk`, `WILD.dawn`).
- **Bestiaire** : la fiche montre niveau, Forme, XP, stats expliquées, attaques, famille, calculées par son moteur de combat (`Duel`), jamais recopiées.
  Onglet Équipe : cinq places et le refuge. Celle de tête ouvre le combat (`wild.lead`).
- **Santé** : une bestiole garde ses coups après le combat (`healthOf`, `setHealth`, `src/core/satchel.js`). Elle se repose en une demi-journée du jeu ;
  K.-O., elle ne se bat plus avant d'avoir retrouvé un quart de sa Forme. Les aliments du sac la soignent, selon ses règles.
- **Icônes d'attaque** : remplacées par celles de Rodolphe (D49).
- **Eau** : une bestiole n'y est qu'une tache anonyme, grosse selon sa taille et sa rareté.
- **Pêche** : Espace tenu règle la distance, les flèches le côté ; on lâche, ça mord, on mouline sans casser le fil, puis on arrête le curseur dans le vert
  (largeur et flottement selon la rareté). Le jeu ne dit jamais si l'eau est habitée. Un appât posé dans l'eau attire jusqu'à trois taches.
  La sauce samouraï et le jeton se posent au sol, jamais sur la ligne (règle de son écran).
- **Récolte** : nids, nasses, cagettes, brouettes… se cassent ; la serpe coupe tous les végétaux debout, pas les arbres. Les roseaux coupés laissent passer, même sur l'eau.
- **Encart d'action** (`src/app/action_sign.js`) et **rencontre** (`src/wild/meeting_card.js`) : boutons, police et cadres de son inventaire.

## D48 — L'équipe se range en glissant, les bestioles évoluent (28/12/2026)

Demandé par Rodolphe après essai : glisser-déposer pour l'ordre de l'équipe, une fiche Famille plus belle et où l'on évolue vraiment.

- **Ordre** : `wild.order` (`teamOf`, `src/core/satchel.js`) remplace `wild.lead`, relu des anciennes parties. Le geste est celui de son sac (`glisser.js`).
  Lâcher sur une place range l'équipe ; depuis le refuge, équipe pleine, la bestiole prend la place visée. Le starter ne va pas au refuge.
- **Évolution** : `evolve` (`src/core/satchel.js`), depuis la fiche du bestiaire (`src/page/bag_team.js`). Règles et mots du labo V18 (LISEZ-MOI,
  « Évolutions dans l'équipe ») : dans l'équipe, manuelle, confirmée, définitive, sans seuil de niveau ; niveau, XP, confiance, coups et place gardés ;
  refusée si la forme est déjà possédée. Le labo ne l'ouvre qu'à quatre bestioles hors du marais ; choisi sans Rodolphe : ouverte à toutes
  celles du marais qui ont une suite dans son registre, Chiconou compris (`companion.code`, `starterOf`).
- **Images** : les 22 formes évoluées sont embarquées, combat et bestiaire (+8,6 Mo). Sur la carte, Chicosta et Chicogne suivent Quinquin avec les
  images du bestiaire (`showPicture`, `COMPANION_SLOT`) ; elles n'ont pas de cycle de marche dessiné : elles trottinent.
- **Starters sur le bord du sac** : sur téléphone tourné, la piste s'arrêtait avant les boutons ; elle fait maintenant toute la largeur, devant eux.

## D49 — On change d'équipe au refuge, et les trésors font grandir les stats (28/12/2026)

Demandé par Rodolphe : l'équipe ne se change qu'au refuge ; depuis l'encart Équipe, des objets augmentent Forme, Couenne, Pif, Jus, Frite ou Patate.

- **Refuge** : les échanges ne s'ouvrent que dans la maison de Solange (`atRefuge`, espaces `refuge-…`). Ailleurs, on voit le refuge et on ne
  change que l'ordre. L'écran de préparation du combat n'ouvre plus le refuge du labo. Une capture rejoint toujours l'équipe s'il y a une place.
- **Objets** : `src/core/training.json` est la seule source (objet, stat, gain, maximum). Choisi sans Rodolphe : les six trésors, qui ne servaient
  qu'à être revendus, donnent chacun une stat ; Étoile de mer Forme +3, Fossile Patate +1, Coquille Couenne +1, Clochette Frite +1, Ambre Pif +1,
  Pièce d'or Jus +1 ; cinq de chaque au plus par bestiole. Ils se revendent toujours.
- **Gardé** : `plus` dans la fiche de la bestiole (et du starter), en points ; ajouté par `grow` (`src/core/satchel.js`) au combat comme au bestiaire,
  jamais écrit dans les stats du registre. Il reste après l'évolution.
- **Icônes d'attaque** : celles de Rodolphe (`zone 1/BMC_Icones_V02.zip` depuis D56), lues par `outils/fight_screen.py`.
  `src/da/action_icons.json` ne garde que nos dessins pour les gestes et trois stats.

## D50 — Une bestiole livrée après le labo : Silurne (28/12/2026)

- **Une ligne par bestiole** dans `art/sources/added_creatures.json` (archive, fiche, atlas, appât, icônes). `outils/added_creatures.py` lit la fiche et
  l'image dans le zip de Rodolphe ; le combat, le bestiaire et la carte s'en servent. Rien n'est recopié.
- **Pêche** : la nuit, avec de la Bouillette, dans toute l'eau du marais (sa fiche), 15 % des touches là où d'autres espèces nagent.
- **Taille** : `drawn: 64` dans `art/sources/marsh_wild.json`, soit deux cases de long. Une image plus haute que 32 points prend l'emplacement
  `wildlarge` (`src/da/pieces.js`) ; elle est posée à côté de Quinquin quand la berge est assez large.
- Sa fiche dit « Proposé » : ses stats restent à confirmer. Icônes d'attaque empruntées à d'autres sorts, faute des siennes.

## D51 — Le grimoire des sorts joue dans les combats (28/12/2026)

- **Source** : `zone 1/BMC_Sorts_V02.json`, lu par `outils/spell_book.py`. Ses statuts y sont en mots ; `src/core/status_effects.json` porte les
  chiffres, et l'assemblage s'arrête si l'un d'eux n'est pas dans sa phrase.
- **Moteur** : `src/page/fight_spells.js`, posé sur `Duel` du labo V18 avec la même interface. Une attaque neutre joue le geste de contact, une
  attaque de type le projectile, le reste l'aura : les animations du labo ne changent pas.
- **Choix des sorts** : volet Attaques du bestiaire (`src/page/bag_spells.js`), libre hors combat ; `spells` dans la fiche de la bestiole (rangs du
  grimoire), gardé à l'évolution. L'ultime a sa place au niveau 50. « Passer » rend 25 % du Jus.
- **Maux qui durent** : `ailments`, repris au combat suivant. Choisi sans Rodolphe : ils passent quand la Forme est revenue à 100 % (repos ou repas).
- **Bestiole sauvage** : son coup gratuit, sa plus forte attaque, ses deux derniers sorts appris, et l'ultime au niveau 50. Choisi sans Rodolphe.
- **Silurne** n'est pas dans le grimoire : les quatre attaques de sa fiche suivent le modèle d'un sort de base équivalent.
- Sans objet pour l'instant : Enracinement (on ne change pas de bestiole en combat) et ce qui vise un allié.

## D52 — Chaque bestiole a son niveau d'évolution, et une attaque apprise s'annonce (28/12/2026)

Demandé par Rodolphe : l'évolution dépend de la bestiole et de ses caractéristiques ; message en fin de combat et pastille dans l'encart Équipe.

- **Niveaux** : `src/core/evolution_levels.json`, seule source, à corriger ligne par ligne. Aucun de ses fichiers ne les donnait : valeurs proposées
  d'après la somme des stats et la rareté de la forme suivante (16 à 25 pour la première évolution, 38 pour Chicogne).
- **Attaque apprise** : `src/page/fight_lesson.js` l'annonce et la fait prendre dans la fiche livrée (D114, qui remplace les boutons d'attaque du labo). `fresh` (fiche de la bestiole)
  garde ce qui n'a pas été regardé ; ouvrir le volet Attaques l'efface.

## D53 — Les plantes à couper, refaites dans le trait des bestioles, et cinq espèces de plus (28/12/2026)

Demandé par Rodolphe : les cinq espèces de réserve « à couper, avec des jolis dessins correspondant à leur représentation réelle, très vivide »,
et les 23 espèces refaites « dans le style des petites bestioles en combat ». Planche et scène validées par lui avant l'intégration.

- **Dessin** : cerne sombre, trait intérieur côté ombre, aplats francs (`art/kit/vivid.py`), couleurs dans la charte (`VIVID`, `art/kit/charter.py`),
  sans le gain de vivacité des autres rampes. Plantes sauvages : `art/pieces/marsh_vivid.py` ; légumes : `marsh_gardens.py`. Les anciens dessins sont
  retirés. Inchangés : nénuphars, morène, populage, cardamine, arbres, arrosoir.
- **Nouvelles** : massette à feuilles étroites, scirpe des lacs et hottonie dans l'eau ; lysimaque commune (bloque) et menthe aquatique (se
  traverse) sur la berge. Semées par `art/maps/flora.py` sous les limites de D23 ; toutes les cachettes de Rodolphe gardent leur place et leur décor.
- **Densité** : les touffes cernées font une case de large ; à six par case elles se brouillaient. Roseaux : deux par case ; jonc et herbe haute : une
  (`grandesTouffes`, `src/rendu/pose.js`). Remplace les bords effilochés de D23 (`bordsDefaits`), qui n'avaient de sens qu'avec six brins.
- **Récolte** : la serpe (D47). Choisi sans Rodolphe : massette fine et scirpe donnent de la fibre, les trois fleurs des briques ; pas d'objet neuf.
- **Index des pièces** : plafond du test porté de 72 000 à 73 000 octets (72 409 mesurés, 71 995 avant ces cinq pièces).

## D54 — Changer de bestiole en combat, et l'appât qui se lance comme la ligne (28/12/2026)

Demandé par Rodolphe : pouvoir changer de bestiole en plein combat ; vers le sud, l'encart « Pêcher » cachait l'eau visée ; l'appât, trop gros sur
l'eau, doit se lancer avec la jauge de la ligne, couler, puis laisser le joueur viser à côté.

- **Relais** : `src/page/fight_relay.js`, sur le bouton Équipe du labo, qui y était verrouillé. Règles de son grimoire : changer prend le tour,
  l'adversaire joue ; l'Enracinement l'interdit. Choisi sans Rodolphe : après un K.-O., le remplacement ne coûte pas de tour ; le combat n'est perdu
  que si plus personne ne tient debout ; l'XP va à celle qui finit. Celle qui sort garde Forme, Jus et maux. « Un allié est K.-O. » compte l'équipe. (L'échange et ce qui reste à celle
  qui sort : D117.)
- **Appât** : `throwBait` (`src/app/angling.js`), même jauge, mêmes distances (5 cases) que la ligne. Dans l'eau il disparaît ; des ronds disent où.
  Les taches qu'il attire restent autour et ne vont qu'au bouchon tombé à 1,6 case au plus (`WILD.bait.water.near`, provisoire).
- **Vue libre** : l'encart « Pêcher » est toujours au-dessus de Quinquin ; face au nord, le cadre de la jauge passe sous lui.

## D55 — Les arbres du marais dans le trait des bestioles (28/12/2026)

Demandé par Rodolphe, à la suite de D53 : le saule têtard, l'aulne et le saule cendré, deux dessins chacun (`art/pieces/marsh_trees.py`).

- **Dessin** : le trait de `art/kit/vivid.py` ; masses de feuilles festonnées en aplats, tons `willow` et `sallow` ajoutés à la charte (`VIVID`).
  Têtard argenté à longues feuilles, aulne vert profond à cônes bruns, saule cendré vert tendre.
- **Inchangé** : tailles, pieds, places sur la carte ; les arbres ne se coupent pas (D47). Le grand arbre de Bourrasque et les arbres de la côte
  gardent leur dessin.

## D56 — Les 21 bestioles du carnet, leurs animations et leurs icônes (29/12/2026)

Demandé par Rodolphe : les icônes V02 remplacent les V01, puis les animations V21 ; ce que ses fichiers ne donnent pas peut être inventé, dans
la logique et les fourchettes du jeu.

- **Sources** : noms, types, attaques, poses et effets dans `zone 1/BMC_Ajout_Animations_V21.zip` ; icônes dans `zone 1/BMC_Icones_V02.zip`. Rien n'est
  recopié. Ce que j'ai proposé est dans `art/sources/carnet_creatures.json` (stats, rôle, rareté, nuit, origine, sorts prêtés) et dans
  `src/core/evolution_levels.json`. Totaux de stats : 116 à 120 pour les bases, 125 à 136 pour les évolutions.
- **Familles** : neuf bases qui se pêchent (169 à 177) et douze évolutions (178 à 189), dont sept de bestioles du labo. Quatre attendent leur zone :
  Phocapitaine, Maroigneur, Gaufournaise, Amiraille.
- **Sorts** : les quatre de sa fiche, puis huit appris du niveau 3 au 50, empruntés au grimoire (`learns`) ou gardés de la forme d'origine, avec le
  bonus d'évolution du grimoire. Un sort porte le numéro de son icône.
- **Combat** : `outils/carnet_motion.py` reprend les retouches de son `installer.cjs` et son `motifs.js`, posées sur le labo V18.
- **Bestiaire** : ses poses dans la grille animée du labo. Icônes, grimoire et planches ne sont embarqués qu'une fois (`fightData`).
- **Carte** : les neuf bases sont dans l'outil de zonage ; elles n'apparaissent dans l'eau qu'une fois placées par Rodolphe et la carte refaite.
- **Numéros** : Silurne portait le 169, celui de Bacôtin ; il devient le 190. Les anciennes sauvegardes sont converties (`NUMBERS`).
- **Pêche** : une prise arrive à 100 % de Forme (elle arrivait à 50 %, choix fait sans Rodolphe en D43). L'épuisette demande toujours 50 % ou moins.
- **Outil de zonage** : une page restée ouverte d'avant l'ajout effaçait les bestioles qu'elle ne connaissait pas (reproduit : 71 zones, puis 59).
  Le serveur refuse maintenant ce qui vient d'une page périmée, et la page se recharge seule (`edition`, `servir.py`).

## D57 — Objets, ouvrages, petites bêtes et grands arbres du marais dans le trait des bestioles (29/12/2026)

Demandé par Rodolphe, à la suite de D53 et D55. Il a refusé une passe automatique de recoloration (« quasiment identique à ce qu'on avait ») :
chaque pièce est redessinée. Style validé par lui sur planche, puis sur captures du jeu.

- **Objets posés** : les 32, dans `art/pieces/marsh_objects_vivid.py` (les outils du trait et dix objets) et `marsh_objects_vivid_gear.py` ; les quatre
  anciens modules `marsh_objects_*` sont retirés. L'arrosoir aussi (`marsh_gardens.py`).
- **Végétation** : nénuphars, morène, populage, cardamine, restes et éclats ; le grand arbre de Bourrasque, la héronnière et l'épave dans
  `marsh_landmarks_vivid.py` (remplace `marsh_landmarks_3.py` et `marsh_landmarks_more_2.py`). Remplace ce que D53 et D55 laissaient inchangé.
- **Ouvrages** : pontons, pont de bois, bacôve, pont de pierre, les deux vannes. Les règles de D23 (plancher d'un seul tenant, longeron dehors) tiennent.
- **Petites bêtes** : libellules, papillons, canards, gardon, grenouille ; mêmes images d'animation, un peu plus grandes.
- **Inchangé** : noms, tailles d'image, ancres, places sur la carte ; bâtiments, remparts, sols et bateliers gardent leur dessin.
- Matières ajoutées à la charte (`VIVID`) : `timber`, `teak`, `steel`, `blue`, `ink`, `stone`. `ribbon` (`art/kit/vivid.py`) calcule dans la seule
  fenêtre de la feuille : même image, plus vite.

## D58 — Le grand arbre de Bourrasque, sa pièce et sa clairière (29/12/2026)

Rodolphe : « majestueux, gigantesque, impressionnant, beau, animé », « une pièce pour l'arbre », « des lucioles autour des petites lumières », « le carré
d'herbe devant l'arbre n'est pas très naturel », « une orée des différentes plantes ». Validé par lui sur films et captures. Remplace l'arbre de D57.

- **L'arbre** (`art/pieces/marsh_great_tree.py`) : environ 20 × 17 cases, en couches (dos, tronc, deux rideaux de rameaux, trois houppiers, lumières de
  nuit) que le jeu de tuiles nomme (`couches`) ; chacune prend le vent à son rythme, les rameaux par le bas (`bas`). Il s'ouvre autour du héros qu'il cache.
- **La vie** (`src/app/great_tree.js`) : feuilles et pétales, bourrasque toutes les 11 s, oiseaux blancs le jour, lucioles dans les rameaux et autour de
  chaque petite lumière (`glows` d'une pièce, `luit` dans l'index). La caméra monte de 3,9 cases au plus quand on s'approche du pied.
- **La pièce** (`art/pieces/marsh_tree_room.py`, plan `grand_arbre`) : un seul niveau de 13 × 10 cases, coins rognés ; une construction peut désormais avoir
  une porte et un intérieur (`CONSTRUCTION_ROOMS`).
- **La clairière** (`art/maps/glade.py`) : parvis de terre arrondi, prairie fleurie, deux rangs de massifs, trois espèces au plus côte à côte (D23). L'emprise passe
  de 3 × 2 à 5 × 2 cases : le remplissage automatique a changé ou déplacé une centaine de petits objets ailleurs sur la carte ; cachettes et objets, non.
- **Les fleurs hautes** ne poussent plus en rang : un petit décalage dans leur case (`epars`), sur toute la carte.
- **La planche** se range sans trous (`src/da/habillages.js`) : 2 304 × 7 273 mesurés avant versement, pour 7 281 qu'un iPad d'avant iOS 18 accepte.
  Rodolphe : « on s'en fout de la limite ».

## D59 — Les quêtes : une fiche par quête, un seul moteur (29/12/2026)

Demandé par Rodolphe : ses 20 quêtes secondaires, pour développer ensuite facilement la quête principale. Il a choisi le moteur à fiches et deux compteurs
séparés, réputation au village et respect des bestioles. Conception : `docs/conception/2026-12-29-quetes.md`.

- **Sources** : textes, quantités, icônes et journal sont lus dans `zone 1/BMC_Quetes_Z01_V01.zip` (`outils/quest_book.py`). `src/core/quest_steps.json` n'ajoute
  que l'habitant, les étapes, les répliques et la prime en chiffres ; l'assemblage s'arrête si la prime en briques n'est pas celle de sa phrase.
- **Moteur** : `src/core/quests.js` (règles, `STEP_KINDS`), `src/app/quest_talk.js` (dans la partie). Il remplace `errands.js` (D39) : les missions de Papa et de Solange
  sont deux fiches, absentes du journal ; les anciennes sauvegardes sont reprises où elles en étaient.
- **Récolte** : un décor coupé donne l'objet de la quête tant qu'il en manque, sinon son butin d'avant. Ces objets (`quest`, `src/core/items.js`) vont dans la poche Quête.
- **Journal** : sa page, dans un cadre, par « Quêtes » dans le menu du sac. Il ne montre que les quêtes déjà proposées, et c'est la partie qui coche.
- **Choisi sans Rodolphe** : parler à l'habitant suffit pour accepter ; QS02 demande la serpe, que Solange confie ; une bestiole surgit une fois sur cinq à la récolte ;
  la réputation part de 50 sur 100.

Ne vaut plus si : une quête doit pouvoir s'abandonner ou échouer ; deux quêtes en cours se disputent le même objet.

## D60 — Le gestionnaire de quêtes, et les légumes se coupent (29/12/2026)

Demandé par Rodolphe : « gestionnaire des quêtes (sélectionner une quête), étape de la quête, etc. (RPG classique) » et « on peut couper les légumes des
potagers (il le faut) ».

- **Étapes** : une par objectif de sa fiche, dans l'ordre ; l'assemblage s'arrête si les deux nombres diffèrent. Arriver et récolter passent tout seuls (`STEPS_ALONE`).
- **Quête suivie** (`profile.tracked`) : la dernière acceptée, ou celle choisie par « Suivre cette quête » dans son journal.
- **À l'écran** (`src/app/quest_tracker.js`) : titre, étape et compte sous le nom du lieu ; une flèche autour de Quinquin et une étoile sur la mini-carte mènent
  au décor attendu le plus proche ou à l'habitant, à sa porte s'il est chez lui. Toucher l'encart ouvre le journal.
- **Journal** : étapes faites cochées, étape en cours en avant. Les missions de Papa et de Solange y entrent, hors du compte des 20 (remplace D59).
- **Légumes** : les six cultures se coupent dès que Quinquin a la serpe, sans la prendre en main (remplace D47 pour elles). De même, canne en main, il coupe.

## D61 — Le journal V03 et les deux encarts (29/12/2026)

Demandé par Rodolphe : brancher sa V03, puis « encart quête principale et secondaire ».

- **Source** : `zone 1/BMC_Quetes_Z01_V03.zip` remplace la V01 (D59) : quête principale, 39 portraits, objets de quête. L'habitant qui donne une quête est celui de son portrait.
- **Quête principale** (`src/core/story.js`) : `profile.story` a la forme de son journal (départ, approche, duel, remise). C'est la partie qui la fait avancer : ses
  boutons de suivi à la main sont retirés. Une partie commence avant le prologue depuis D62.
- **À l'écran** : la principale, puis la secondaire suivie, chacune avec son étape ; en toucher une ouvre sa page du journal.
- **Caché pour l'instant** : ses 23 petites quêtes du village, et les quêtes pas encore proposées dans la fiche d'un habitant.

Ne vaut plus si : les 23 quêtes du village entrent dans le jeu.

## D62 — Le prologue se joue : « Le premier remède » (29/12/2026)

Demandé par Rodolphe : la V03 puis la quête principale. Il a tranché : Grand-père est un nouveau personnage ; tout le monde recommence.

- **Déroulé** (`src/app/prologue.js`) : le réveil dans la chambre, le sac, la canne donnée par Papa, un départ sur quatre choisi auprès d'un proche, la
  bestiole (Adoption ou Capture), le duel du Minot dans les rues au retour, la remise à Maman. Consignes et récits viennent de son `principale.json` ;
  les répliques en ch'ti sont de nous (`src/core/prologue_lines.json`).
- **Sauvegarde** : la clé devient `bmc-jeu-sac-2`. L'ancienne partie reste dans le navigateur, sans être lue. Les adresses des contrôles (`?carte=`,
  `?sac=`…) sautent le prologue et commencent avec Chiconou ; `?prologue=1` le force.
- **Fermé jusqu'à la remise** : quêtes du village, bestioles sauvages, pêche (sauf au vieux ponton pour le départ de Papa), étal de l'épicière.
- **Adoption ou Capture** : respect à 60 ou 35, confiance de la bestiole à 60 ou 40. Quinquin ouvre le duel s'il a adopté, le Minot s'il a capturé.
- **Duel** : son ajout `BMC_Ajout_Minot_V18.zip`, tel quel. Le Minot oppose sa bestiole contraire, au même niveau (celui du départ : 5, puis 1 depuis D92) ; pas de fuite.
  Perdre ne bloque rien : l'ingrédient de secours prend le relais.
- **Lieux** : le repère de la mare est au milieu de l'eau, l'argile est donc posée sur la berge sud (152, 148).

Ne vaut plus si : une partie doit survivre à un changement de prologue (il faudra convertir au lieu de changer la clé) ; le refuge ouvre avec la remise.

## D63 — QS09 et les trois pêcheurs des pontons (29/12/2026)

Suite des quêtes secondaires (D59) : « Le collectionneur de poissons », la première quête de pêche.

- **Les pêcheurs** (`src/biomes/marsh_fishers.js`) : le n° 1 au ponton est, la n° 2 au ponton nord, le n° 3 au ponton sud, dessinés d'après les
  portraits de sa V03. Chacun se tient sur la berge, au pied du ponton (`PIERS`, `art/maps/landmarks.py`), jour et nuit. Seul le n° 1 a une quête.
- **Étape `fish`** (`src/core/quests.js`) : une prise compte dès qu'elle est au bout de la ligne, gardée ou relâchée, comme le dit sa fiche.
  Deux fois le même poisson compte une fois. L'épuisette ne compte pas.
- **Étape `note`** : un objectif de sa fiche qui ne fait que préciser une règle ; elle passe toute seule.
- **Flèche** : elle mène à la zone la plus proche d'un poisson qui manque encore.
- **Récompense** : ses « 2 objets de soin » sont deux gaufres lilloises, comme pour Solange.

Ne vaut plus si : Rodolphe choisit d'autres objets de soin ; une quête demande un poisson pris à l'épuisette.

## D64 — Les duels des habitants : QS12 et QS13 (29/12/2026)

« Le champion du ponton » (le pêcheur du ponton est, après QS09) et « La revanche du maraîcher » (Maurice, après QS02 ou QS03).

- **Équipes** : celles de ses fiches, noms et niveaux (baissés depuis D94), lues à l'assemblage (`"team": "equipe"`, `outils/quest_book.py`) ; jamais recopiées.
- **Déroulé** (`src/app/quest_talk.js`) : un panneau montre l'équipe adverse et demande d'accepter ; les bestioles se suivent, un combat chacune.
  L'équipe de Quinquin est soignée avant le premier, puis garde ses coups. Perdre renvoie au début du duel, sans rien coûter d'autre.
- **Écran** : celui du Minot (D62), avec le nom de l'habitant. Aucun dresseur n'est dessiné derrière sa bestiole pour l'instant :
  Rodolphe dessine le pêcheur et Maurice, sur le modèle de sa planche du Minot.
- **Revanche** : le pêcheur la propose une fois battu ; elle ne rapporte que l'expérience des combats. Maurice a de nouvelles répliques.
- **Étapes** : `accept` et `duel` (`src/core/quests.js`). Une étape `note` se passe dès qu'on y arrive (remplace le passage automatique de D63).
- **Récompense** : ses « 2 objets de soin » sont deux gaufres lilloises, comme D63.

Ne vaut plus si : Rodolphe dessine d'autres dresseurs de combat ; un habitant doit changer d'équipe à la revanche (QS14).

## D65 — « Le caïd des marais » (QS14) et sa revanche renforcée (29/12/2026)

- **Le caïd** (`src/biomes/marsh_villagers.js`, dessiné d'après son portrait) se tient sur la place de 9 h à 22 h. Ce fichier reçoit les habitants de
  ses fiches qui n'étaient pas au village.
- **Revanche** : sa fiche promet « une équipe renforcée » sans la détailler. Ce sont ses quatre mêmes bestioles, trois niveaux de plus (`stronger`).
- **Récompense** : 120 briques et +5 de réputation, une seule fois.

Ne vaut plus si : Rodolphe donne la composition de l'équipe renforcée.

## D66 — L'encart de parole : le portrait, ce qu'il dit, et les réponses (29/12/2026)

Demandé par Rodolphe : « un portrait bien dessiné du personnage, un petit encart avec à côté ce qu'il dit […] et mettre les décisions aussi dedans ».

- **Portraits** : ceux de sa V03, tels quels. La planche est embarquée une fois (`QUEST_BOOK.faces`) et sert aussi au journal. Un habitant sans
  portrait arrête l'assemblage, sauf Pépère Marcel, absent de sa planche.
- **Un seul encart** (`src/app/speech.js`) pour les paroles et les décisions (départ, Adoption ou Capture, duels). Une bestiole y montre son image du
  bestiaire. Un récit que personne ne dit n'a pas de portrait.
- La rencontre d'une bestiole sauvage garde son propre panneau (D42).

- Les réponses de Quinquin restent des boutons, sans son portrait (choix de Rodolphe).

Ne vaut plus si : Rodolphe veut voir Quinquin répondre.

## D67 — Les deux autres pêcheurs : QS10 et QS11 (29/12/2026)

- **« La légende des deux têtes »** (la pêcheuse du ponton nord) : pêcher un Anguibulle à son poste, au nord-ouest de son ponton. Il reste rare : aucune
  aide au tirage. Une fois la quête finie, les trois pêcheurs en parlent (`later`, par habitant, dans `src/core/quest_steps.json`).
- **« Le message en bouteille »** (le pêcheur du ponton sud) : la bouteille mord au premier lancer près de son ponton (`haul`) ; trois indices, chacun
  dans un lieu qui existait déjà (`trail` : l'abri de briques, la cabane abandonnée, l'épave) ; le coffre sort de la berge d'en face (`dig`).
- **La photographie** est la nôtre (`art/pieces/quest_objects.py`) : sa fiche la promet sans image. Elle se garde dans la poche Quête (`keepsake`).
- Ses « 3 objets de soin » sont trois gaufres lilloises, comme D63.

Ne vaut plus si : Rodolphe dessine la photographie ; la carte déplace l'un des trois lieux (cases écrites dans la fiche).

## D68 — Ramasser, compter, reconnaître (29/12/2026)

- **Un objet cassé se ramasse tout seul** quand Quinquin est à côté (`src/app/stash.js`). Tout ce qui entre au sac s'annonce au même endroit, en haut
  au centre (à droite sur téléphone) : l'image et le nom, sans cadre (`note`, `src/app/satchel_view.js`). Sac plein : la même ligne, en rouge.
- **En automatique, la serpe passe avant la canne** quand une plante est devant lui au bord de l'eau (`src/app/actions.js`).
- **En combat, un bouchon par bestiole** de chaque équipe, gris quand elle est K.-O. (`compter`, `src/page/fight_relay.js`) ; rien à un contre un.
- **L'encart des quêtes** a l'habillage de l'inventaire : étapes cochées, et sous l'étape en cours l'image de ce qu'on cherche (`questTargets`,
  `src/app/quest_icons.js`). Une bestiole jamais croisée reste une ombre.

Ne vaut plus si : Rodolphe redessine l'encart ou l'avis de ramassage.

## D69 — Les quêtes se choisissent et se rangent (29/12/2026)

- **Accepter ou refuser** : l'habitant propose, le joueur tranche. S'il suit déjà une quête : « Accepter et suivre », « Accepter pour plus tard »,
  « Refuser ». Une quête nouvelle ne prend donc plus la place de celle qu'il suit. Refusée, elle reste « À prendre » (`profile.offered`). Papa et son
  épuisette n'ont pas d'étape : ce don ne se refuse pas.
- **La page « Quêtes »** est un écran du sac, comme le sac et le bestiaire : poches, liste, carte (`src/page/bag_quests.js`, `src/app/quest_list.js`).
  Elle remplace la page de journal du zip, qui n'est plus embarquée (la page du jeu y perd environ 5 Mo).
- **La bestiole qui marche sur le cadre** tombe de nouveau sous les yeux du joueur : sa taille, posée sur `main` depuis D47, valait 0 hors du cadre.

Ne vaut plus si : Rodolphe veut abandonner une quête en cours (rien ne le permet) ; il livre un nouvel écran de quêtes.

## D70 — Une plante coupée donne sa plante (29/12/2026)

Demandé par Rodolphe : « quand on coupe des végétaux, on devrait avoir les items correspondant aux végétaux qu'on a coupés ».

- **Chaque plante a son objet** (`plant: true`, `src/core/items.js`), avec le nom de ses fiches de quêtes, et le donne à tous les coups
  (`src/core/harvest.js`) : fleurs, joncs, massettes, légumes, osier, foin. Plus aucune brique à la serpe, hors la pièce rare des meules.
- **Une poche « Plantes »** dans le sac ; la carte dit quelle quête attend la plante. L'épicerie les reprend 1 ou 2 briques, sauf les plus communes
  (roseau, jonc épars, herbe haute, foin), qui ne se vendent pas.
- Les caisses et tonneaux donnent toujours des briques : il ne parlait que des végétaux.

Ne vaut plus si : Rodolphe fixe d'autres prix, ou veut que les objets cassés donnent aussi leur matière.

## D71 — L'épuisette au combat, les outils de capture, l'équipe à choisir, la sortie (29/12/2026)

- **La capture à l'épuisette** (`src/page/fight_net.js`) : Quinquin l'abat par-dessus la bestiole, la poche remue trois fois, puis tient (elle se
  dore) ou cède (la bestiole saute dehors). Dessinée sur la grille de points de ses sprites. Le filet et la cage gardent ses animations ; le geste
  sur la carte ne change pas (Rodolphe : « pas in-game »).
- **Trois icônes redessinées** : épuisette, filet de pêche, cage (`art/kit/capture_icons.py`, seule source), pour le sac, l'épicerie, le menu de
  capture et la carte. Elles remplacent celles de ses zips.
- **« Qui y va ? »** montre toute l'équipe, six cartes au plus : portrait, type, niveau, et les jauges de Forme et de Jus des fiches du combat.
  L'équipe reste à cinq (sa règle).
- **Fin de combat** : on lit le résultat, puis on repart sans appuyer (`sortir`, `src/page/fight_relay.js`) ; toucher l'écran va plus vite. S'il y a
  une attaque à prendre, l'écran attend 9 s. Après une capture, sa fiche s'affiche et la fermer fait sortir.

Ne vaut plus si : Rodolphe redessine ces outils ou porte l'équipe à plus de six.

## D72 — Les bestioles des quêtes, et les choix de leurs fiches (29/12/2026)

« Le filet déchiré » (QS01) et « Qui bouffe mes légumes ? » (QS03).

- **Une étape de plus dans le moteur, « settle »** (`src/app/quest_beast.js`) : la bestiole sort près de Quinquin quand la récolte est faite, et reste
  tant que rien n'est réglé. Les choix sont ceux de la fiche, mot pour mot ; combattre, adopter et capturer passent par la rencontre habituelle.
  Perdu ou échappée, elle revient au bout de vingt secondes. Sur un ponton, elle attend à l'endroit écrit dans la fiche.
- **L'habitant répond selon l'issue** (`done`). Pour QS03, la réputation aussi : 1 en la chassant, 3 en la recrutant, 5 en lui laissant un coin.
- QS01 est ouverte dès qu'on a la serpe ; QS03 après « La récolte du matin ». Refuser une quête ne bloque plus les autres du même habitant.
- **La boîte à asticots** est la sienne (son zip, `boite`), gardée avec les souvenirs. Le compas n'a pas encore d'écran : 1 pièce sur 8.
- La flèche mène d'abord aux plantes qu'on atteint à pied.

Ne vaut plus si : Rodolphe change les choix d'une fiche ; le compas reçoit son écran.

## D73 — L'expérience se voit, et le combat se quitte seul (29/12/2026)

- **« +55 XP »** s'élève de la bestiole et sa barre se remplit ; au niveau suivant elle éclate, le panneau dit « Niveau 13 ! », la barre repart
  (`src/page/fight_gain.js`).
- **Aucune fin de combat n'attend un appui** : une seconde après l'animation, deux s'il y a un niveau. Une attaque à prendre laisse 4 s (9 s avant, D71)
  et reste à prendre dans l'encart Équipe. Une action interrompue par une erreur fait sortir aussi.

Ne vaut plus si : Rodolphe veut lire plus longtemps le résultat.

## D74 — Une nouvelle zone suit la même marche, avec ses propres dessins et des étapes selon le lieu (29/12/2026)

Dit par Rodolphe. Marche à suivre : `docs/conception/2026-12-29-nouveau-niveau.md` (les listes par type de lieu y sont une proposition, à valider).

- **Le moteur est réutilisé, obligatoirement** ; ce qui est écrit en dur pour le marais passe en fichiers de configuration par zone.
- **Rien du marais n'est recopié** dans une zone où il n'a pas lieu d'être : ni ses jeux de tuiles, ni son village au milieu.
- **Chaque étape de génération est validée par une personne.**
- **Les étapes dépendent du lieu** : une ville comme Arras a des routes, des bouches d'égout, des bornes incendie, des immeubles et des rues mitoyennes.
- **Les quêtes sont des ajouts ponctuels, à la finalisation du niveau**, en même temps que les bestioles (étape 13, lu ainsi). Leur création revient à la
  personne qui en a la charge ; Claude les branche et n'en invente pas.

Ne vaut plus si : Rodolphe confie à Claude la création des bestioles ou des quêtes d'une zone.

## D75 — Une zone est un dossier : `levels/<zone>/` (29/12/2026, demandé par Rodolphe, forme proposée par Claude)

Tout ce qui est propre à une zone sort du code et va dans son dossier : `level.json` (nom, carte, réglages du biome, qui fabrique
ses cartes), `residents`, `items`, `harvest`, `creatures`, `fishing`, `fight`, `ambience`, `story`, `quests`, `prologue`, et
`tileset.js`, ses sols et ses décors. `levels/start.json` nomme la zone jouée ; `levels/common/` porte ce que toutes partagent.
`outils/levels.py` lit le dossier pour la page, `outils/replay.mjs` pour le rejeu ; le moteur lit `LEVEL` (`src/core/level.js`).

- Un fichier manquant arrête l'assemblage en le nommant. Seuls l'histoire, les quêtes et le prologue peuvent attendre (`pending`) :
  ils se posent à la finition (D74).
- Les 42 objets de Rodolphe (D41) étaient dans la carte du marais : ils sont communs à toutes les zones.
- Le moteur parle de rôles (`grocer`, `keeper`, `cast` du prologue), jamais d'un habitant par son nom.
- `BMC_LEVEL=<dossier>` assemble une autre zone que celle du jeu, pour l'essayer.
- Restent communs au jeu, et nommés dans le code : le héros, les quatre bestioles de départ, le Minot en duel, la Bouillette et les
  aliments donnés en combat.

Écarté : tout mettre en JSON, `tileset.js` compris. Il ne contient que des déclarations, et ses commentaires disent pourquoi.

Reste lié au marais : son générateur de carte (`art/maps/`, plan, remparts, flore), ses onglets du catalogue de l'Atelier
(`outils/catalogue.py`) et ses contrôles (`outils/walk_marsh.js`, `check_*.js`).
Rodolphe (29/12/2026) : l'outil de carte devra savoir choisir la carte à fabriquer ; on le fera à la deuxième carte, pas avant.

Ne vaut plus si : deux zones doivent vivre dans la même page (on passe de l'une à l'autre sans recharger) ; `LEVEL` n'en porte qu'une.

## D76 — Une panne se voit, la partie ne se perd pas (29/12/2026)

Après un contrôle complet du moteur. Rodolphe a choisi de corriger les bugs avant de ranger le code, et la règle du double K.-O. ; le reste est
proposé par Claude.

- **Double K.-O.** (Rodolphe) : les deux bestioles tombent ensemble et il en reste une debout dans l'équipe, c'est gagné, avec l'expérience ; si
  l'adversaire en a d'autres, le duel continue. Plus personne debout : égalité, comptée comme une défaite, comme avant.
- **Changer de bestiole en duel** : l'adversaire joue seul ce tour-là, comme D54 le disait ; le duel restait bloqué.
- **Une erreur** n'arrête plus la partie ; une demi-seconde d'erreurs de suite l'arrête en le disant, avec un bouton pour relancer
  (`src/app/safety.js`).
- **Affichage 3D repris par l'iPad** : tout est refait à son retour (`src/rendu/monde.js`). Il ne revient pas en cinq secondes : le jeu le dit.
- **Sauvegarde** : illisible, elle passe sous `bmc-jeu-sac-2-secours` et une partie neuve commence ; refusée par le navigateur, un avis le dit. La
  partie s'enregistre aussi dès que la page est cachée, sac ou combat ouverts.
- **Récompense de quête** : au sac et enregistrée avec la quête ; ce qui saute au sol n'est que l'image, sauf ce qui n'entre pas dans le sac plein. Un
  duel gagné compte avant que l'adversaire parle.
- **Mémoire** : la mini-carte rend la copie de la planche, et les données du sac et du combat quittent la page une fois lues. Le vérificateur de cartes
  ne tourne plus qu'à l'ouverture de l'Atelier.

Écarté : garder deux sauvegardes tournantes ; rien n'a montré qu'une seule se perde.

Ne vaut plus si : la partie se garde ailleurs que dans le navigateur, ou plusieurs parties se gardent côte à côte.

## D77 — Chaque bestiole est la sienne : doubles, équipe de six, équipe pleine (29/12/2026)

Rodolphe : attraper plusieurs fois la même espèce est normal, à des niveaux différents. Jusqu'ici le jeu les gardait mais n'en montrait qu'une par
espèce. Remplace l'équipe de cinq et le starter toujours présent (D45, D46, D48), et le refus d'évoluer vers une forme déjà possédée (D48).

- **Une seule liste** : `profile.creatures` (`src/core/satchel.js`), une fiche par bestiole avec son numéro à elle. `profile.team` : les numéros de
  l'équipe, dans l'ordre ; les autres sont au refuge. `profile.starter` ne dit que laquelle suit Quinquin sur la carte.
- **Le starter est une bestiole comme les autres** (Rodolphe) : il peut aller au refuge ; il ne suit alors plus Quinquin. Il reste au moins une
  bestiole dans l'équipe.
- **Six places**, comme Pokémon (Rodolphe a donné ce chiffre), sans limite par espèce (Rodolphe).
- **Équipe pleine** (Rodolphe) : le jeu demande, « La prendre dans l'équipe » et qui part au refuge, ou « L'envoyer au refuge ». Une seule question,
  dans la rencontre (`src/wild/meeting.js`), que la prise vienne de l'épuisette, d'un aliment ou d'un combat. Sans réponse, elle est au refuge.
- **Ses écrans rangent par espèce** ; ils ne sont pas redessinés. Au sac, un double porte mille de plus que son numéro (`src/app/bag_screen.js`) ;
  au combat, l'acteur garde en plus son numéro à lui, `un` (`src/app/fight_screen.js`).
- **Choisi par Claude** : la première debout de l'équipe ouvre le combat sans passer par l'écran de préparation, qui choisissait par espèce ; on
  change ensuite avec « Équipe » (D54). Une bestiole prise sans combat a le niveau de celle qui mène l'équipe (jusqu'à D92 : elle garde le sien). Le bestiaire montre la première de
  l'espèce ; l'onglet Équipe les montre toutes.
- **Anciennes parties** : relues et converties (`oldCreatures`) ; les doubles déjà attrapés réapparaissent, au refuge.

Écarté : un compteur « ×3 » par espèce, qui perdrait le niveau et les attaques de chacune.

Ne vaut plus si : le refuge a un nombre de places limité, ou une règle interdit les doubles dans l'équipe.

## D78 — Le fichier principal et le dessin, découpés (29/12/2026)

Rodolphe a donné son accord au découpage avant le refuge ; les coupes sont de Claude. Rien ne change pour le joueur.

- `src/app/main.js` garde les branchements, le pas de jeu et la boucle. En sortent : l'Atelier (`workshop.js`), l'image du moment et ce qui se pose
  par-dessus (`picture.js`), l'accès des contrôles, `window.__demo` (`demo.js`).
- Ils partagent un seul objet, `state` : l'heure, si elle avance, les images et le temps écoulés, les lettres dites, la case touchée. Personne n'en
  garde de copie.
- `Rendu.dessiner` (`src/rendu/monde.js`) enchaîne des étapes, une fonction chacune, dans `src/rendu/frame.js`. Les réglages de la lumière en relief
  (D11), de la fenêtre des décors et de la percée (D26) y sont désormais : les décisions plus anciennes citent encore `monde.js`.
- `frame.js` est du code déplacé, avec les noms d'avant D7 : il n'entre pas dans `D7_CLEAN_JS`. Les trois autres y entrent.

Écarté : renommer le vieux moteur en même temps, ce qui aurait rendu la comparaison ligne à ligne impossible.

Ne vaut plus si : l'image doit changer les règles du jeu, ou si une étape du dessin doit être sautée ou répétée selon la zone.

## D80 — La mise en ligne automatique sur Cloudflare (29/12/2026)

Demandé : que chaque modification de `main` arrive toute seule sur biloutebagarreclub.fr.

- **Qui publie** : le Worker `bmc-jeu`, déjà relié au dépôt dans Cloudflare. Il fabrique le jeu lui-même (`wrangler.jsonc`, `site/build.sh`) ; `dist/` reste hors de git.
- **La page en morceaux** (`site/split.py`) : elle pèse 67 Mo et Cloudflare refuse un fichier de plus de 25 Mio. `site/worker.js` les recolle : le joueur
  reçoit la même page, à l'octet près.
- **Mise à jour** : le navigateur demande à chaque visite si la version a changé, et ne retélécharge la page que dans ce cas.
- **L'adresse** : biloutebagarreclub.fr/bestiole/ (`routes`). L'accueil du domaine reste le portail « Biloute Arcade », un autre Worker, hors de ce dépôt.
- **Même code, même page** : les icônes du combat sont rangées (`outils/fight_screen.py`), sinon chaque fabrication changeait la version.

Ne vaut plus si : la fabrication dépasse la durée permise par Cloudflare ; le jeu se découpe en vrais fichiers.

## D81 — Le Minot sur la carte est celui de sa planche (29/12/2026)

Demandé avec sa planche `zone 1/BMC_Minot_Sprites.zip` : bob à bande bleue, blouson bleu et blanc, sac à dos, canne et bouchon.

- **Ses images** (`art/pieces/minot_pack.py`) : 4 directions, un repos et deux pas. La planche est agrandie environ 5,4 fois ; chaque point du jeu reprend
  la couleur d'un de ses carrés, rien n'est repeint. Il remplace l'habitant peint de D62.
- **Marche** : un pas, le repos, l'autre pas, le repos, comme Quinquin (D41).
- **Repos** : il respire en deux temps, le buste un point plus bas ; ce mouvement est le nôtre, sa planche n'en a pas.
- **En combat**, rien ne change (D62).

Ne vaut plus si : il livre un clignement, une course ou des gestes pour la carte.

## D82 — Rejouer depuis le début (29/12/2026)

Demandé : « une fonction rejouer » ; le choix : recommencer la partie (et non rejouer le duel du Minot ni prendre sa revanche).

- **« Rejouer »**, en haut à côté de l'Atelier (`src/app/restart.js`), demande confirmation dans l'encart de parole ; « Continuer » est le choix d'avance.
- **Tout recommencer** efface la sauvegarde (`SATCHEL_KEY`) et recharge la page, sans les réglages de l'adresse : Quinquin se réveille dans sa chambre.
  Il n'y a qu'une sauvegarde, et rien ne la récupère.
- Refusé pendant une parole, une rencontre, un combat, la pêche ou un geste.

Ne vaut plus si : le jeu garde plusieurs parties ; il reçoit un écran titre.

## D83 — Il y a toujours une quête principale en cours : « Les sept ingrédients » (29/12/2026)

Demandé : la page des quêtes n'en montrait plus aucune en cours, une fois « Le premier remède » fini.

- **La suite** (`next`, `levels/marsh/story.json` ; `nextStory`, `src/core/story.js`) s'ouvre dès la remise à Maman, d'après la fin de `principale.json` : sept ingrédients à trouver,
  demander à la mère, puis se renseigner au village sur la Côte d'Opale. « Le premier remède » se range dans les quêtes finies.
- **Choisi sans Rodolphe** : le titre, les répliques, et Ginette comme informatrice (sa fiche QS05 parle d'une commande de la Côte d'Opale).
- **La dernière étape reste ouverte** : la Côte d'Opale n'est pas encore dans l'histoire, et le jeu le dit.
- `profile.story.recipe` compte ceux qu'il a écoutés ; une ancienne sauvegarde repart de Maman, sans rien perdre.
- La flèche mène à Maman, puis à Ginette, quand aucune quête secondaire n'est suivie.

Ne vaut plus si : Rodolphe livre la quête principale suivante (elle remplace celle-ci) ; la Côte d'Opale ouvre.

## D84 — Le retour à la carte : l'iris et le chapeau (29/12/2026, animation de Rodolphe, intégration proposée par Claude)

L'animation livrée (`zone 1/BMC_Retour_Marais_V01.zip`, seule source, lue par `outils/map_return.py`) se joue à la fin de chaque combat, duels
compris, et de chaque rencontre avec une bestiole sauvage (`src/app/map_return.js`).

- **Une seule fois par retour** : un combat qui règle la rencontre ne la rejoue pas. Quitté en route, il ramène face à la bestiole. Entre deux
  bestioles d'un même duel, rien : on ne revient pas à la carte.
- **Elle passe par-dessus les vrais écrans**, et non sur deux images d'eux : le combat est dans un cadre qu'on ne peut pas photographier avec ses
  textes. L'ancien écran s'en va quand l'iris est fermé. Le jeu et ses commandes attendent la fin.
- **Toucher l'écran, Entrée, Espace ou Échap** la passent, comme la fin de combat (D71). Mouvement réduit : son fondu court.
- **Deux retouches vérifiées** : la première pose l'iris sur les vrais écrans ; l'autre corrige `borne`, qui ne plafonnait pas à 1, et sans
  laquelle l'animation ne finissait pas.

Écarté : la jouer quand on repousse à plus tard la bestiole d'une quête (D72) ; aucune rencontre ne s'est ouverte.

Ne vaut plus si : Rodolphe livre une nouvelle version, ou ne la veut plus en quittant simplement une bestiole.

## D85 — On n'avance plus en zigzag (30/12/2026, demandé par Rodolphe, méthode proposée par Claude)

Rodolphe : « des zones où il faut trop changer de direction », avec quatre cases à l'appui : (12, 56), (16, 114), (21, 134), et le trou d'eau (36, 67).
La berge fauchée (D23), deux cases entre la mare et les roseaux, en suivait chaque ondulation.

- **La mesure** (`art/maps/clearways.py`) : le nombre de virages du trajet le plus droit vers les cases à une quinzaine de pas. Le marais en demande moins
  de 2 en général ; à partir de 4, l'endroit est tortueux. `test_nobody_zigzags` refuse toute zone tortueuse de 6 cases ou plus.
- **L'ouverture** : les creux des marches deviennent prairie, dans les roseaux et le bois d'abord, dans l'eau dormante sinon. Rien n'y barre la route :
  seules y poussent des plantes qu'on traverse. Canaux, douves, ouvrages, ville et potagers gardent leur forme.
- **Les trous d'eau** de 4 cases au plus, dans l'herbe où l'on marche, sont rebouchés ; ceux de la roselière restent (D23).
- **Deux temps** : la mesure est longue, elle se fait une fois et écrit `art/maps/marsh_openings.json`, que la fabrication applique. Si le plan change :
  `python3 -I art/maps/clearways.py`, puis `npm run fabriquer`.

- **La prairie** peut couvrir 27 % du marais au lieu de 25 (Rodolphe, « monte la limite ») : 24,9 % avant, 26,3 % après D85 et D86.

Écarté : fermer les bandes où il n'y a rien (la carte rétrécirait) ; élargir tout le tour des zones (2,9 points de prairie en plus au lieu de 2).

Ne vaut plus si : le héros marche en diagonale ; Rodolphe préfère fermer ces bords.

## D86 — L'eau des étangs est nette (30/12/2026, demandé par Rodolphe)

Rodolphe : « clean l'intérieur des étangs (pas de terre) ». Remplace, pour l'eau libre, les touffes « qui sortent de l'eau » du cahier du 18/12.

- **Les touffes** : tout morceau de roseaux ou de terre que l'eau entoure devient eau (168 morceaux, 413 cases), comme les pointes d'une case de large
  qui avancent dans l'étang, sur 3 cases (`clear_ponds`, `art/maps/shores.py`). `test_ponds_are_clear` le vérifie.
- **Restent** : les îlots reliés par une passerelle, les plantes d'eau (nénuphars, sagittaires, butomes) et les roseaux de la rive.
- Les roseaux passent de 12,4 à 10,5 % de la carte (10 % au moins, D23). Touradons et rubaniers, qui perdaient leur lisière, y poussent plus serrés.

Ne vaut plus si : Rodolphe veut des îlots dans un étang (les poser dans le plan, avec un accès).

## D87 — Le grand lac s'élargit : le chemin de l'ouest suit la rive (30/12/2026, demandé par Rodolphe)

Rodolphe : « le chemin 24 143 devrait être décalé à gauche pour avoir un lac plus large », puis « la mare à gauche n'a plus lieu d'être ».

- **Le tour de l'étang** passe contre la rive ouest (`ROUTES`, `art/maps/marsh_plan.py`), une dizaine de cases plus à gauche ; la mare qu'il séparait du
  lac en fait partie. La rive (colonne 3 de `COARSE`, rangs 42 et 45) le suit.
- **Les trous d'eau** de 7 cases au plus dans l'herbe où l'on marche sont rebouchés, au lieu de 4 (`PUDDLE_MAX`, D85).
- Deux pontons de pêche suivent la nouvelle rive : ils sont maintenant en (25, 148) et (30, 142).

Ne vaut plus si : Rodolphe veut de nouveau passer au milieu de l'eau à cet endroit.

## D88 — La traverse des douves : un chemin à la place du bras d'eau (30/12/2026, demandé par Rodolphe)

Rodolphe : « la mare 63 129, il faut la supprimer pour faire un chemin (on dirait qu'il y a deux points qui veulent se rejoindre) ».

- **Le bras d'eau** au sud-ouest des douves est comblé (`COARSE`, colonnes 14 et 15, rangs 32 et 33).
- **« La traverse des douves »** (`ROUTES`), chemin de terre de 2 cases, y passe. Proposé par Claude : elle va jusqu'à la route de la côte, au nord, pour
  ne pas finir dans l'herbe.

Écarté : combler sans chemin (l'herbe seule ne montre pas qu'on peut passer).
Ne vaut plus si : le tour des remparts doit redevenir obligatoire de ce côté.

## D89 — La trouée d'eau entre les deux prés est comblée (30/12/2026, demandé par Rodolphe)

Rodolphe : « 41 126, la trouée d'eau ne sert à rien ». La pointe que l'étang poussait vers le sud devient prairie (`COARSE`, colonne 10, rang 31) :
on passe d'un pré à l'autre. L'étang lui-même reste.

Ne vaut plus si : Rodolphe veut supprimer l'étang entier.

## D90 — Six endroits bizarres du marais, et les petites mares (30/12/2026, relevés par Claude, choisis par Rodolphe)

Rodolphe : « quelle autre partie de la map trouves-tu bizarre », puis a tout retenu dans la liste.

- **Chemins coupés** : « Le marais du nord » et « Les prés du nord-est » vont jusqu'à la passerelle du grand arbre.
- **Doublons** : un seul chemin en (155, 54), un seul pont en (155, 71) ; « La bordure est » ne mord plus sur le grand canal.
- **Îlots secrets** : un passage de 3 cases au plus se fait sur la terre, pas sur des planches isolées (`FORD`, `art/maps/generate.py`).
- **« La traverse du nord-est »** : un pont sur le grand canal en (180, 71), et un chemin jusqu'à la héronnière.
- **Petites mares** : 30 cases au plus dans l'herbe où l'on marche, comblées (`PUDDLE_MAX`, D85) ; dans la gadoue, 7 au plus. Fossés des potagers, chenaux des
  platelages et mares de la roselière restent.
- La rive nettoyée des étangs se longe : aucune plante haute sur ses 2 cases. Joncs et touradons, moins de rive, poussent plus serrés.
- **La traverse des douves** (D88) est gardée entière, au choix de Rodolphe.

Ne vaut plus si : le coin nord-est doit redevenir un endroit caché.

## D91 — L'écran de chargement : les bestioles montent le mur du logo (31/12/2026, écran de Rodolphe)

Demandé : ne plus attendre devant un écran noir. L'écran est livré dans `zone 1/BMC, les écrans du jeu (2).zip` (`chantier.js`, `chargement.js`),
seule source, lue par `outils/loading_screen.py` avec des retouches vérifiées.

- **En tête de page**, avec ses images, avant les données : il se dessine pendant que le reste arrive. La police de Google ne retient plus l'affichage.
- **La barre dit vrai** (`src/page/loading.js`) : la page reçue (80 %), les images décodées (15 %), le démarrage. Le jeu prêt, les maçons se pressent
  (quatre fois plus vite, le réglage de sa maquette quand on touche l'écran) : quelques secondes au plus après la fin du chargement.
- **La partie attend dessous** : ni temps ni touche tant que l'écran est là. Une panne le retire aussitôt.
- **Sans se figer** : le décodage des images et la planche (`fabriquer`) rendent la main toutes les 12 ms ; la planche est la même.
- **Les conseils** : trois des sept de la maquette, ceux que le jeu suit déjà.
- Les contrôles s'en passent (`__withoutLoading`, `outils/run_page.cjs`), sauf `outils/check_loading.js`.

Écarté : son écran titre (trois parties, réglages), que le jeu n'a pas encore ; attendre toujours les 8,4 s de la maquette.

Ne vaut plus si : le jeu reçoit l'écran titre (le mur y mène, comme dans la maquette) ; la page se découpe en vrais fichiers.

## D92 — On commence au niveau 1, et chaque sauvage a son niveau (31/12/2026)

Demandé : les bestioles commencent toutes au niveau 1, plus au niveau 5 ; dans la zone 1, les sauvages ont un niveau au hasard, de 1 à 3.

- **Le départ** (remplacé par D96 : niveau 3) : `STARTER_LEVEL` vaut 1 (`src/core/satchel.js`). La contre-bestiole du Minot suit, comme avant : même niveau que la première.
- **Les sauvages** : un niveau tiré quand la bestiole paraît, dans les bornes de la zone (`levels`, `levels/<zone>/creatures.json`), chaque niveau
  aussi probable. Celles de l'appât, de la ligne et des quêtes aussi. Il ne bouge plus : la carte de rencontre le montre, le combat s'en sert, et
  la bestiole le garde une fois adoptée ou capturée, avec ou sans combat.
- **Une partie déjà commencée** garde les niveaux de ses bestioles ; « Rejouer » (D82) repart au niveau 1.
- Mesuré avec le moteur du combat, un joueur qui prend toujours l'attaque la plus forte : au niveau 1, il bat une sauvage de niveau 1 à 3 de
  73 à 95 fois sur 100 selon sa bestiole ; le duel du Minot reste ce qu'il était, autour de 6 fois sur 10.
- Les duels des habitants (D64), faits pour un départ au niveau 5, suivent : D94.

Contrôle : `outils/check_levels.js`.

Ne vaut plus si : une autre zone ouvre (ses bornes à elle), ou si Rodolphe donne un niveau à chaque bestiole.

## D93 — Le Minot parle comme dans le Sud, et douze habitants gardent le ch'ti (31/12/2026)

Demandé : le Minot a le parler du Sud, pas celui du Nord. Ses répliques (`levels/marsh/prologue.json`, `residents.json`) sont en français du Midi
qui se lit sans dictionnaire : « fada », « collègue », « zou », « té ». Aucun mot de ch'ti dans sa bouche. Le combat reste tel que Rodolphe l'a livré.

Trop d'habitants parlaient ch'ti : douze le gardent, choisis par l'utilisateur dans un tableau de toutes les répliques. Grand-père, le pêcheur du
ponton est, le pêcheur du ponton sud, l'abbé Dewitte, Gaston, Jojo, Mémère Germaine, Roger, Pépère Marcel, Gustave, Hector et Firmin. Les vingt et un
autres parlent un français courant, avec les mots du pays (bacôve, watergang, ducasse, bistoule, dracher), dans tous leurs textes : au village
(`residents.json`), dans le prologue (`prologue.json`) et dans leurs quêtes (`quests.json`). Une réplique neuve suit la langue de celui qui la dit.

Ne vaut plus si : Rodolphe écrit lui-même ces répliques.

## D94 — Les duels du village, quatre niveaux plus bas (01/01/2027)

Demandé, après D92 : les défis du pêcheur, de Maurice et du caïd étaient faits pour un départ au niveau 5.

- **Un réglage de la zone** : `duelLevels`, dans `levels/<zone>/quests.json` (-4 dans le marais), ajouté aux niveaux des fiches de Rodolphe à
  l'assemblage (`outils/quest_book.py`), jamais sous 1. Ses fiches ne changent pas.
- **Ce que cela donne** : le pêcheur 1, 2, 4 ; Maurice 2, 3, 5 ; le caïd 4, 5, 6, 8, et trois de plus à sa revanche (D65), donc 7, 8, 9, 11.

Contrôle : `test_village_duels_suit_the_zone` (`art/test_build.py`).

Ne vaut plus si : Rodolphe refait les niveaux de ses équipes pour un départ au niveau 1 (`duelLevels` passe à 0).

## D95 — L'épuisette suit l'écart de niveau avec la bestiole qui combat (01/01/2027)

Demandé dans la session, chiffres compris : l'épuisette était trop difficile. Remplace ses chances, sur la carte (D43) comme en combat (barème de la V18).

- **La chance** (`net`, `src/wild/settings.js`), toujours à 50 % de Forme ou moins : 30 % si la sauvage est plus forte que la bestiole qui combat ;
  50 % si elle a le même niveau ou jusqu'à 4 de moins ; 70 % si elle a 5 niveaux de moins ou plus. Pour une rare : 25, 40 et 50 %.
- En combat, le taux suit celle qui se bat, même si l'on en change (D54).
- **Choisi par Claude, à valider** : une très rare ou une légendaire compte comme une rare ; sur la carte, la bestiole qui compte est la première
  debout de l'équipe (`leaderOf`).
- Le filet et la cage gardent leur barème par rareté : à niveau proche, l'épuisette vaut le filet sur une commune (50 %) et le dépasse sur une
  rare (40 contre 35).

Écarté : une chance qui monte niveau par niveau.

Ne vaut plus si : Rodolphe fixe un autre barème, ou le filet et la cage suivent aussi l'écart de niveau.

## D96 — Le starter commence au niveau 3 (01/01/2027)

Demandé dans la session, après D92 : remplace son départ au niveau 1. `STARTER_LEVEL`, `src/core/satchel.js`.

- Aucune sauvage du marais (1 à 3) n'est plus forte que lui au départ : l'épuisette commence au taux du milieu (D95).
- Le duel du Minot suit, au même niveau (D62). Les duels du village restent à ceux de D94, réglés pour un départ au niveau 1.
- Une partie déjà commencée garde le niveau de son starter.

Contrôle : `outils/check_levels.js`.

Ne vaut plus si : les sauvages de la première zone changent de niveau.

## D97 — La leçon de M. Delattre : le cercle des affinités (01/01/2027, scène de Rodolphe, intégration proposée par Claude)

La scène livrée (`zone 1/BMC_Ecole_Integration_V02.zip`, seule source, lue telle quelle par `outils/lesson.py`) explique quel type a
l'avantage sur l'autre : la classe, la caméra qui s'approche de l'instituteur, le tableau, une question, puis le cercle à consulter.

- **En classe seulement** : M. Delattre dit d'abord ses répliques d'habitude, puis propose la leçon dans l'encart de parole (D66). Dehors, à la
  récréation, rien ne change. Une quête à lui passe avant.
- **Après le prologue** (D62) : la leçon parle au joueur de ses bestioles.
- **Qui, où, et l'invitation** sont une ligne « lesson » de sa fiche (`levels/marsh/residents.json`, D75) ; `src/app/lesson.js` ne nomme personne.
- **Le jeu attend** : ni temps ni touche pendant la scène. Elle ne change ni le sac, ni les quêtes, ni la sauvegarde.
- Ses chiffres (+20 %, −10 %) et ses flèches sont ceux du combat (`maquettes/labo-combat-v18/AFFINITES.md`), comparés type par type.

Pas encore fait : son bouton « Affinités » pendant un combat. Sa notice le décrit pour le labo V26 ; le jeu a le labo V18 (D45).

Ne vaut plus si : Rodolphe livre une nouvelle version, ou si les affinités du combat changent (la scène porte sa propre copie du tableau).

## D98 — Après le premier remède, chacun à la maison explique la suite (01/01/2027)

Demandé : la famille reste à la maison et a des explications à donner après la première quête.

- **Chacun à sa place**, au choix de l'utilisateur : personne ne se déplace pour une scène commune. Une bulle « ! » montre qui a quelque chose à dire.
- Maman dit la recette (D83) ; la grande sœur et Grand-père donnent leur leçon (D100) ; la petite sœur, à l'étage, envoie aider le village
  (`after`, `levels/<zone>/prologue.json`, texte provisoire, à revoir avec l'utilisateur).
- **Une fois** (`profile.story.told`), dans l'ordre qu'on veut, sans faire avancer la quête principale. Une partie déjà passée par là les entend aussi.

Contrôle : `outils/check_story.js`.

Ne vaut plus si : Rodolphe écrit une scène de famille.

## D99 — Qui enseigne quoi (01/01/2027)

Donné par l'utilisateur. Les dialogues arrivent de lui, un personnage après l'autre : rien n'est à écrire d'avance.
Déjà là : M. Delattre (D97), Grand-père et la grande sœur (D100), la pêcheuse et Ginette (D101), le Minot et Solange (D102).
Le Père enseigne la pêche en donnant sa canne, dans le prologue (D62) : rien à ajouter.

| Personnage | Enseignement |
|---|---|
| Père | Initiation à la pêche |
| Minot | Initiation au combat |
| M. Delattre | Cercle des affinités, et rien d'autre |
| Grand-père | Adoption, capture et confiance |
| Solange | Soins, refuge et évolution |
| Ginette | Achat et vente |
| La pêcheuse du ponton nord (`pecheur-2`), elle seule ; sa quête passe avant | Utilisation des appâts |
| Grande sœur | Caractéristiques des bestioles |

Une explication de règle va au personnage de ce tableau, et à lui seul.

Ne vaut plus si : l'utilisateur change la répartition.

## D100 — Les leçons de la maison : la grande sœur et Grand-père (01/01/2027, scènes livrées par l'utilisateur)

`zone 1/BMC_Maison_Integration_V01.zip` est la seule source, lue telle quelle (`outils/lesson.py`). Même chemin que l'école (D97) : après ses
répliques d'habitude, l'habitant propose sa leçon ; le jeu attend ; rien ne change dans le sac, l'équipe ni les quêtes.

- **La grande sœur** lit la fiche de la première bestiole, avec ses vraies valeurs du moment : la formule du combat (`statsOf`, `src/app/bag_screen.js`),
  les points des trésors (D49), la Forme d'aujourd'hui, et son image à elle.
- **Grand-père** montre l'adoption et la capture sur un Boucassin d'exercice, aux chiffres fixes de la scène.
- **La bulle « ! »** jusqu'à la première écoute (`calls` dans sa fiche) ; la leçon se redemande ensuite autant qu'on veut.
- Tout ce qui nomme une leçon est dans la fiche de l'habitant : la scène, l'invitation, la réponse de Quinquin.
- **Écrit par Claude, à valider** : la phrase d'invitation de chacun. Les réponses de Quinquin viennent de la notice.
- Comparé aux règles du jeu : Frite, Pif, Jus, Forme de la capture, goût du Boucassin, confiance et respect concordent. La scène dit que
  Maman et Solange soignent une bestiole épuisée : vrai depuis D110 et D111.

Contrôle : `outils/check_lessons.js`.

Ne vaut plus si : une nouvelle version des scènes arrive, ou une règle qu'elles expliquent change.

## D101 — Les leçons de la pêcheuse et de Ginette (01/01/2027, textes écrits par Claude, validés par l'utilisateur)

Sans scène livrée, la leçon se dit dans l'encart de parole (D66) : cinq répliques, puis une question ; une mauvaise réponse la repose.
Tout est dans la fiche de l'habitant (`lines`, `question`, `levels/marsh/residents.json`) ; `src/app/lesson.js` ne nomme personne.

- **La pêcheuse du ponton nord : les appâts.** Sa quête passe avant ; refusée, elle laisse la place à la leçon, qui sinon resterait cachée.
  Sa réplique « Moi, je pêche à l'épuisette… » contredisait la leçon : remplacée.
- **Ginette : acheter et vendre.** Lui parler ouvrait l'étal tout de suite ; elle laisse maintenant le choix entre la leçon et les courses.
- Les règles dites sont celles du jeu : goûts des appâts, appât qui revient (`src/wild/bait.js`), reprise à moitié prix, favoris, trésors (D49).

Contrôle : `outils/check_lessons.js`.

Ne vaut plus si : l'utilisateur livre leurs scènes, ou une de ces règles change.

## D102 — Les leçons du Minot et de Solange (01/01/2027, textes écrits par Claude, validés par l'utilisateur)

Même forme que D101 : des répliques et une question dans l'encart de parole. Avec elles, chaque enseignement de D99 est dans le jeu.

- **Le Minot : le combat**, dans son parler du Midi (D93). Le Jus, le coup gratuit, passer son tour, changer de bestiole.
- **Solange : repos, repas, refuge, évolution.** Sa quête passe avant ; refusée, elle laisse la place à la leçon (D101).
- **Les soins** : Solange les donne depuis D110, et sa deuxième réplique le dit. La scène de la grande sœur (D100) annonce aussi ceux de Maman,
  qu'elle donne depuis D111.

Contrôle : `outils/check_lessons.js`.

Ne vaut plus si : une règle du combat, du refuge ou de l'évolution change.

## D103 — L'animation du début d'une partie (01/01/2027, vidéo livrée par l'utilisateur)

Demandé : jouer l'animation quand un joueur démarre une partie, et s'en servir pour charger le jeu, qui faisait attendre quelques secondes.
Source : `zone 1/BMC_Intro_B5_V05.mp4` (53 s, avec son). Elle finit dans la chambre de Quinquin, là où la partie commence.

- **Pour une partie neuve** : première visite, ou « Tout recommencer » (D82). Une partie commencée garde l'écran de chargement seul (D91).
- **Par-dessus l'écran de chargement** (`src/page/intro.js`), en tête de page : la vidéo part dès qu'elle est arrivée, le reste du jeu se charge
  derrière, sans bouger. À la fin, ou passée une fois le jeu prêt, on joue aussitôt. Passée avant, l'écran de chargement prend le relais.
- **Passer** : le bouton, Entrée ou Échap. **Le son** : essayé d'office ; refusé par le navigateur, la vidéo joue sans, et toucher l'image le met.
- **Une version allégée** dans la page (`src/page/intro.mp4`, 4,8 Mo au lieu de 12,3 ; commande dans `outils/intro_screen.py`) : ce qui pèse en tête
  retarde le jeu. Même taille d'image ; comparée à la source, aucune différence visible. La page gagne 6,4 Mo.

Contrôle : `outils/check_intro.js`.

Ne vaut plus si : une nouvelle version de l'animation arrive ; le jeu reçoit l'écran titre (D91) ; la page se découpe en vrais fichiers.

## D104 — Le jeu remplit l'écran du téléphone (01/01/2027)

Demandé : sur Android, le plein écran ne prenait pas tout l'écran. Le bouton est sur l'accueil du site, et changer de page en fait sortir :
Chrome remettait ses barres dans le jeu. Sur sa capture, le panneau des quêtes passait aussi sous les flèches.

- **Le jeu demande le plein écran lui-même** (`src/page/fullscreen.js`), au premier toucher, dès l'animation du début, et se met couché. Un navigateur
  ne l'accepte qu'après un toucher. Quitté par le joueur, il revient par le bouton du haut. Seulement au doigt ; Safari sur iPhone ne le permet pas.
- **Les images vont jusqu'aux bords** : le jeu, le sac, le combat et la fin du combat passent sous l'encoche ; les boutons gardent la marge.
- **L'animation et le combat** ont une image moins large qu'un téléphone : l'image déborde, floue, à gauche et à droite. L'agrandir aurait
  coupé des textes et des boutons.
- **Téléphone couché** : le panneau des quêtes se réduit à l'étape en cours et reste au-dessus des flèches ; sous 340 points de haut, il se cache.

Contrôle : `outils/check_phone.js`.

Ne vaut plus si : le jeu devient une application installée ; le combat reçoit des décors plus larges.

## D105 — La famille de Quinquin est celle de ses planches (01/01/2027)

Demandé avec `zone 1/BMC_Famille_Quinquin_Sprites_V01.zip` : le père, la mère, le grand-père et les deux sœurs, dessinés d'après leurs portraits.

- **Leurs images** (`art/pieces/resident_packs.py`) : 4 directions, repos, clignement et marche, 52 images chacun, reprises point pour point, avec le
  relief livré. Elles remplacent les habitants peints de D39 et D62 ; mêmes noms, même taille, mêmes pieds au sol.
- **Des poses répétées**, voulues par la livraison : six poses de marche sur huit images, un repos en deux temps.
- **Son installateur n'est pas utilisé** (`appliquer.cjs`) : il corrige une page déjà fabriquée, la fabrication suivante l'effacerait.
- Portraits, paroles et places ne changent pas. L'animation du début (D103) est une vidéo : la petite sœur y garde son ancien dessin.

Contrôle : `test_residents_are_the_packs`, `art/test_build.py`.

Ne vaut plus si : une nouvelle planche arrive ; un autre habitant reçoit la sienne.

## D106 — Les 17 bestioles du marais redessinées pour le combat (01/01/2027, dessins livrés par l'utilisateur)

Demandé : mettre dans le dépôt les dessins de son « Correctif graphique Zone 1 » : 17 bestioles (004 à 020), 355 poses, leurs effets.
Source : `zone 1/BMC_Correctif_Combat_Z01_V01.zip`, sans son labo ni sa copie du jeu (110 Mo, GitHub refuse plus de 100 par fichier).

- **Lu tel quel** (`outils/marsh_motion.py`) : planches, animations (`anims.cjs`) et grands blocs de `patch.cjs`. Ses petites retouches y sont
  reprises, vérifiées une à une, et se posent après celles du carnet (D56). `src/page/fight_marsh.js` installe les poses.
- **Les anciennes planches de combat de ces 17 ne sont plus embarquées.** La page passe de 75 à 88 Mo.
- **Seul le combat change** : carte, sac et bestiaire gardent leurs dessins, stats et sorts ne bougent pas. Le Cerf-volant a donc deux
  dessins, le nouveau en combat et l'ancien ailleurs.
- **Écarté** : copier le dossier `bestiole/` de la livraison, fait sur une version d'avant D100 ; lancer son `patch.cjs` sur la page fabriquée,
  à refaire à chaque fabrication.

Proposé par Claude : la façon de les brancher.

Ne vaut plus si : une nouvelle version de ces dessins arrive (remplacer le zip), ou le labo V18 est remplacé.

## D107 — Les cadeaux d'adoption, deuxième leçon de Grand-père (01/01/2027, scène livrée par l'utilisateur)

`zone 1/BMC_Adoption_Integration_V01.zip`, seule source, lue telle quelle (`outils/lesson.py`). Le plat préféré de chaque type, le Merveilleux, puis
quatre essais sans rien prendre dans le sac.

- **Grand-père propose les deux leçons**, au choix (`also` dans sa fiche) : gagner sa confiance (D100), et les cadeaux. Même règle : après le premier
  remède, rejouables, la partie ne bouge pas. Sa bulle part dès que l'une des deux est écoutée.
- **Écrans bas** (`src/page/lesson_fit.css`) : sur un téléphone couché, ses boutons sortaient de l'écran et le nom des bestioles était coupé. La scène
  passe à gauche, Grand-père et les boutons à droite. Le fichier livré n'est pas touché.
- Comparé aux règles du jeu : goûts, 50 % de base, Merveilleux, confiance à 60, capture qui ferme l'adoption concordent. La scène dit
  qu'un plat refusé est perdu : vrai en combat, et sur la carte depuis D108.

Contrôle : `outils/check_lessons.js`.

Ne vaut plus si : une nouvelle version de la scène arrive, ou une règle qu'elle explique change.

## D108 — Un plat refusé est perdu sur la carte aussi (01/01/2027)

Choisi par l'utilisateur, sur proposition de Claude. En combat, une bestiole qui n'aime pas un plat le fait perdre ; sur la carte, il restait dans le
sac. Maintenant il est perdu partout (`offer`, `src/wild/meeting.js`), comme le dit la leçon de Grand-père (D107). L'agressivité ne change pas.

Contrôle : `outils/check_lessons.js`.

Ne vaut plus si : la règle change en combat.

## D109 — Solange est celle de sa planche (01/01/2027)

Demandé avec `zone 1/BMC_Solange_Sprites_V01.zip` : Solange, la soigneuse du refuge, a son propre dessin sur la carte.

- **Ses images** : même format et même lecture que la famille (D105), dans le même fichier, renommé `art/pieces/resident_packs.py`. Elles
  remplacent l'habitante peinte du lot 9 (D35) ; même nom (`marsh_bird_keeper`), même taille, mêmes pieds au sol.
- **Son installateur n'est pas utilisé** (`appliquer.cjs`), pour la même raison qu'en D105.
- Portrait, paroles, quête et place ne changent pas. La scène de soin au refuge reste à faire (D102) : la livraison la dit séparée.

Contrôle : `test_residents_are_the_packs`, `art/test_build.py`.

Ne vaut plus si : une nouvelle planche de Solange arrive.

## D110 — Solange soigne l'équipe (01/01/2027, scène livrée par l'utilisateur)

`zone 1/BMC_Refuge_Soins_V04.zip`, seule source, lue telle quelle (`outils/lesson.py`) : une bestiole entre pour toutes les autres, et toute
l'équipe retrouve sa Forme. `src/app/care.js` lui donne les vraies bestioles et applique le soin.

- **Au refuge, en parlant à Solange** : « Tu peux soigner mes bestioles ? », avant sa leçon (D102). Gratuit, autant qu'on veut, après le premier
  remède. Ses horaires ne changent pas : à l'intérieur de 6 h à 12 h et de 14 h à 18 h. Une quête qu'elle propose passe avant ; refusée, les soins suivent.
- **Ce qui est rendu** : toute la Forme, K.-O. compris, et les maux. Les bestioles du refuge ne sont pas concernées. Le Jus n'est pas gardé entre
  deux combats : la scène ne le montre donc pas.
- **La première visite** présente le refuge et les trois bestioles que Quinquin n'a pas choisies (`told`, « refuge ») ; ensuite, l'animation est courte.
- **Une équipe en pleine forme** repart sans animation.
- **À la taille de l'écran** (`src/page/care_fit.css`) : la scène défilait, et son bouton restait en dessous. Le fichier livré n'est pas touché.
- **Clavier** : Entrée, Espace et E pressent ses boutons ; elle n'avait que la souris et Échap.

Proposé par Claude, à valider : la réponse de Quinquin.

Contrôle : `outils/check_care.js`.

Ne vaut plus si : une nouvelle version de la scène arrive ; le Jus se garde entre deux combats.

## D111 — Maman soigne l'équipe (01/01/2027, scène livrée par l'utilisateur)

`zone 1/BMC_Soins_Maman_V01.zip`, seule source, lue telle quelle (`outils/lesson.py`). Même soin que Solange (D110) et même code
(`src/app/care.js`) : ce qui change de l'une à l'autre est dans sa fiche (`lesson.care`, `levels/marsh/residents.json`).

- **À la maison, en parlant à Maman**, à toute heure : « Soigner mes bestioles ». Gratuit, autant qu'on veut, après le premier remède. Ce qu'elle a
  à dire pour la quête principale passe avant ; les soins suivent quand on lui reparle. La soupe est un accessoire : rien n'est pris dans le sac.
- **Qui entre** : la bestiole du départ si elle a besoin de soins, sinon la première blessée. Toute l'équipe remonte en même temps.
- **Papa, la grande sœur et Grand-père** sont dans la scène seulement s'ils sont dans la pièce à cette heure-là.
- **La première fois** est plus longue (`told`, « soins-maman »). Une équipe en pleine forme repart sans animation.

Proposé par Claude, à valider : la question de Maman, « Et tes bestioles, min grand, elles vont bien ? ».

Contrôle : `outils/check_care.js`.

Ne vaut plus si : une nouvelle version de la scène arrive ; le Jus se garde entre deux combats.

## D112 — Émile et Samarou : trois énigmes, un duel, une bestiole (01/01/2027, livraisons de l'utilisateur)

`zone 1/BMC_Emile_Enigmes_V01.zip` et `zone 1/BMC_Samarou_Combat_V01.zip`, seules sources, lues telles quelles.

- **Émile**, habitant du Grand Arbre à toute heure. Lui parler ouvre sa scène, après le premier remède : trois énigmes, puis un duel contre sa seule
  bestiole, puis il la donne. Tout est dans sa fiche (`challenge`, `levels/marsh/residents.json`) ; `src/app/challenge.js` lance le vrai combat.
- **Ce qui reste acquis** (`profile.story.told` : « emile-enigmes », « emile-duel », « emile-bestiole ») : les énigmes réussies, même après une
  défaite ; la victoire, même si la remise échoue. La bestiole et sa marque s'enregistrent ensemble : elle ne se donne qu'une fois. L'équipe est
  soignée avant le duel, comme pour les autres (D64). Équipe pleine : elle part au refuge.
- **Samarou est BMC-191**, Air et Verdure, offert : ni sauvage, ni pêché, sans évolution. Choisis par l'utilisateur : niveau 8 au duel et au don (la
  baisse de D94 ne s'applique pas), ses stats « rapides », et les cinq noms d'attaques de la livraison.
- **Ses animations de combat sont les siennes** (`src/page/fight_acted.js`, `outils/acted_motion.py`) : l'attaque choisit la séquence selon ce
  qu'elle est, Air et Verdure séparés, et le coup porte à l'instant prévu par son script. Écarté : le réduire aux sept poses du carnet ; elles ne
  servent qu'au bestiaire et aux soins. Une autre bestiole livrée ainsi est une fiche de plus (`motion`, `art/sources/added_creatures.json`).
- **Émile est dessiné derrière Samarou pendant le duel** (demandé par l'utilisateur) : ses grands dessins livrés, rangés dans la forme de la planche du
  Minot, à sa place et avec ses gestes (`outils/trainers.py`).

Proposé par Claude, à valider : rareté « Rare », rôle « Vitesse » ; « Vrille végétale » apprise au niveau 3 ; les sorts suivants, empruntés au grimoire
(Rase-branches, Photosynthèse, Feuilles tranchantes, Vent contraire, Envol solidaire, Cyclone des Flandres, Descente en piqué) ; le décor du bois.

Contrôle : `outils/check_challenge.js`.

Ne vaut plus si : le grimoire reçoit les vrais sorts de Samarou ; une nouvelle version d'une des deux livraisons arrive.

## D113 — Les bestioles de départ ont leur cinématique d'évolution (01/01/2027, livraison de l'utilisateur)

`zone 1/BMC_Evolutions_Starters_V02.zip`, seule source, lue telle quelle (`outils/bag_screen.py`). Marmotte d'eau, Boule de vase, Chiconou et
Cerf-volant jouent leur cinématique de 6,7 s en plein écran ; « Passer » ou Échap la coupe. Toutes les autres gardent l'animation de D48.

- **Les règles ne changent pas** (D48, D52) : mêmes niveaux, même confirmation ; l'espèce a déjà changé quand l'image commence, la couper ne perd rien.
- **Deuxième évolution au niveau 38** pour Marmousse, Vasouillard et Brisail, comme Chicosta (choisi par l'utilisateur). Elles n'avaient pas de
  niveau : le jeu les laissait évoluer aussitôt.
- La cinématique écrit ses propres noms : si un nom ou un niveau n'est plus celui du jeu, la fabrication s'arrête.
- Écarté : son `patch.cjs`, qui corrige une page déjà fabriquée ; la retouche est dans `src/page/bag_team.js`.

Contrôle : `outils/check_evolution.js`.

Ne vaut plus si : une nouvelle version de la cinématique arrive ; un niveau ou un nom d'évolution change.

## D114 — Une attaque apprise se montre dans sa fiche, à la fin du combat (01/01/2027, livraison de l'utilisateur)

`zone 1/BMC_Competences_V01.zip`, seule source, lue telle quelle (`outils/fight_screen.py`) ; `src/page/fight_lesson.js` la branche.

- **Après l'expérience**, une fiche par attaque apprise : son icône, son effet, ses chiffres. « Équiper » demande laquelle des quatre remplacer, puis
  confirme ; « Plus tard » ou Échap la laisse dans le grimoire, marquée nouvelle. Le combat attend la dernière fiche pour se fermer.
- Elle remplace le bouton « La prendre » et ses réglages (D52), supprimés. Les niveaux et les attaques ne changent pas.
- Écarté : son `patch.cjs`, qui corrige une page déjà fabriquée, et son repli sur l'ancien bouton.
- L'expérience gagnée hors combat (quêtes) n'ouvre pas la fiche, comme le dit sa notice.

Contrôle : `outils/check_skills.js`.

Ne vaut plus si : une nouvelle version de la fiche arrive ; le nombre d'attaques portées change.

## D115 — Chez Solange, un écran pour ranger son équipe (01/01/2027, livraison de l'utilisateur)

`zone 1/BMC_Refuge_Equipe_V01.zip`, seule source, lue telle quelle (`outils/bag_screen.py`) ; `src/page/bag_refuge.js` l'ouvre dans la page du sac.

- **Deux entrées**, au refuge seulement (D49) : la réponse « Gérer mon équipe » de Solange (`lesson.team`, `levels/marsh/residents.json`), entre ses soins
  et sa leçon ; le bouton « Gérer » de l'onglet Équipe. Glisser une bestiole marche toujours.
- **Rien ne change avant « Valider »** ; l'équipe passe alors par l'état du sac, comme un échange à la main. L'écran garde une bestiole debout dans l'équipe.
- Écarté : son `patch.cjs`, qui corrige une page déjà fabriquée, et son `setRefugeTeam`, deuxième chemin d'enregistrement pour la même donnée.

Contrôle : `outils/check_refuge_team.js`.

Ne vaut plus si : une nouvelle version de l'écran arrive ; le refuge a un nombre de places limité.

## D116 — Toute l'équipe tombée, Quinquin se réveille chez Solange (01/01/2027, scène livrée par l'utilisateur)

`zone 1/BMC_Defaite_V01.zip`, seule source, lue par `outils/lesson.py` ; `rescue`, dans `src/app/care.js`, la branche.

- **Quand** : battu par une bestiole sauvage, pêche comprise, et plus personne debout dans l'équipe. Les duels (Minot, habitants, Émile) et les
  bestioles d'une quête gardent le retour à la carte (D84).
- **Ce qui se passe** : Quinquin s'agenouille près de la dernière tombée, puis arrive au rez-de-chaussée du refuge (5, 6) ; Solange soigne toute
  l'équipe, maux compris. Les bestioles du refuge ne changent pas. Ni brique, ni objet, ni expérience perdus. Passer la scène soigne aussi.
- **Où il arrive, et chez qui** : `lesson.care.rescue`, `levels/marsh/residents.json`. Une zone sans cette fiche garde le retour à la carte.
- **Ses images ne sont pas embarquées deux fois** : celles du refuge sont exactement celles des soins (D110), la fabrication le vérifie ; celles des
  bestioles viennent du bestiaire (`facePose`). 41 Ko au lieu de 4,5 Mo.
- Écarté : son `patch.cjs`, qui corrige une page déjà fabriquée.

Contrôle : `outils/check_defeat.js`.

Ne vaut plus si : une nouvelle version de la scène arrive ; perdre doit coûter quelque chose.

## D117 — La relève en combat a son film, et garde tous les maux (02/01/2027, livraison de l'utilisateur)

`zone 1/BMC_Relais_V01.zip`, seule source (`outils/fight_screen.py`) : Quinquin rappelle l'une et lance l'autre, en 2,4 secondes.
Elle remplace l'échange de D54 (`relayer`) et son entrée en scène, supprimés ; le choix de la bestiole (`src/page/fight_relay.js`) ne change pas.

- **Règle changée** : celle qui sort garde tous ses maux pendant le combat, arrêtés tant qu'elle est sur le banc. Avant, le Sommeil, la Confusion,
  l'Étourdissement, l'Aveuglement et la Provocation partaient en la changeant. Ses bonus et son coup préparé sont toujours perdus.
- **Inchangé** : un échange choisi laisse l'adversaire jouer, un remplacement après un K.-O. non ; l'Enracinement interdit l'échange ; entre deux
  combats, seuls les maux durables restent (D51).
- **Une retouche**, vérifiée à la fabrication : le film s'annulait parfois, quand sa première image datait d'un instant avant son départ.
- Mouvements réduits : l'échange se fait sans film.
- Écarté : son `patch.cjs`, qui corrige une page déjà fabriquée.

Contrôle : `outils/check_relay.js`.

Ne vaut plus si : une nouvelle version de la relève arrive ; changer de bestiole doit soigner quelque chose.

## D118 — Une nouvelle bestiole a sa scène de bienvenue, puis sa fiche (02/01/2027, livraison de l'utilisateur)

`zone 1/BMC_Bienvenue_V01.zip`, seule source, lue par `outils/welcome_scene.py` ; `src/app/welcome.js` la lance.

- **Quand** : une des 31 bestioles sauvages du marais vient d'être prise ou adoptée, sur la carte ou au combat, pêche et quêtes comprises.
  Première de son espèce : la scène, puis sa fiche. Déjà eue : une scène courte, sans fiche. « Passer » mène droit à la fiche.
- **Au combat**, elle remplace la fiche du labo (`fichePrise`), qui ne reste que pour une espèce sans scène.
- **Équipe pleine** : la question de D77 revient derrière la fiche, inchangée.
- **Ce qui est retenu** : `profile.wild.welcomed`, les espèces déjà accueillies. Une ancienne partie part des bestioles qu'elle a encore.
- **Rien n'est embarqué deux fois** : les décors, la planche de Quinquin, les noms, les chiffres et les attaques sont ceux du jeu ; la fabrication
  arrête tout si la planche ou les attaques diffèrent. 2 Mo au lieu de 5.
- Mouvements réduits : la fiche vient d'emblée.
- Sans scène : les starters, Samarou offert, les évolutions ; la livraison n'en a pas.
- Écarté : son `patch.cjs`, qui corrige une page déjà fabriquée.

Contrôle : `outils/check_welcome.js`.

Ne vaut plus si : une nouvelle version de la scène arrive ; une nouvelle zone a ses propres bestioles.

## D119 — Le haut de l'écran est dégagé : un encart qui se réduit, une roue dentée (02/01/2027)

Demandé, capture à l'appui : sur téléphone, l'encart du lieu passait par-dessus la jauge de pêche, qu'on ne voyait plus.

- **L'encart du lieu** (`src/app/header.js`) : le toucher le réduit au nom du lieu, le toucher encore le rend entier. Le jeu s'en souvient.
- **Une roue dentée**, seule en haut à droite, ouvre les trois boutons : plein écran (au doigt seulement), Rejouer, Atelier. Le menu se ferme dès qu'on
  choisit ou qu'on touche ailleurs. Atelier ouvert, elle le referme. Remplace les boutons de D18, D82 et D104, dont les effets ne changent pas.
- **La mini-carte, au doigt** : 144 points de côté au lieu de 160 (90 %), et plus haut, sous la roue dentée quand le téléphone est couché. Sur un écran
  très bas, elle rétrécit pour ne pas toucher les boutons. À la souris, rien ne change.
- **Proposé par Claude** : pendant la pêche, sur un écran bas, l'encart se réduit de lui-même. Entier, il recouvrirait encore la jauge.
- Écarté : cacher tout le haut de l'écran pendant la pêche.

Contrôle : `outils/check_phone.js`.

Ne vaut plus si : le jeu reçoit un vrai écran de réglages ; la jauge de pêche change de place.

## D120 — Félix joue au 421, au Poney Fringant (02/01/2027, livraison de l'utilisateur)

Livré d'abord par `zone 1/Ajout-Felix-421-Dedou.zip` (D121) ; le jeu de dés vient maintenant de D123, lu par `outils/lesson.py` ; `src/app/pastime.js` ouvre le jeu.

- **Félix** se tient en bas à gauche de l'estaminet, à toute heure, sans bouger. Lui parler ouvre le 421 : sa scène parle pour lui. Le jeu attend dessous.
- **Aucune brique ne s'y gagne ni ne s'y perd**. Trois victoires de suite donnent une bestiole : D121.
- **Son image** (`marsh_dice_player`, `art/pieces/marsh_characters.py`) : la livraison teintait Gaston le charron en vert, peau comprise. L'utilisateur a
  choisi un visage normal : il a sa propre tenue, aux mêmes couleurs, sur les habits seulement.
- **Proposé par Claude** : la bulle « ! » s'efface après la première partie ; la livraison la laissait toujours, comme une quête jamais finie.
- Écarté : la page et le moteur joints au zip. Ils viennent d'une ancienne version du jeu et auraient effacé tout ce qui a été fait depuis.

Contrôle : `outils/check_pastime.js`.

Ne vaut plus si : on peut miser des briques ; Félix reçoit un autre dessin.

## D121 — Dédou, le lot de Félix (02/01/2027, livraison de l'utilisateur)

`zone 1/Ajout-Felix-421-Dedou.zip`, seule source du dessin (son jeu de dés est remplacé par D123) ; sa fiche est dans `art/sources/added_creatures.json`, le lot dans celle de
Félix (`prize`, `levels/marsh/residents.json`).

- **Le défi** : trois victoires de suite au 421 donnent Dédou, type Farfelu, une seule fois. Une défaite, ou un abandon après le premier lancer, remet la
  série à zéro, même en rechargeant la page. La série est gardée avec la partie. Équipe pleine, il attend au refuge (D77).
- **Sa fiche, ses douze attaques et leurs icônes** sont celles de la livraison : chaque attaque suit un sort de Briquol, sous son propre nom et en Farfelu.
  Aucune immunité, comme livré ; les autres Farfelu sont immunisées contre la Confusion.
- **Un seul dessin** pour toutes ses poses, retourné quand il est du côté du joueur. Le combat le fait bouger en entier.
- **Numéro 192** : la livraison disait 191, déjà pris par Samarou (D112).
- **Proposé par Claude** : il arrive au niveau de la première bestiole de Quinquin, comme dans l'ancien moteur ; il est « Offerte » au bestiaire, comme Samarou,
  au lieu de « Défi de Félix », que l'écran ne connaît pas ; le texte du don est raccourci.
- Écarté : `dedou.js`, l'`index.html` et le moteur joints au zip. Ils sont faits pour une ancienne version du jeu.

Contrôles : `outils/check_prize.js` (le gagner, le retrouver), `outils/check_prize_fight.js` (le combat).

Ne vaut plus si : Dédou reçoit ses propres poses, ou une évolution.

## D122 — Dix-sept bestioles changent de nom (02/01/2027, livraison de l'utilisateur)

`zone 1/Mise-a-jour-noms.zip`, seule source de la liste (`bestiole/noms.js`), lue par `outils/creature_names.py`.

- **Renommées** : Marmouille, Vasouille, Ventalon (trois des bestioles de départ), Taupiche, Brocroc, Perchouille, Picnoche, Barbilloute, et les formes du
  Minot : Grainlion, Dunagriffe, Dunarque, Rusépine, Fourberoy, Caniculine, Caniculasse, Boulambard, Boulégant.
- **Le nom seul change** : numéros, dessins, stats et parties enregistrées restent. « Brochet Crasse » devient « Brocroc Crasse ».
- **Les livraisons gardent les anciens noms**, qui les relient entre elles pendant la fabrication ; `assembler.py` les change à la fin. Un nouveau nom
  absent de la page arrête la fabrication. Nos propres fichiers écrivent les nouveaux.
- **Proposé par Claude** : les noms changent aussi dans les quêtes, les leçons, l'évolution et les répliques, que la livraison ne couvrait pas.
- **Restent** : l'attaque « Bond du brochet », et les noms communs (« la marmotte te suit », la perche du batelier).
- Écarté : l'`index.html` joint. Il appelle un ancien moteur.

Contrôle : la fabrication ; `outils/check_lessons.js` lit le nouveau nom de Ventalon.

Ne vaut plus si : les livraisons elles-mêmes prennent les nouveaux noms.

## D123 — La table du 421, animée (02/01/2027, livraison de l'utilisateur)

`zone 1/Interface-421-animee.zip`, seule source du jeu de dés, lue par `outils/lesson.py`. Elle remplace l'ancienne table ; les règles et le défi ne changent pas.

- **La table** : tapis vert, dés en volume qui roulent, pot et jetons dessinés, étoiles de la série, page de règles. Qui demande moins d'animations à son
  appareil voit les dés se poser sans rouler.
- **Quitter en pleine partie se confirme**, aussi avec Échap : la partie, et la série, seraient perdues.
- **Proposé par Claude** : le portrait de Félix est sa tenue du jeu (D120) ; la livraison montrait celle du charron. Son gros plan, prévu par la livraison,
  était bridé par une règle de notre page.
- **Téléphone** : elle a sa propre mise en page ; `pastime_fit.css` (D120) est supprimé. Les règles, plus longues, défilent sur un téléphone couché.

Contrôles : `outils/check_pastime.js`, `outils/check_prize.js`.

Ne vaut plus si : Félix reçoit un vrai portrait.

## D124 — La fiche de dresseur et le guide de l'honneur (02/01/2027, livraison de l'utilisateur)

`zone 1/Lumibave-quete-interactive.zip` (la dernière livraison, qui la reprend, D126), seule source, lue par `outils/trainer_card.py` ; `src/app/trainer_card.js` lui donne les chiffres de la partie.

- **La fiche** : un onglet « Profil » dans le sac. Honneur et rang, bestioles adoptées et capturées, équipe, victoires, et deux défis : le 421 de Félix et la
  cueillette de Solange (`trainer`, `levels/marsh/level.json`).
- **L'honneur** est le respect que le jeu comptait déjà sans le montrer (`profile.wild.respect`) : ses règles ne changent pas. Cinq rangs, de Braconnier à
  Protecteur des bestioles. Chaque rencontre le montre, avec un guide à ouvrir, et dit s'il vient de bouger.
- **Papa** l'explique en donnant l'épuisette : quatre répliques livrées en patois, mises dans le français qu'il parle maintenant.
- **Les victoires** se comptent depuis cette version. La première bestiole et les cadeaux (Samarou, Dédou) ne sont ni adoptés ni capturés.
- **Proposé par Claude** : toutes les victoires comptent, duels compris, et un duel de plusieurs bestioles compte une fois ; l'équipe est sur six (D77), la
  livraison disait cinq ; le guide dit aussi que la première bestiole fait passer l'honneur à 60 ou à 35, ce que la livraison oubliait.
- Écarté : le reste du moteur joint, d'une ancienne version.

Contrôles : `outils/check_trainer_card.js` ; `outils/check_prize_fight.js` pour le compte des victoires.

Ne vaut plus si : l'honneur et le respect se séparent, ou la fiche suit d'autres défis.

## D125 — L'honneur change l'accueil des habitants et les prix de Ginette (02/01/2027, livraison de l'utilisateur)

`zone 1/Remises-Ginette.zip`, seule source de l'épicerie ; l'accueil est lu dans la livraison suivante, qui le reprend (D126). Le tout par `outils/trainer_card.py`.

- **Les remises** : 10 % dès 60 d'honneur, 20 % dès 80, sur tous les achats ; chaque prix est arrondi à la brique. La revente ne change pas. Ginette l'annonce,
  l'ancien prix reste barré, et le guide de l'honneur le dit. Le script de l'épicerie livré remplace celui de la maquette.
- **Toutes les épiceries du jeu**, dans chaque zone, suivent la même règle avec le même honneur (choix de l'utilisateur, 02/01/2027). Rien à refaire pour une
  nouvelle : un habitant de rôle `grocer` ouvre le même étal. Le guide de l'honneur dit « Dans chaque épicerie ».
- **L'accueil** : 26 habitants du marais disent d'abord ce qu'ils pensent de Quinquin, selon son rang, puis ce qu'ils avaient à dire. Au rang Aventurier
  (40 à 59), rien de plus, sauf Félix. La famille, le Minot, les pêcheurs, le caïd et Émile n'en ont pas dans la livraison.
- **Pendant le prologue** : pas d'accueil, l'histoire parle seule.
- **Proposé par Claude** : Félix dit son accueil à sa table, à la place de « Assieds-te, biloute ! » ; la table livrée (D123) ne le prévoyait pas.
- **À savoir** : adopter sa première bestiole donne 60 d'honneur, donc la remise de 10 % dès le début ; la capturer donne 35.
- Écarté : la page et le moteur joints, d'une ancienne version.

Contrôle : `outils/check_honor.js`.

Ne vaut plus si : les prix dépendent d'autre chose que l'honneur, ou la première bestiole ne le change plus.

## D126 — La lanterne du marais, et Lumibave (02/01/2027, livraison de l'utilisateur)

`zone 1/Lumibave-quete-interactive.zip`, seule source du dessin, des lueurs et de la scène d'approche (`outils/lesson.py`) ; la fiche de dresseur et l'accueil
(D124, D125) y sont lus aussi. La quête est dans `levels/marsh/quests.json` (`lantern`), la bestiole dans `art/sources/added_creatures.json`.

- **La quête** : à 80 d'honneur, Léon ; puis Albert, Mémère Germaine, trois lueurs autour de la cabane dans n'importe quel ordre, et Léon de 18 h à minuit.
  Commencée, elle continue même si l'honneur baisse. Ses répliques et ses consignes sont celles de la livraison.
- **L'approche** : cinq pas, un par signal vert, puis la main tendue. Un pas de travers fait recommencer l'approche, sans perdre les lueurs.
- **Lumibave**, type Farfelu, ses douze attaques et leurs icônes : comme livrés. Un seul dessin, comme Dédou (D121). Il arrive au niveau de la première bestiole.
- **Léon reste à sa cabane jusqu'à minuit** ; il rentrait à 22 h.
- **Numéro 193** : la livraison disait 192, déjà pris par Dédou.
- **Proposé par Claude** : c'est une vraie quête du jeu (D59), qui se prend ou se refuse (D69), avec son suivi à l'écran et sa page au sac, en plus du défi
  livré au profil ; son résumé et sa récompense écrite sont de Claude. Le dessin garde ses proportions ; la livraison l'aplatissait dans un carré.
- **Moteur** : deux genres d'étapes de plus (`lights`, `approach`, `src/app/quest_hunt.js`) et une condition d'honneur (`honor`).
- Écarté : l'`index.html`, le moteur et `dedou.js` joints, d'une ancienne version.

Contrôles : `outils/check_lantern.js` ; son combat, `BEAST=193` avec `outils/check_prize_fight.js`.

Ne vaut plus si : Lumibave reçoit ses propres poses ou une évolution ; la quête ne dépend plus de l'honneur.

## D127 — Félix dit un dicton du Nord avant la partie (02/01/2027, choix de l'utilisateur)

Sur la table du 421, un dicton tiré au hasard remplace « Gagne trois parties de suite pour obtenir Dédou… » (D123).

- **Les dictons** sont dans la fiche de Félix (`sayings`, `levels/marsh/residents.json`). Ce sont de vrais dictons, relevés sur des sites du Nord ; Claude a fait
  le choix des six. Leur orthographe varie d'un site à l'autre.
- Le but reste dit par les étoiles « Série 0/3 » et par la fiche de dresseur (D124).

Contrôle : `outils/check_prize.js`.

Ne vaut plus si : la table annonce de nouveau son lot.

## D128 — La zone 1 a son compte de quêtes secondaires (02/01/2027, choix de l'utilisateur)

Le marais s'arrête à douze quêtes secondaires (`levels/marsh/quests.json`), plus les énigmes d'Émile (D112) et le 421 de Félix (D120).

- **Pas de nouvelle quête secondaire** dans la zone 1, et Claude n'en propose pas.
- **Restent possibles** : corriger ou retoucher celles qui existent, continuer la quête principale, et les quêtes des autres zones (D74).

Ne vaut plus si : l'utilisateur ou Rodolphe rouvre la liste.

## D129 — Quinquin peut dormir pour passer le temps (02/01/2027, choix de l'utilisateur)

Beaucoup d'habitants rentrent chez eux le soir ; la nuit durait huit minutes d'attente (D35).

- **Son lit**, dans sa chambre, se touche ou s'active comme le reste : « Dormir », puis jusqu'au matin (7 h) ou jusqu'au soir (18 h). L'écran se ferme, l'heure
  change, la partie s'enregistre. Ses cases et ses réveils sont dans `levels/<zone>/level.json` (`bed`) ; `src/app/bed.js` les lit.
- **Dormir ne soigne personne** : c'est l'affaire de Maman et de Solange (D110, D111).
- **Chez lui seulement**, et après le prologue, qui tient sa propre heure.
- **Seule l'heure avance** : ce qui repousse ou revient suit le temps de jeu, pour que dormir ne serve pas à tout faire repousser.
- Proposé par Claude et accepté : les deux heures et les limites ci-dessus. De Claude : les textes, et la dernière limite.

Contrôle : `outils/check_bed.js`.

Ne vaut plus si : on peut dormir ailleurs, ou dormir rend la Forme.

## D130 — La Côte d'Opale, zone 2, se fait par jalons ; le premier est son plan jouable (02/01/2027, choix de l'utilisateur)

- **Choisi par l'utilisateur** : les deux caps, 200 × 200 cases, les dessins du premier village gardés et son plan refait ; l'entrée au sud, la sortie à l'est,
  la mer au nord-ouest ; un travail par jalons, comme Rodolphe pour le marais. Leur liste : `docs/conception/2027-01-02-zone-2-cote-opale.md`.
- **La carte** : `art/maps/opal_plan.py` est la seule source du plan, `art/maps/opal_generate.py` en tire la carte fine. Le marais garde son générateur : chaque
  zone nomme le sien (`mapMaker`, `level.json`), ce que D75 laissait à régler à la deuxième zone. Les deux partagent ce qui ne dépend d'aucun lieu (`terrain.py`).
- **Un seul étage** : c'est la falaise qui barre le passage, pas la hauteur.
- **Y jouer** : `BMC_LEVEL=opal python3 -I outils/assembler.py dist/opal.html`. Le jeu publié reste celui du marais (`levels/start.json`).
- **Provisoire** : les panneaux « Ici, … » tiennent la place de ce qui n'est pas dessiné ; les portes sont fermées, sauf celle du refuge (D131) ; ni quête, ni bestiole sauvage ;
  `zone` vaut `Z1` dans `level.json`, pour que le combat garde les bestioles du marais tant que celles de la côte ne sont pas livrées.
- **Hors de la zone, deux retouches d’une ligne**, compte demandé par la marche à suivre : sans joueur de dés, pas de table du 421 (`outils/lesson.py`) ; sans
  défis de zone (`trainer`, `level.json`), pas d’onglet Profil au sac (`src/app/bag_screen.js`). Le marais ne change pas.
- L'ancien village (`src/biomes/opal_coast.js`) reste tant que les contrôles s'en servent (`outils/replay.mjs`, `outils/walk_village.js`).

Ne vaut plus si : l'utilisateur refuse ce plan, ou une même page doit contenir les deux zones.

## D131 — Zone 2, jalon 2 : six sols de plus ; le refuge ouvert sur la place (02/01/2027)

- **Choisi par l'utilisateur** : le plan du jalon 1 est reçu ; il manquait un refuge au village.
- **Le refuge** existait au plan, mais en retrait, fermé, sans panneau. Il échange sa place avec l'épicerie et donne sur la place. Son intérieur est une donnée du plan
  (`INTERIORS`, `art/maps/opal_plan.py`). La responsable du document y dit ses deux répliques, mot pour mot (`levels/opal/residents.json`).
- **Ses soins ne sont pas branchés** : les scènes livrées (D110, D115, D116) portent le nom, le portrait et la maison de Solange. À l'utilisateur de dire qui soigne ici.
- **Les sols** (proposés par Claude, `art/pieces/opal_soils.py`) : pelouse rase et craie à nu, humeurs de l'herbe ; sable mouillé, humeur du sable ; galets, labour,
  chaume. Ceux du premier village restent. Le générateur les pose selon la falaise et l'eau (`SOIL_REACH`).
- **Le témoin**, du cran aux champs, est validé par l'utilisateur le 02/01/2027 : les sols sont posés sur toute la carte.
- **Moteur, une retouche** : la mini-carte ignorait les carreaux à parité (D20) et montrait ces sols en noir ; elle les lit, au marais aussi.
- Le générateur du marais ne prend que ses propres humeurs (`art/maps/soils.py`) ; sa carte ne change pas.

Ne vaut plus si : l'utilisateur refuse ces sols, ou livre une scène de soin pour la Côte d'Opale.

## D132 — Zone 2, jalon 3 : trois eaux, et un fond de mer posé en tapis (02/01/2027)

- **Choisi par l'utilisateur** : le jalon 2 est reçu, sols compris. Un rivage témoin d'abord, comme pour les sols (D130).
- **Trois eaux** (proposées par Claude, `levels/opal/tileset.js`) : contre la plage on voit le sable, puis l'eau claire et ses herbiers, puis le large. Le
  générateur les pose selon la distance au rivage (`SHORE_WATER`, `SHALLOW`).
- **Le village englouti** (proposé par Claude, `art/pieces/opal_sea.py`) : trois maisons du village, leur toit crevé, des murets, une rue, le varech et des rochers. Ce
  sont les dessins mêmes de `houses.py`, assombris comme le demande la charte : retoucher une maison retouche sa jumelle sous l'eau.
- **Des tapis à demi transparents** : l'eau du moteur bouge à travers eux ; ils ne bloquent rien. Le plan les place (`SEABED`), le générateur refuse ceux qui dépassent
  de l'eau ou passent sous un ponton. Écarté : les peindre dans le calcul de l'eau, qui aurait demandé une image de plus au rendu.
- **Moteur, une retouche** (`src/rendu/carres.js`) : la marge des carrés dessinés supposait des dessins de 4 cases au plus ; chaque couche de sol garde maintenant celle
  de son plus grand dessin, pour qu'une maison de 6 cases ne manque pas au bord de l'écran. Au marais, rien ne change à l'image.
- **Le témoin**, entre les deux pontons, est validé par l'utilisateur le 02/01/2027 : la mer est posée sur toute la côte. Varech et rochers s'y sèment au hasard
  dans l'eau claire (`SEABED_SCATTER`), les rochers seuls au pied du Gris-Nez.

Ne vaut plus si : l'utilisateur refuse ces eaux ou ce fond de mer.
