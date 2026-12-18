# Le village de la Côte d'Opale, jouable en entier : conception

> Écrite le 17/12/2026 dans le bac à sable, aujourd'hui archivé (`projet-l/archives-2026-12-17.tar.gz`, voir D17) : les chemins
> `bac-a-sable/…` et les lots ci-dessous renvoient à cette archive et à l'histoire du village.

*17/12/2026. Remplace la vitrine du matin (`2026-12-17-vitrine-cote-opale.md`), trop petite pour la demande.*

## Pourquoi

Rodolphe, après les essais de finesse (`bac-a-sable/essais/finesse/`) : « On sait qu'on arrive à plutôt bien
travailler. Et c'est ce genre de résultat qu'on veut. » Il veut maintenant :
- **un village type Pokémon Rubis** : une vraie surface jouable, « pas juste du rail » ;
- **une ville où l'on se promène** entre les bâtiments, la place du marché et les pontons, avec de la densité
  et du détail ;
- **le niveau de finition des essais**, en 2D HD ;
- une méthode qui évite de « tout le temps repasser dessus ».

Le village est le premier lieu du jeu qui doit faire rêver. C'est aussi la pièce de référence pour tous les
villages suivants.

## Ce qui est décidé

| Sujet | Décision | Source |
|---|---|---|
| Moteur | Le moteur en cases, vu de dessus (D1, D5, D10). | D10 |
| Méthode | **C : les deux à la fois.** Les sols en carreaux à raccords. Les gros éléments sont des pièces uniques dessinées une à une. Des détails sont semés à la main. | Rodolphe, 17/12 |
| Fabrication | Chaque pièce sort d'un **script Python** (comme les essais de finesse). Tous les scripts partagent une boîte à outils : palettes, lumière, contours. Le résultat est une image fixe (PNG), que le moteur charge par `remplacerPlanche` (`src/rendu/monde.js:101`). | Rodolphe, 17/12 (« toi tu fais les parties peintes ») |
| Lumière | Chaque pièce sort avec sa couleur **et** son relief, que les scripts connaissent déjà. La lumière jour, nuit et météo de D11 s'en sert. | D11 |
| Intérieurs | **Seulement 5** : l'épicerie, l'atelier des récupérateurs, le refuge, le phare et la maison du chef (mairie). Les maisons de comblement restent fermées : un habitant parle sur le seuil. | Rodolphe, 17/12 |
| Référence | Sea of Stars pour la finition, Rubis pour la façon de jouer : la circulation, la taille, les portes. On reprend leurs techniques, jamais leurs dessins, leurs lieux ni leurs plans. | D10 |

## Ce que contient le village

**Le programme vient du document** (`BMC_Histoire_01_V05.docx`, zone 02). Il a déjà été relevé dans
`essais/iso-cote-opale/` : `layout.js`, `village.js` et `placements.js`. On le reprend tel quel, sans le
retaper.

**La vue :** la mer est en bas de l'écran, pour qu'on voie la face des falaises (comme l'essai isométrique).

**Les lieux :**
- Le plateau et son village :
  - 11 bâtiments : la maison du chef (mairie), l'épicerie, l'atelier des récupérateurs, le refuge, la maison du
    gardien, et six maisons (jaune, blanche aux volets bleus, maisonnette, blanche, rouge, du sud-est) ;
  - la place du marché, avec les étals du poissonnier et de l'épicerie ;
  - les chemins vers Gravelines et vers le phare.
- Le vieux phare sur sa pointe.
- La falaise de craie, avec deux escaliers (nord et sud) et deux entrées de grotte (nord et sud).
- La plage des récupérateurs, les dunes, et la mer : eau transparente sur un fond dessiné.
- **Des pontons et des barques.** Le document n'en a pas, mais Rodolphe les demande.
- **Les habitants du document, avec leurs répliques :**
  - le poissonnier, les deux récupérateurs et la bestiole marine ;
  - la responsable du refuge, le vieux gardien et le mécanicien ;
  - trois figurants.

**L'architecture flamande et Côte d'Opale :**
- de la brique et du badigeon blanc ;
- des pignons à gradins et des volets de couleur ;
- des jardinières fleuries ;
- des toits variés (tuile rouge, ardoise, tuile vernissée noire) et des cheminées qui fument.

**La végétation :** de la même famille que l'essai 3 (aubépines couchées, argousiers, fougères, hautes herbes,
armérie), plus les plantes du littoral (oyats, chardon bleu) et des fleurs aux façades (roses trémières,
hortensias, géraniums).

**La taille proposée (à valider sur le plan en blocs gris) :** environ 60 × 56 cases, soit 3 écrans de large
sur 5 de haut. L'échelle du plan isométrique est multipliée par 2,2, pour qu'une maison fasse 5 à 7 cases de
large et que les rues laissent passer.

**Toutes les zones extérieures sont accessibles à pied** : on ne passe d'une zone à l'autre que par des
escaliers, des pontons ou des portes.

## La méthode qui évite de repasser dessus

1. **La charte d'abord.** Un fichier unique fixe :
   - l'échelle : 32 points par case ;
   - la vue : Rubis, toit et façade visibles ;
   - la lumière : en haut à gauche ;
   - les palettes : des rampes dont la teinte tourne ;
   - les contours : colorés, jamais noirs ;
   - le traitement de l'eau.

   Chaque pièce la suit. Une retouche générale s'y fait une fois, puis on relance les scripts.
2. **Les pièces sont des scripts**, regroupés dans un dossier à part. Ils utilisent tous la même boîte à
   outils, qui ne recopie jamais les palettes. Une seule commande redessine tout et assemble la planche.
3. **Le gros œuvre avant le second œuvre.** Le village est d'abord jouable en blocs gris. Rodolphe valide les
   distances et les passages, puis on peint.
4. **La réception par lots**, aux points fixés ci-dessous, pas pièce par pièce.

## Les lots et leurs réceptions

| Lot | Contenu | Réception par Rodolphe |
|---|---|---|
| 0 | La charte écrite et la chaîne complète (script → PNG → moteur), prouvées sur **un carreau de sol et une maison**. Elles s'affichent dans le jeu à la même finesse que les essais, avec la lumière plate d'aujourd'hui. La page affiche la taille d'image maximale de la carte graphique et le nombre d'images par seconde. | Courte : il ouvre la page sur son iPad et dit « fluide » ou « ça rame », puis lit le chiffre affiché. |
| 1 | Le **plan en blocs gris jouable** : tout le village, les 11 bâtiments, les rues, les escaliers, les pontons et les portes. Les portes des 5 intérieurs mènent à des salles grises. | **Oui : il se promène et valide le plan.** |
| 2 | **La rue témoin, peinte** : la place du marché et deux maisons. Elle sert aussi de **preuve de D11** : la lumière en relief est construite dans le moteur et comparée avant/après sur cette rue (sa sortie, « pas de gain net », ramène à la lumière plate). Le temps mesuré sur ce lot fixe le budget du reste. | **Oui : c'est la finition qui servira de modèle pour tout le reste.** |
| 3 | Le reste de l'extérieur peint : maisons, phare, falaise, plage, mer, pontons, végétation, détails semés. | Oui. |
| 4 | Les 5 intérieurs peints. | Oui. |
| 5 | La vie : les habitants et leurs répliques, les mouettes, la fumée, la météo (soleil, nuages, pluie, brume, tempête). | Oui. |

**Réception du lot 1 (17/12, Rodolphe) :** « c'est une sandbox… uniquement un showcase ». Plan gardé tel quel ; lot 2 lancé, plan dans `2026-12-17-lot2-rue-temoin-plan.md`.

**Réception du lot 2 (17/12, Rodolphe, sur la page `lot2-comparaison.html` et le jeu) :** la finition des deux
maisons, du pavé et des étals est le modèle du lot 3 ; le relief est gardé ; sur l'iPad, « fluide » (aucun chiffre
relevé) ; le budget des lots 3 à 5 est accepté, avec deux témoins à mesurer d'abord : la mer et l'habitant.
Après la réception, la relecture a changé le soleil de midi (le relief n'éclaircit plus toute la place) : la page
renvoyée montre l'état final.

## Critères d'acceptation (village fini)

1. On marche partout dehors sans se coincer. On entre dans les 5 intérieurs et on en ressort. On parle aux
   habitants.
2. La finition est du niveau de l'essai 3 et de la cascade, jugée par Rodolphe.
3. L'heure et la météo se changent sans erreur dans la console.
4. Le jeu est fluide sur le PC et ne défile pas, en paysage comme en portrait. L'iPad est mesuré dès le lot 0.
5. Non-régression : la carte du 14/12 garde la même empreinte (D5), et les autres biomes sont inchangés.

## Contraintes

- Aucun fichier de code au-delà de 600 lignes. `src/da/motifs.js` (598 lignes) ne grossit pas.
- Les scripts Python ne servent qu'à fabriquer les images. Le jeu reste une page autonome : l'assemblage y
  intègre les PNG.
- **Le village n'existe qu'en Pixel HD (32 points par case)** (Rodolphe, 17/12). Dans le village, les
  boutons Peinte, Rétro et Automne sont grisés.
- Le code neuf est nommé en anglais (D7). Il appelle le moteur avec ses noms actuels.
- Les noms et les répliques des habitants sont ceux du document. Ce qui est reformulé est signalé comme tel
  (comme dans l'essai isométrique).

## Façons de construire envisagées

- **A. De grandes images peintes par zone.** Écartée : déplacer une maison oblige à repeindre la zone, et il
  faut un nouveau chemin d'affichage.
- **B. Tout en pièces détachées, comme Rubis.** Écartée : le sol risque de faire « quadrillé ».
- **C. Les deux à la fois (retenue).** Le rendu des essais, et déplacer une maison ne demande qu'une ligne
  dans la carte.

## Mes choix, à vérifier par Rodolphe à la lecture

Ces choix répondent aux questions du relecteur. Je les ai tranchés moi-même, parce qu'aucun ne change ce que
Rodolphe verra.

- **La lumière reste peinte dans la couleur.** Chaque pièce garde l'éclairage d'après-midi venu d'en haut à
  gauche, avec ses rampes qui virent au violet et au jaune : c'est le rendu qu'il a approuvé. Le relief ne
  sert qu'à faire varier autour de cette base :
  - le soleil qui tourne avec l'heure ;
  - les lampes la nuit ;
  - la météo.

  Ainsi, rien n'est éclairé deux fois. Une pièce sans relief garde exactement la lumière plate (D11).
- **Les pièces du village s'ajoutent à la planche commune** comme de nouveaux emplacements. On ne remplace
  pas toute la planche : `remplacerPlanche` la remplacerait pour tous les biomes.
- **Le budget se fixe après la mesure du lot 2**, jamais avant (règle de Rodolphe). Cette mesure dira aussi si
  on garde le rythme ou si l'on simplifie.
- **Les maisons sortent d'un générateur de maisons flamandes** assemblé par modules : murs, pignons,
  fenêtres, volets, toits, jardinières. Chaque maison reçoit en plus ses détails propres. On obtient
  11 maisons différentes sans 11 dessins de zéro, et l'outil resservira aux villages suivants.
- **Quinquin et les habitants sont redessinés au niveau des essais**, au lot 5 : quatre directions, la marche
  animée. Le nouveau Quinquin remplace l'ancien dans tous les biomes, car le bac à sable n'a pas besoin de
  deux héros.
- **Les habitants sur le seuil des maisons fermées disent des répliques provisoires**, marquées « provisoire »
  dans le code. Elles seront remplacées quand le scénario les écrira. On n'invente rien qui se fasse passer
  pour le document.
- **Le plan de l'essai isométrique est converti une seule fois** en grille de cases. Ensuite, la grille est
  la seule source, et le bac à sable ne lit rien dans les essais (D10).

## Laissé à mon jugement

- l'ordre de travail à l'intérieur d'un lot ;
- le détail des palettes ;
- le découpage des scripts ;
- la façon de semer les détails ;
- le dessin des intérieurs.

## Ce qui attend en route

- **La carte de départ.** `src/biomes/opal_coast.js` (le squelette de la vitrine) n'est pas encore dans
  `src/ordre.json`, et `foret.js` n'est plus le biome de départ. Sans correction, la prochaine page assemblée
  n'aurait aucune carte de départ. Le lot 1 règle ce point en premier.
- **Les pontons verticaux.** Le moteur ne pose aujourd'hui que des pontons horizontaux : il faudra les deux
  sens.
- **La lumière en relief (D11)** ne s'applique qu'à ce qui porte un relief. Ce qui n'en a pas garde la lumière
  plate d'aujourd'hui.

## Hors du périmètre

- l'intérieur des maisons de comblement et des grottes ;
- les 16 autres biomes ;
- la pêche ;
- le renommage en anglais (D7).
