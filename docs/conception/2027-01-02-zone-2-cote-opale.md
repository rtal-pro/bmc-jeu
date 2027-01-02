# La Côte d'Opale, zone 2 du jeu : recherche, fiche et esquisse

*02/01/2027. Étapes 1 et 2 de la marche à suivre (`2026-12-29-nouveau-niveau.md`, D74), avec une esquisse pour préparer l'étape 3. À valider.*

## Ce que l'utilisateur a choisi

| Sujet | Choix |
|---|---|
| Le village de décembre (62 × 58 cases) | Garder ses dessins, refaire entièrement le plan |
| Le vrai lieu | Les deux caps : Blanc-Nez pour la craie, Gris-Nez pour le phare, un village de pêcheurs entre les deux |
| La taille | Comme le marais, environ 200 × 200 cases |
| L'orientation (troisième esquisse) | La mer au nord-ouest, l'entrée par le sud, la sortie vers l'est |

## Ce que dit déjà l'histoire

Relevé dans `src/biomes/opal_coast.js`, qui cite le document de l'histoire (zone 02) :

- les eaux sont montées, et les familles se sont installées sur les hauteurs, autour des deux caps ; la mer a englouti les premières maisons ;
- les bestioles marines refusent de plonger : elles ont peur de quelque chose, au large ;
- une algue luminescente pousse au fond des grottes ; le vieux gardien parle d'un mécanisme caché dans l'une d'elles ;
- le mécanicien prête sa clé à molette contre un duel ; les lieux sont le marché, l'atelier, le refuge, le phare et la plage.

## Recherche : le vrai lieu

| Fait | Ce que ça décide | Source |
|---|---|---|
| Le Blanc-Nez culmine à 134 m ; c'est une crête de craie coupée net par la mer, pas une pointe | Une longue muraille blanche, le point le plus haut de la carte | [1], [2] |
| Un obélisque, à la mémoire de la Dover Patrol, se dresse au sommet | Le repère du cap blanc | [1], [2] |
| Le cran d'Escalles mène à la plage, au pied de la craie | Un vallon qui coupe la falaise et descend au sable | [2] |
| Le Gris-Nez fait environ 45 m, en grès et argiles de 150 millions d'années | Une deuxième falaise, grise et trois fois plus basse | [3], [4] |
| Son phare est une tour ronde, en service depuis 1957 | La place du vieux phare, côté gris | [3] |
| Entre les deux, la baie de Wissant et ses dunes d'Amont, d'Aval et du Châtelet | Une grande plage au centre, des dunes de chaque côté | [5], [6] |
| Le flobart se lance depuis la plage et se remonte sur le sable | Pas de port : des bateaux tirés sur la plage, sous le village | [7], [8] |
| La maison de pêcheur : petite, parallèle à la rue, en tuiles, volets peints de couleurs vives | Les 11 maisons déjà dessinées conviennent | [9], [10] |
| Fulmars, mouettes tridactyles et goélands argentés nichent au Blanc-Nez | Des oiseaux sur la craie | [11] |
| Phoques gris et veaux marins fréquentent le Gris-Nez | Un coin de rochers qui leur est réservé | [11] |
| La criste marine pousse au Gris-Nez | Une plante à dessiner | [12] |

**Pas confirmé par une source pour ce lieu** : l'oyat, l'argousier, l'armérie et le chou sauvage (les deux premiers sont déjà dessinés). À vérifier avant l'étape 6.
**Pas lu en entier** : les sources viennent de résultats de recherche, pas d'une lecture complète de chaque document.

## Fiche de la zone

Type : **littoral**, avec un peu de campagne au nord. Rien à sauter.

| Étape | Ce qu'on fait | Déjà dessiné |
|---|---|---|
| 3. Plan | 200 × 200, jouable en blocs gris | rien : l'ancien plan est abandonné |
| 4. Sols | pelouse rase de falaise, galets, champs, flaques en plus | herbe, sable, chemin, pavé |
| 5. Eau | mer claire puis large ; les maisons englouties se voient sous l'eau | la mer et son écume |
| 6. Végétation | criste marine et plantes confirmées, haies | oyat, argousier, fleurs, arbres |
| 7. Grand ouvrage | **les deux falaises** : la craie sur 16 rangées au plus haut, la grise en bordure basse | craie, 2 rangées de haut seulement |
| 8. Bâtiments, intérieurs | quelques fermes | 11 bâtiments, 5 intérieurs |
| 9. Repères | obélisque, grottes, épave | phare, entrées de grotte |
| 10. Objets, petite faune | flobarts, filets, casiers ; oiseaux, phoques | étals, barques, réverbères, phoque |
| 11. Habitants | horaires, comme au marais | ceux du document, avec leurs répliques |
| 12. Lumière et vie | faisceau du phare, algue qui luit, vagues | à faire |
| 13 et 14. Bestioles, pêche, quêtes | la personne qui en a la charge (D74) | 13 bestioles en image fixe, dit la marche à suivre |

## L'esquisse

![Esquisse](2027-01-02-cote-opale-esquisse.png)

Dessinée par un script jetable ; ses positions sont une proposition, à juger en marchant à l'étape 3. Environ 20 % de mer, 50 % d'herbe, de prés et de
champs, 9 % de bois, 6 % de plage, 2 % de falaises, 1 % de dunes.

- **C'est l'orientation du vrai lieu** : la mer au nord-ouest, le Blanc-Nez au nord, le Gris-Nez au sud-ouest.
- **On arrive du marais par le sud** : l'entrée du village ouvre sur une grand-rue pavée qui monte à la place. **On repart par l'est**, vers Gravelines.
- **Le Blanc-Nez est une avancée** (proposé par Claude) : la vue ne montre que les parois tournées vers le bas de l'écran. Son flanc sud, au-dessus de la
  plage, montre donc toute la craie et les grottes ; son côté mer n'est qu'un liseré blanc. Le vrai cap n'avance pas dans la mer.
- **Le Gris-Nez** ne montre qu'un liseré gris : c'est le phare et les rochers qui le font reconnaître.
- **Trois descentes vers la plage** : le cran, le grand escalier, le sentier du sud. On fait des boucles, sans demi-tour.
- **Proposé par Claude** : les fermes, les champs, l'épave, les maisons englouties visibles sous l'eau, et la place des grottes sous la craie.

## Les jalons

Choix de l'utilisateur (02/01/2027) : la carte se fait par jalons, comme Rodolphe l'a fait pour le marais (« Les lots et leurs réceptions »,
`2026-12-18-marais-audomarois.md`). Un jalon ne commence que lorsque le précédent a reçu un oui. Le découpage et son contenu sont proposés par Claude.

| Jalon | Contenu | Ce que l'utilisateur valide |
|---|---|---|
| 0 | **L'esquisse** vue de haut : entrée au sud, sortie à l'est, mer au nord-ouest. | **Reçu le 02/01/2027.** |
| 1 | **Le plan jouable**, habillé avec les dessins du premier village. Un panneau annonce ce qui n'a pas encore de dessin. | **Reçu le 02/01/2027.** |
| 2 | **Les sols** : un coin témoin, du cran aux champs (pelouse rase, craie à nu, galets, sable mouillé, labour, chaume), puis toute la carte. | Le témoin puis l'ensemble, **reçus le 02/01/2027.** |
| 2 bis | **Le refuge** (demandé par l'utilisateur le 02/01/2027) : sur la place, ouvert, avec sa responsable. Ses soins restent à décider. | Une visite. |
| 3 | **La mer** : un bout de rivage témoin, puis l'eau claire, le large et les maisons englouties vues sous l'eau. | Deux fois. Le témoin, entre les deux pontons, **reçu le 02/01/2027** ; puis l'ensemble. |
| 4 | **La végétation** : dunes, pelouse rase, haies, bois. | Le dessin, la densité. |
| 5 | **Les deux falaises**, le grand ouvrage de la zone : un pan de craie témoin, puis le Blanc-Nez, le Gris-Nez, le cran et le grand escalier. | Deux fois. |
| 6 | **Les bâtiments** : ceux du village gardés, leurs portes et leurs intérieurs, les fermes en plus. | Une visite. |
| 7 | **Les repères** : phare, obélisque, grottes, épave. | Les repères, vus dans le jeu. |
| 8 | **Le foisonnement** : flobarts, filets, étals, oiseaux, phoques ; puis « pas d'écran vide ». | Il cherche un coin vide. |
| 9 | **Les habitants** : ceux du document, leurs horaires, leurs répliques. | Les personnages et leur parler. |
| 10 | **La nuit et la vie** : le faisceau du phare, l'algue qui luit, les vagues. | Des captures de jour et de nuit. |

Les bestioles, la pêche et les quêtes viennent ensuite de la personne qui en a la charge (D74).

## Ce qui peut coincer

- **Les falaises tournées vers la mer** n'ont pas encore de dessin : ni la bordure vue de dessus, ni l'écume et la plage au nord-ouest n'ont été essayées.
- **La hauteur des falaises** : le dessin actuel couvre 2 rangées. Une muraille de 16 demande un dessin neuf ; on commencera par un morceau témoin.
- **Le générateur de cartes** ne connaît que le marais ; D75 prévoit de lui apprendre à choisir la carte à la deuxième zone, donc maintenant.
- **Passer du marais à la côte** : le jeu ne charge qu'une zone à la fois (D75). À décider avant l'essai final.
- **Le poids de la page** : elle fait déjà plus de 100 Mo.

## Sources

1. [Cap Blanc-Nez, Wikipedia](https://en.wikipedia.org/wiki/Cap_Blanc-Nez)
2. [Le Cap Blanc-Nez et les hauts de Sangatte, Visorando](https://www.visorando.com/randonnee-le-cap-blanc-nez-et-les-hauts-de-sangatt/)
3. [Cap Gris-Nez](https://franco.wiki/fr/Cap_Gris-Nez.html)
4. [Carte géotouristique, Parc des Caps et Marais d'Opale](https://www.parc-opale.fr/bibliotheque/Carte%20géotouristique%20version%20française%20VF.pdf)
5. [Baie de Wissant, Visorando](https://www.visorando.com/randonnee-baie-de-wissant/)
6. [Plage de la dune d'Amont, plages.tv](https://www.plages.tv/detail/plage-de-la-dune-d-amont-wissant-62179a)
7. [Les flobarts de la Côte d'Opale, ActuNautique](https://www.actunautique.com/2026/06/les-flobarts-de-la-cote-d-opale-l-ame-maritime-de-wissant-et-d-audresselles.html)
8. [Flobart, Techno-Science](https://www.techno-science.net/fr/definitions/flobart)
9. [Construire et rénover dans les 2 Caps, CAUE](https://proreno.fr/storage/media/shares/pdf/00497/040_Construire_renover_2_Caps_Pas-de-Calais.pdf)
10. [Apprécier l'architecture traditionnelle, Parc](https://www.parc-opale.fr/bibliotheque/apprecier%20l'architecture%20traditionnelle%20-%20octobre%202018.pdf)
11. [Récifs Gris-Nez Blanc-Nez, réseau Natura 2000](https://reseau-manchemerdunord.n2000.fr/les-sites/recifs-gris-nez-blanc-nez-zsc-cap-gris-nez-zps/habitats-et-especes-recifs-gris-nez-blanc)
12. [Criste marine, INPN](https://inpn.mnhn.fr/zone/znieff/espece/93190?lg=en)
