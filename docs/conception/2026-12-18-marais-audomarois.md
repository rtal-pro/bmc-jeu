# Le marais audomarois, zone 1 du jeu : conception

*18/12/2026. Source pour l'histoire : `projet-l/BMC_Histoire_01_V05.docx` (introduction, missions 01 à 04, « Carte
des marais / V2 »). Recherche botanique et faune : `projet-l/recherche/2026-12-17-vegetaux-faune-marais-audomarois.md`.*

## Pourquoi

Le jeu commence ici. Quinquin se réveille dans sa chambre, et les quatre missions de départ partent de sa maison :
- Flotte, au ponton de pêche ;
- Gadoue, à la vieille mare ;
- Verdure, sur l'îlot fleuri ;
- Bourrasque, au grand arbre.

Rodolphe veut une carte du marais :
- **jouable** : on s'y déplace case par case, et les déplacements en diagonale sont pénibles ; il faut donc de la
  place pour circuler et « de beaux cheminements » ;
- **jolie** : des pontons et des contours travaillés, des marais « bien fournis » ;
- **riche** : au moins 20 végétaux typiques des marais du Nord, une faune vivante, des potagers, des coins
  atypiques aux extrémités de la carte.

Elle est la pièce de référence de tous les marais du jeu, comme le village Côte d'Opale l'est pour les villages.

## Ce qui est décidé

| Sujet | Décision | Source |
|---|---|---|
| Taille | **200 × 200 cases**, soit 11 fois le village Côte d'Opale (62 × 58). | Rodolphe, 18/12 (« c'est très bien ») |
| Eau | **Le marécage domine** : environ 35 % d'eau (mares, étangs, canaux), 20 % d'herbes de marais (roselières, touffes qui sortent de l'eau), 20 % de prairie. | Rodolphe, 18/12 : 28 % (« plus de zone d'eau, c'est quand même des marécages »), puis 42 % (« un petit peu trop d'eau ») |
| Mini-carte | **Une mini-carte en bas à droite** de l'écran, pour savoir où l'on est. | Rodolphe, 18/12 |
| Thème | Les marais audomarois. Les « marées » de la dictée sont des marais, et leurs mares. | Rodolphe, 17/12 (« M-A-R-A-I-X ») |
| Modèle | L'image « Carte des marais / V2 » donne l'ambiance et la disposition. On n'en recopie jamais le dessin. | Rodolphe, 17/12 ; D10 |
| Centre | Un village au centre, avec une place au joli pavage et une **grande fontaine** travaillée pour l'eau (un puits seulement en repli). | Rodolphe, 17/12 |
| Bâtiments | **8 bâtiments** autour de la place, chacun reconnaissable de loin : mairie, épicerie, refuge, atelier, estaminet, maison de Quinquin, maison du Minot, maison d'habitant. | Rodolphe, 18/12 (« on peut tous les ajouter… identifiables visuellement ») |
| Lieux | Trois directions partent de la place, comme sur la carte V2 : sud-ouest, le ponton de pêche de Flotte ; sud-est, le chemin qui se divise vers la mare de Gadoue et l'îlot fleuri de Verdure ; nord, les passerelles jusqu'au grand arbre de Bourrasque. | Document ; Rodolphe, 17/12 |
| Faune | **Décor vivant** : des animaux réels qui bougent sur place et qu'on n'attrape pas. Les bestioles du jeu viendront plus tard. | Rodolphe, 18/12 |
| Départ | Le jeu démarre **dans le marais**, devant la maison de Quinquin. Pendant le développement, l'Atelier mène aussi à la Côte d'Opale. | Rodolphe, 18/12 |
| Sols neufs | Une eau de marais : des mares, des canaux qui coulent, des teintes de marais. **Un jeu de tuiles de gadoue**, « objet d'un grand effort ». Le pavage de la place. | Rodolphe, 17/12 et 18/12 |
| Potagers | Des potagers sur îlots, dans l'esprit des carottes des étals de la Côte d'Opale (`art/pieces/market.py`). | Rodolphe, 17/12 |
| Catalogue | Un catalogue « Marais » dans l'Atelier, comme celui de la Côte d'Opale (D18). | Rodolphe, 17/12 |
| Chemins | **Des chemins de terre sinueux** entre les mares, sur des digues, et de **grands pontons**. **Toute la carte s'explore** : rien de ce qui a l'air praticable n'est hors d'atteinte. | Rodolphe, 18/12 (« les chemins… super droits, ça n'a pas beaucoup d'intérêt » ; « le but, c'est de pouvoir l'explorer ») |
| Constructions et objets | **Des petites constructions rustiques** dans les lieux : cabanes en bois, petits moulins. **Un gros travail sur les objets** posés, qui font le foisonnement de la vie sur la carte. | Rodolphe, 18/12 (« des petites cabanes en bois, des petits moulins, des petites choses rustiques ») |
| Remparts | **Une ville fortifiée** : avant les maisons, un gros travail sur de très belles tuiles de remparts autour de la ville, avec **de jolies entrées et de jolies sorties**. **Tout l'intérieur est pavé**, avec la même minutie. Une enceinte qui ne fait pas « trop carré » : un contour en redans. | Rodolphe, 18/12 (« faire de très belles tiles remparts autour de la ville… l'intérieur doit être pavé avec tout autant de minutie » ; « un petit peu trop carré, non ? ») |
| Pontons et ponts | **Beaucoup de pontons**, grands et petits, et **de très jolis ponts**. | Rodolphe, 18/12 (« tu as enlevé presque tous les pontons… il faut en rajouter et faire aussi de très jolis ponts ») |
| Bâtiments animés | **Les bâtiments bougent un peu** : fumée, lumières, enseignes, ailes des moulins (voir « Les bâtiments animés »). | Rodolphe, 18/12 (« que les bâtiments soient un petit peu animés ») |
| Variété des sols | **De l'ordre de 20 surfaces planes différentes**, et beaucoup de carreaux pleins par surface, plus que la Côte d'Opale, parce que la carte est grande. Mes chiffres : 20 sols et 8 eaux ; au moins 16 carreaux pleins par sol, 32 pour les cinq plus vus (tableau de « La variété des surfaces planes »). | Rodolphe, 18/12 (« au moins 10 variantes de sol… et même plus » ; puis « j'en voulais plus. De l'ordre de 20 ») |
| L'eau | **Des mares magnifiques** : l'écoulement des eaux, ce qu'on trouve dans l'eau, la vie au bord des mares, les reflets, les ondulations (voir « L'eau, le cœur du marais »). | Rodolphe, 18/12 (« le travail de l'écoulement des eaux… la vie au bord des mares, les reflets, les ondulations, tout le travail des mares et le fait qu'elles soient magnifiques ») |
| Méthode | **Le plan de masse et un générateur** (détail plus bas). | Rodolphe, 18/12 (« on part sur le plan de masse ») |
| Ordre | Les surfaces d'abord : l'eau, la gadoue, les berges, les chemins et le pavage. | Rodolphe, 17/12 |
| Couleurs | **Vivide et chatoyant** : le vert domine, avec des touches de couleur pure partout ; ce qui brille et change avec la lumière (eau, feuilles, ailes, plumes). | Rodolphe, 18/12 |
| Faune et flore | Les deux, autant l'une que l'autre. | Rodolphe, 18/12 (« j'avais dit la faune et la flore ») |

## Ce que contient la carte

L'esquisse du plan de masse : `docs/conception/2026-12-18-marais-esquisse.png` (dessinée par un script jetable, une
case = 5 points). Ses positions sont une proposition, que le lot 1 rend jouable pour que Rodolphe la juge en
marchant ; le plan de masse du lot 1 la recopie à la main, il ne la lit pas.

- **La ville fortifiée**, au centre de la carte, entourée de ses fossés en eau :
  - **l'enceinte**, d'environ 70 × 50 cases, en **redans** : trois rectangles emboîtés et décalés dessinent un
    contour qui s'arrondit par marches. Les murs restent droits, 2 cases d'épaisseur (le héros marche en
    4 directions, un mur en biais serait un escalier) ; ils sortent de l'eau des fossés. Une tour ronde à chaque
    angle saillant, douze en tout, plus grosses aux quatre angles extrêmes ;
  - **quatre portes**, chacune entre deux tours et devant son pont sur le fossé : à l'ouest la porte de la Côte
    (la route de la côte), au nord la porte d'eau (le grand ponton vers l'arbre de Bourrasque, sur le canal), à
    l'est la porte des potagers, au sud la porte du Marais, d'où les chemins des trois lieux partent en fourche
    passé le pont ;
  - **tout l'intérieur pavé** : les rues, les ruelles, la place ;
  - **la place**, d'environ 24 × 18 cases ;
  - **la fontaine** au milieu, un bassin d'environ 8 cases de diamètre : vasque, jets, débordement, rides ;
  - **les 8 bâtiments** autour de la place. Comme à la Côte d'Opale, la vue de trois quarts ne montre que les
    façades sud : toutes les portes s'ouvrent au sud. Les bâtiments du nord donnent sur la place ; ceux de l'ouest et
    de l'est présentent leur pignon à la place, et leur porte s'ouvre sur une ruelle qui y mène. Le sud de la place
    s'ouvre sur la rue de la porte du Marais.
- **Les trois lieux des missions**, à 30 à 50 cases de la place :
  - **sud-ouest** : un grand étang, un ponton en L et la barque du coin de pêche de Flotte ;
  - **sud-est** : une fourche, puis la **mare de Gadoue** (vieille mare envasée, vitrine du jeu de tuiles de
    gadoue) et l'**îlot fleuri de Verdure**, relié par une petite passerelle ;
  - **nord** : un **grand ponton** qui traverse le marais jusqu'à la butte du **grand arbre de Bourrasque**.
- **Les chemins de terre** : des digues de terre battue entre les mares, bordées d'une case d'herbe. Ils ondulent
  doucement et forment des **boucles** qui font le tour de la carte et repassent par le village : on ne revient
  jamais sur ses pas pour rien.
- **Les pontons** : dès qu'un chemin de terre doit traverser 5 cases d'eau ou plus, il devient un **grand
  ponton** de bois, droit d'une rive à l'autre et à angles vifs ; deux pontons séparés par moins de 6 cases de terre
  n'en font qu'un. La route de la côte passe ainsi sur deux grands pontons avant la porte de la Côte. S'y ajoutent
  **9 pontons de pêche** qui s'avancent de 6 à 9 cases sur l'eau libre et finissent sur une petite plate-forme.
  L'esquisse : 2,8 % de la carte en pontons et passerelles, contre 1,1 % la veille.
- **Les ponts** : 11 ponts franchissent les canaux et les fossés de la ville, dont les quatre ponts des portes.
- **Les îlots secrets** : chaque grand îlot de prairie qu'aucun chemin ne touche reçoit une petite passerelle et
  **une trouvaille** (cabane, ruche, nid, barque oubliée, banc face à l'étang). L'esquisse en relie 11. Les petites
  touffes d'herbe dans l'eau restent dans l'eau : ce sont des roselières.
- **Les petites constructions rustiques** : cabanes, abris et petits moulins dans les lieux, aux potagers, au bord
  des canaux. L'esquisse en pose 14. Leurs formes viennent de la recherche (`projet-l/recherche/2026-12-18-constructions-objets-marais-audomarois.md`) ;
  [lu] veut dire qu'une source le montre, le reste est ma proposition :
  - 3 moulins de pompage, ceux du marais, qui vidaient l'eau des casiers : deux moulins de bois à vis d'Archimède,
    sur des digues, comme le moulin de l'Aile (tour de planches brunes à pans, effilée, 4 ailes à lattis blanc,
    perche de queue, pieux autour, la vis qui monte l'eau au pied) [lu] ; un plus ancien à roue à palettes [lu].
    Une tour de moulin sans ailes, ronde, enduite et tachée de lichens jaunes (le Zuidbrouck) [lu], devient la
    trouvaille d'un îlot secret ;
  - aux potagers, des abris de parcelle : la moitié en brique (un cube de brique rouge-orangé, toit de pannes
    rouges, cheminée, porte verte, au ras du fossé [lu]), l'autre moitié en planches à clins, comme les granges du
    marais [lu] ;
  - l'observatoire de la roselière : une cabane de planches grises au toit d'une seule pente très débordant, avec
    ses trappes, au bout d'un platelage [lu] ;
  - la grange de bois peinte en rouge sombre, aux tuiles orange [lu] ; la maison basse en torchis blanc sur
    soubassement noir, sa grange accolée, son quai, son petit escalier vers l'eau et son noyer [lu] ;
  - la cabane du pêcheur sur pilotis au bout du ponton de Flotte, la cabane du garde sous la héronnière, la hutte
    de chasse et ses canards appelants : propositions (la forme d'une hutte n'est décrite par aucune source lue) ;
  - la plateforme à cigogne sur son poteau, dans un pré [lu].
- **Les canaux**, comme les watergangs de l'Audomarois :
  - un grand canal qui coule d'ouest en est au nord du village, et un autre du nord au sud à l'est ;
  - des fossés autour des îlots ;
  - un pont partout où un chemin les croise.
- **Les potagers** : 4 à 6 îlots maraîchers, avec leurs planches et leurs rangs (choux-fleurs, carottes,
  poireaux, chicons ; la liste vient de la recherche). Une barque est amarrée à quelques-uns.
- **Les quatre coins** (proposition, que Rodolphe peut changer) :
  - nord-ouest, la roselière et son observatoire sur pilotis ;
  - nord-est, la héronnière dans un bois de saules ;
  - sud-ouest, l'épave d'une barque sous les nénuphars ;
  - sud-est, le vieux lavoir et sa source claire, qui montre l'eau limpide à côté de l'eau du marais.
- **Le pourtour** : une ceinture dense de roseaux, de saules et d'aulnes, pour que la carte ne finisse pas sur
  un mur.
- **Le marécage entre tout cela** : l'eau occupe environ 35 % de la carte, les herbes de marais 20 % et la prairie
  20 %. L'esquisse du 18/12 en est à 34 % d'eau, 19 % de roselières et 17 % de
  prairie ; ses flèches blanches donnent le sens du courant dans les canaux.
- **La sortie vers la côte**, au bord ouest. Elle mènera plus tard à la Côte d'Opale.

## La méthode : le plan de masse et le générateur

C'est comme l'architecte qui dessine le plan de masse et laisse le métreur détailler.

1. **Le plan de masse**, écrit à la main, est la seule source de la carte. Il contient :
   - une grille grossière de 50 × 50 lettres, chacune pour un carré de 4 × 4 cases : eau libre, canal, roselière,
     prairie humide, terre ferme, potager, bois, village ;
   - les tracés : les chemins de terre par leurs points de passage, que le générateur fait onduler ; les pontons,
     les passerelles et les ponts à la case près, en segments droits ;
   - les objets posés à la main : les bâtiments, les portes, la fontaine, le grand arbre, le départ et les décors des
     coins.
2. **Le générateur** en tire la carte fine de 200 × 200 cases.
   - Il découpe les bords en formes naturelles (bruit déterministe), donc jamais en escaliers de 4 cases.
   - Il étage la végétation selon la distance à l'eau : nénuphars au large, roseaux et massettes au bord, laîches
     et iris sur la berge, prairie et saules plus loin.
   - Il garde les chemins dégagés.
   - Il relie chaque grand îlot par une passerelle et en fait un îlot secret ; il rend à l'eau les touffes isolées.
   - Il sème les objets selon les règles de densité (voir « Les objets et le foisonnement »).
   - Il est déterministe : le même plan donne toujours la même carte.
3. **Une retouche** se fait toujours dans le plan, jamais dans la carte fine, puis on relance. La carte fine porte en
   tête « générée, ne pas modifier », et un test vérifie qu'elle correspond au plan.
4. **Une image du plan**, avec ses zones en couleur et ses repères, sort à chaque génération. Elle s'envoie sur
   l'iPad en quelques secondes, sans lancer le jeu.

**Où ça vit (mon choix).**
- Le plan et le générateur sont en Python, à côté de la fabrique des pièces. Ils réutilisent ses outils de bruit
  et ses tests.
- L'assemblage lance le générateur et intègre la carte à la page en bloc de données, comme le catalogue (D18).
- Le fichier du biome dans `src/biomes/` ne garde que les réglages : nom, eau, fond, pourtour.
- Ce choix sera écrit en D19 dans `.claude/DECISIONS.md`.

## Les règles qui gardent la carte jouable

Un contrôle automatique les vérifie à chaque génération :

1. **Tout est atteignable à pied** depuis le départ : les 8 portes, les 3 lieux des missions, les 4 coins, chaque
   potager, chaque construction, chaque îlot secret, chaque porte de la ville et la sortie ouest, et plus
   généralement **100 % des cases
   praticables**. Le calcul de chemin du moteur (`src/core/chemin.js`) sert à le prouver. L'esquisse du 18/12
   passe de 86 % (avant les passerelles des îlots) à 100 %.
2. **Les grands chemins font 2 cases de large** : de la place vers les trois lieux, puis vers les coins. Les petits
   en font une.
3. **Sinueux, mais jamais en escalier.** Le héros marche en 4 directions : un chemin à 45° serait un escalier.
   Un chemin de terre part donc à l'horizontale ou à la verticale, ondule doucement et arrondit ses virages. Sa
   pente reste sous 30° sur au moins 95 % de sa longueur (l'esquisse : 96,7 %). Les pontons ne suivent pas l'ondulation : ils vont droit,
   à angles vifs. Les carreaux à coins arrondissent les virages à l'œil.
4. **Pas de détour absurde** : le trajet à pied de la place jusqu'à chaque lieu ne dépasse pas 1,6 fois la
   distance à vol d'oiseau.
5. **Rien ne bloque un chemin.** Ce qui est haut (arbres, roseaux, massettes) ne pousse jamais sur un chemin. Les
   herbes basses et les herbes hautes se traversent : elles ploient au passage, comme à la Côte d'Opale.
6. **L'eau est en contrebas** de la berge (eau à l'étage 1, terre à l'étage 3). On pêche donc depuis les berges et
   les pontons sans règle nouvelle.

## La mini-carte

Elle est en bas à droite de l'écran, toujours visible dehors.
- **Ce qu'elle montre** : toute la carte en petit, avec ses couleurs (eau, herbes, chemins, village), le héros en point
  qui clignote et les lieux importants en repères.
- **D'où viennent ses couleurs** : elle les tire des carreaux de la carte. Elle marche donc pour toute carte, Côte
  d'Opale comprise, sans rien nommer.
- **Ce qui est mon choix** : sa taille, environ 160 points de côté. On la touche pour l'agrandir en plein écran, et on
  la touche encore pour la refermer.

## Les nouveaux jeux de tuiles

Tous suivent la charte (`art/charte.md`) : 32 points par case, lumière du nord-ouest, contours colorés, au moins 60
couleurs par élément, relief pour la lumière (D11).

- **L'eau du marais** : huit eaux et tout leur travail, dans « L'eau, le cœur du marais ».
- **La gadoue.** Le jeu de tuiles le plus soigné du lot :
  - une boue mouillée qui brille sous la lumière ;
  - des bords qui sèchent et craquellent en plaques ;
  - des flaques qui reflètent le ciel ;
  - des traces de pas et de pattes ;
  - des bulles qui montent et crèvent (décor animé) ;
  - des chaumes de roseaux plantés dans la vase.
  
  Elle sert aussi de berge entre l'eau et l'herbe.
- **Les berges** : le passage eau → vase → herbe, avec des racines et des pierres par endroits.
- **L'herbe de prairie humide** et **le chemin de terre du marais**, plus sombres et plus verts que ceux de la
  côte.
- **Le pavage de la ville**, aussi soigné que la gadoue. Saint-Omer remet ses rues anciennes en pavés depuis 2014
  [lu] :
  - les rues : des pavés gris-beige à reflets bleutés ou rouille, en rangs en travers de la rue ; le long d'un côté,
    un caniveau de deux ou trois files de pavés posés dans le sens de la rue, un peu en creux ; le trottoir du même
    pavé, presque à niveau [lu, photo]. Le grès est probable, pas prouvé ;
  - les cours et les quais : de gros pavés irréguliers [lu, photo] ; les quais et les seuils : des dalles de pierre ;
  - la place : des pavés en éventail, bordés de bandes de briques ; autour de la fontaine, une rosace d'une seule
    pièce (propositions) ;
  - les ruelles : des briques posées en épi (proposition) ;
  - les détails : seuils de pierre devant les portes, bornes, grilles, pavés usés devant l'estaminet, herbe dans les
    joints près des murs, mousse à l'ombre ;
  - les raccords : rue → place, rue → ruelle, rue → pied de mur, chacun avec ses carreaux de bord.
- **Les remparts**, le grand chantier d'avant les maisons (lot 5). Ce que montrent les villes voisines [lu] :
  Saint-Omer avait 70 tours, des créneaux, 8 portes et des fossés inondés ; à Bergues, les murs sont parés de
  brique, les angles sont de pierre ; à Gravelines, les murs plongent droit dans l'eau.
  - **Les matières** : des courtines (les murs droits) en brique jaune-beige, des chaînes d'angle et un cordon de
    pierre claire au ras de l'eau, des tours rondes en brique orangé-rose avec un cordon de briques en saillie et
    une petite porte cintrée [lu, photo].
  - **Ce qui pousse dessus** : du lierre en cascade, de la mousse dans les joints, de l'herbe sur la crête, des
    roseaux au pied [lu, photo]. Pour la couleur, je propose aussi les plantes des vieux murs du même réseau de
    villes : giroflée des murailles (jaune-orangé), cymbalaire (mauve), pariétaire, scolopendre à l'ombre (non
    vérifiées sur nos quatre villes).
  - **Trois familles de carreaux**, à cause de la vue de trois quarts : la face d'un mur vue de face (le mur sud vu
    du dehors, le mur nord vu de la ville), haute, avec ses rangs de briques, son cordon de pierre et son pied qui
    se reflète dans l'eau ; le dessus des murs est et ouest, avec le chemin de ronde ; les tours. La falaise de
    craie de la Côte d'Opale fait déjà dessiner à ses carreaux leur face, leur pied et leur ombre : les remparts
    réutilisent cette mécanique.
  - **Au moins 16 carreaux pour chaque face droite**, et des détails semés : lierre, mousse, coulures, briques plus
    claires des réparations, fentes de tir, anneaux d'amarrage, fleurs dans les joints.
  - **Le chemin de ronde** : planté d'arbres, derrière un parapet de brique couronné de pierre, comme à Bergues
    [lu, photo].
  - **Quatre portes toutes différentes**, chacune dessinée d'une pièce, chacune d'après une vraie porte :
    - la porte de la Côte, la plus grande : un bloc de pierre claire, un fronton triangulaire, des armoiries sur un
      arc en plein cintre, un pont-levis, un pont sur le fossé, la chaussée pavée qui passe dessous (la porte de
      Cassel, à Bergues) [lu, photo] ;
    - la porte d'eau, au nord : un pavillon de maçonnerie claire à cheval sur l'eau, une arche basse au ras de
      l'eau, un fronton à horloge, un lanternon à cloche, un jacquemart qui frappe les heures, une passerelle qui se
      lève (la porte d'eau Mathurin, à Saint-Omer) [lu, photo] ;
    - la porte des potagers, à l'est : un mur de brique jaune-ocre, un gros pilier de pierre coiffé d'une boule, un
      pont à arches basses (la Porte aux Boules, à Gravelines) [lu, photo] ;
    - la porte du Marais, au sud : une porte de brique entre deux tours rondes, à côté d'une écluse à portes de bois
      sous un pont de pierre en arc (Bergues) [lu, photo].
    Le héros passe sous l'arche : le haut de la porte se dessine par-dessus lui.
- **Les ponts**, chacun dessiné d'une pièce, aussi soignés que les portes. La vue de trois quarts en fait deux
  familles : le pont qui franchit une eau couchée d'est en ouest montre son arche et son reflet ; celui qui franchit
  une eau qui descend du nord au sud montre son tablier et son garde-corps de profil. Quatre modèles au moins, tous
  attestés [lu] :
  - les ponts des quatre portes (ci-dessus) ;
  - le pont-levis à balancier : un tablier de chêne qui bascule, une poutre-balancier sur un portique de bois en A,
    assez haut pour laisser passer une barque ; la réserve du Romelaëre en a 3 sur 8 ponts [lu] ;
  - le petit pont de pierre en arc, comme au quai des Salines [lu, photo] ;
  - la passerelle de planches à garde-corps de perches brutes, sur les fossés [lu, photo].
  Et des détails pour que deux ponts ne se ressemblent jamais : mousse, fleurs, filet qui sèche, lanterne, barque
  amarrée.
- **Les pontons** : le platelage du marais, en chêne gris argenté, des planches posées avec un doigt de jour entre
  elles, une main courante de chaque côté [lu] ; des planches plus claires (réparées), des manquantes, des clous, des
  anneaux d'amarrage, des pieux qui dépassent ; des carreaux de bout, d'angle et de croisement, et les
  plates-formes des pontons de pêche.
- **Les ouvrages de l'eau** [lu] : le batardeau (un quai de pierre à rainures où l'on glisse des planches, les
  potrelles, pour couper l'eau), la vanne à volant, l'écluse à portes de bois, la borne-fontaine de fonte rouille,
  les berges en fascines (fagots de branches), le passage de prairie en pieux et planches, la barrière flamande ;
  et les barques à fond plat, l'escute et le bacôve, avec leur perche.

**La variété des surfaces planes** (Rodolphe, 18/12 : « au moins 10 variantes de sol… et même plus, comme c'est une
grande map, pour éviter l'ennui et la redondance »). Un carreau plein, c'est la case d'un sol loin de tout bord : celle
qu'on voit le plus. À la Côte d'Opale, le sable, le chemin et l'herbe en ont 16 chacun, le pavé 4 (compté dans
`art/piece_index.py`). Le marais fait plus :

| Sol | Carreaux pleins, au moins |
|---|---|
| Prairie humide | 32 |
| Prairie fleurie (populage, cardamine) | 16 |
| Prairie fauchée en juin, avec ses andains de foin | 16 |
| Pré pâturé (herbe rase, traces de sabots) | 16 |
| Chemin de terre du marais | 32 |
| Chemin herbeux à deux ornières | 16 |
| Gadoue mouillée | 32 |
| Gadoue sèche et craquelée | 16 |
| Berge (vase, racines, pierres) | 16 |
| Sol de roselière (vase verte et chaumes) | 16 |
| Sous-bois de saules (feuilles, mousse, racines) | 16 |
| Terre noire des potagers | 16 |
| Talus d'herbe des remparts | 16 |
| Pavés de grès des rues, avec leur caniveau | 32 |
| Pavés de la place | 16 |
| Briques en épi des ruelles | 16 |
| Gros pavés irréguliers des cours | 16 |
| Dalles de pierre des quais et des seuils | 16 |
| Planches des pontons | 32 |
| Terre battue du chemin de ronde | 16 |
| La rosace de la fontaine | une seule pièce, sans variante |

Soit **20 sols et 400 carreaux pleins**, contre 4 sols et 52 carreaux à la Côte d'Opale.

- **Les huit eaux** comptent aussi comme surfaces (détail dans « L'eau, le cœur du marais ») : le moteur les peint
  point par point, elles ne se répètent pas. Le marais a donc **28 surfaces planes**.
- **Jamais deux fois le même carreau côte à côte** : le moteur ne pose pas le même carreau plein sur deux cases
  voisines.
- **Des humeurs à grande échelle**, pour qu'un écran ne ressemble pas au suivant : chaque grande surface change
  d'allure par taches de 8 à 20 cases. La prairie est grasse, fleurie ou piétinée ; le chemin est sec, à ornières
  ou à flaques ; la gadoue est luisante, griffée de traces ou couverte de chaumes. Le générateur place les
  humeurs par un bruit doux.

## L'eau, le cœur du marais

Rodolphe, 18/12 : « le travail de l'écoulement des eaux, du travail de l'eau en général, des éléments qu'on va
retrouver dans l'eau, la vie au bord des mares, les reflets, les ondulations, tout le travail des mares et le fait
qu'elles soient magnifiques. » Le tiers de la carte est de l'eau : elle doit être aussi travaillée que le village.

**Ce que le moteur sait déjà faire** (lu dans `src/rendu/shaders.js`, `src/rendu/pose.js`, `src/app/main.js`) :
- l'eau coule, dans le sens et à la vitesse donnés case par case, sans jamais se déchirer ;
- l'eau vive bouillonne là où on lui donne du remous ;
- l'eau passe du clair près de la rive au sombre au milieu ; là où elle est claire et peu profonde, on voit le fond ;
- le soleil y trace des filets de lumière et des scintillements, plus forts au soleil rasant du soir ;
- l'écume colle à la rive, et une petite vague vient y mourir ;
- le héros, les habitants et les rambardes s'y reflètent, déformés par les vagues ; les ombres s'y posent ;
- des ronds s'ouvrent et des gouttes sautent quand on pêche.

**Les huit eaux** :

| Eau | Ce qui la distingue |
|---|---|
| Mare claire | calme, brun-vert, on voit le fond (vase, herbiers, pierres) ; un miroir quand il n'y a pas de vent |
| Étang profond | sombre, reflets nets du ciel et des saules |
| Canal qui coule | le courant, des filets de lumière qui filent, des remous derrière les piles et les pieux |
| Fossé (le watergang) | étroit, lent, vert, bordé de roseaux, des lentilles qui s'amassent |
| Eau à lentilles | une nappe vert acide qui s'ouvre au passage d'une barque ou d'un canard et se referme |
| Eau trouble de la gadoue | brune, des bulles qui montent et crèvent |
| Source du lavoir | très claire, un fond de galets, l'eau vive |
| Fossés de la ville | vert sombre, le reflet des remparts et du lierre, un cordon de pierre au ras de l'eau |

**L'écoulement** :
- L'eau du marais a un sens : elle entre au nord-ouest, traverse par les canaux et sort au sud-est (les flèches de
  l'esquisse). Les canaux et les fossés coulent, vite dans les passages étroits et sous les ponts, lentement dans
  les élargissements ; les mares et l'étang dorment.
- Les ouvrages règlent l'eau, comme dans le vrai marais [lu] : à chaque batardeau, chaque vanne, chaque écluse, une
  petite chute qui bouillonne ; l'eau des fossés de la ville tourne lentement autour des remparts.
- Ce qui flotte suit le courant : lentilles d'eau, feuilles de saule, brindilles, plumes. Il s'amasse contre les
  pieux, les souches et dans les anses.

**Ce qu'on trouve dans l'eau** :
- à la surface : nénuphars blancs et jaunes dont les feuilles se soulèvent au vent, lentilles d'eau, feuilles
  mortes, plumes, bulles de la gadoue, insectes patineurs qui font des ronds ;
- dessous, là où l'eau est claire : herbiers qui ondulent dans le courant, pierres, souches et racines de saules,
  vieux pieux, l'épave sous les nénuphars, ombres de brochets et d'anguilles, bancs de têtards ;
- plantés dans l'eau : roseaux, massettes, iris, et les pieux des pontons avec leur ligne d'eau verdie ;
- les objets des gens : escutes et bacôves amarrées qui tanguent, perches, nasses, filets, bouchons de pêche.

**La vie au bord des mares** :
- la grenouille qui plonge quand le héros approche (plouf, puis des ronds) ; la libellule qui se pose sur un roseau ;
  la poule d'eau suivie de ses petits ; le héron immobile qui frappe d'un coup ; le martin-pêcheur qui plonge ; le
  triton qui remonte respirer ; le poisson qui gobe un insecte ;
- la ligne mouillée : au bord de l'eau, la vase, les pierres et les pieux sont plus sombres, verdis d'algues ;
- les traces dans la vase : pattes d'oiseaux, et les pas du héros qui se remplissent d'eau ;
- chaque bord a ses carreaux : berge en pente douce, berge franche, fascines [lu], quai de pierre [lu], pied de
  rempart [lu], pilotis.

**Les reflets** :
- le ciel et ses nuages qui passent, dans les mares calmes ;
- les saules, les roseaux, les moulins, les remparts et les maisons du bord de l'eau, à l'envers, qui ondulent ;
- la nuit, les lanternes des portes et les fenêtres éclairées, en longues traînées qui tremblent ;
- un miroir net sur une mare sans vent, brisé sur le canal qui coule.

**Les ondulations et la lumière** :
- les risées : des plaques de rides qui courent avec le vent, le même vent qui couche les roseaux ;
- les ronds : le poisson qui gobe, la grenouille qui plonge, la goutte qui tombe d'une feuille ;
- les sillages : le canard, la poule d'eau, la barque ;
- les scintillements au soleil, le réseau de lumière qui danse au fond des eaux claires, la brume au ras de l'eau
  le matin.

**À ajouter au moteur**, au lot 3 : le reflet du ciel, des nuages, des arbres et des bâtiments (aujourd'hui, seuls
les personnages et les rambardes se reflètent) ; ce qui flotte et suit le courant ; les fonds visibles (herbiers,
pierres, souches) ; les risées ; la brume du matin ; les chutes des vannes.

**La règle « eau magnifique »** (ma proposition) : un écran qui montre de l'eau y montre aussi au moins un reflet,
une chose qui flotte et une chose qui bouge dans l'eau ou au bord. Jamais une grande eau unie et vide. Rodolphe juge
sur la zone témoin du lot 3.

## La faune et la flore

Source des faits (présence dans l'Audomarois, hauteurs, couleurs, mois) : `projet-l/recherche/2026-12-17-vegetaux-faune-marais-audomarois.md`.
Les rôles dans le jeu (sur l'eau, se traverse, bloque) sont des choix de conception.

**Les 20 végétaux**, du large vers la terre ferme :

| Zone | Végétal, couleur de juin, rôle |
|---|---|
| Sur l'eau | nénuphar blanc (fleur blanche au cœur jaune), nénuphar jaune, morène (nénuphar miniature des fossés), lentille d'eau (nappe vert acide, une eau à part entière) — tous sur l'eau |
| Au bord | roseau commun (mur vert de 1 à 4 cases, bloque), massette (cigare brun, bloque), iris des marais (jaune éclatant, bloque), rubanier dressé (bloque), sagittaire (feuille en flèche, sur l'eau), butome en ombelle (parasol rose, sur l'eau), laîche paniculée (mottes dans l'eau, bloque), jonc épars (se traverse) |
| Berges et prairies | populage (jaune d'or, se traverse), cardamine des prés (points roses, se traverse), salicaire (rose fuchsia, bloque), reine-des-prés (écume blanche, bloque), eupatoire chanvrine (rose poudré, bloque) |
| Arbres | saule blanc têtard (vert qui vire à l'argent au vent), aulne glutineux, saule cendré — tous bloquent |

Réserve : menthe aquatique, massette à feuilles étroites, scirpe des lacs, hottonie des marais, lysimaque commune.

**La faune, en décor vivant** (des animaux qui bougent sur place et qu'on n'attrape pas) :
- martin-pêcheur (éclair bleu et orange au-dessus des canaux) ;
- agrion joli (petite demoiselle bleue) ;
- aeschne isocèle (grande libellule rousse) ;
- grenouille verte, sur les nénuphars ;
- triton ponctué, qui remonte respirer ;
- poule d'eau (bec rouge à bout jaune) ;
- foulque, sur l'étang ;
- héron cendré, immobile au bord ;
- butor étoilé, rare et caché dans les roseaux ;
- brochet et anguille, en ombres sous l'eau ;
- salamandre tachetée (noire et jaune vif), dans le sous-bois de saules, à la lisière.

La salamandre de la demande revient : le miniguide du Parc la dit « commun sur le site » le long de la forêt de
Rihoult-Clairmarais [lu]. Elle vit dans les bois, pas dans les mares : on la trouve dans le sous-bois, le triton
reste dans l'eau.

**Le vivide et le chatoyant** (Rodolphe, 18/12 : « des choses vertes, mais aussi des choses très colorées, très
vivides… Chatoyant »).
- Le vert domine, mais chaque scène porte des touches de couleur pure : le jaune des iris et du populage, le rose
  des salicaires et des butomes, le blanc des nénuphars et des reines-des-prés, le bleu du martin-pêcheur et des
  demoiselles, le rouge du bec des poules d'eau.
- Toutes les fleurs de juin sont ouvertes en même temps.
- Le chatoyant, c'est ce qui change avec la lumière et le mouvement :
  - les reflets et les scintillements de l'eau ;
  - le revers argenté des feuilles de saule au vent ;
  - les ailes des demoiselles ;
  - le plumage du martin-pêcheur.
- Au village : roses trémières, capucines, géraniums aux fenêtres. Aux potagers : carottes, choux-fleurs, poireaux,
  salades, potirons.
- La recherche complétera, avant le lot 4 : le caloptéryx (demoiselle aux ailes bleu métallique), le canard colvert
  (tête vert irisé) et les papillons. Leur présence dans l'Audomarois n'est pas encore vérifiée.

## Les objets et le foisonnement

Rodolphe, 18/12 : « un gros travail sur les objets et ce qui fait le foisonnement de la vie sur une map ». Comme un
chantier qui se finit en trois passes (gros œuvre, second œuvre, finitions), le marais se garnit en trois étages :

1. **Les constructions**, repères qu'on voit de loin : moulins de pompage, abris de parcelle, granges, observatoire,
   ponts-levis, batardeaux (voir « Ce que contient la carte »). Au moins une par lieu, par coin et par potager.
2. **Les objets posés**, ce que les gens du marais laissent derrière eux. Les plus typiques, d'après la recherche
   [lu] : cageots de choux-fleurs à claire-voie empilés ; escute amarrée avec sa perche ; bacôve chargé, sa barrière
   de planches à l'avant ; potrelles empilées près du batardeau ; vanne à volant ; borne-fontaine de fonte ; grèpe
   (l'outil de curage à très long manche) en travers d'une escute ; bottes de poireaux ; bourrelet de boue de curage
   en haut de berge ; fagots de saule têtard ; bêche, houe et louchet plantés en terre ; filets ; canards appelants
   devant la hutte ; plateforme à cigogne ; passage de prairie ; clôture de piquets ; châssis de semis vitrés ;
   fascines ; nichoir à chevêche sur un saule ; escute fleurie ; sacs de provisions dans une escute.
3. **Ce qui bouge** : les ailes et la vis des moulins, la fumée des cheminées, le linge au vent, les barques qui
   tanguent, les ponts-levis, les roseaux qui ondulent, les libellules, les poissons qui sautent, les rides de l'eau.

Les règles (mes propositions) :
- **Un objet est posé là où quelqu'un s'en sert**, jamais semé au hasard : les cageots au bord du potager, les
  nasses près du ponton, les outils devant la cabane. Les objets vont par **saynètes**, de petites scènes qui
  racontent un geste. D'après la recherche [lu] : le bacôve « chargé à clous » (rempli de choux-fleurs jusqu'à ce que
  les clous de repère touchent l'eau) ; le curage (la grèpe, la boue en haut de berge) ; le batardeau (les potrelles
  empilées sur le quai) ; la hutte et ses appelants ; le retour du marché du samedi (l'escute, les sacs de pain) ; la
  fauche de juin (les andains, la fourche) ; les vaches au pré derrière la barrière flamande. Et une de mes
  propositions : la lessive au lavoir (baquet, linge, battoir).
- **Une époque sans moteur ni plastique** (ma proposition) : bois, brique, fonte, toile, osier. La recherche cite
  aussi des motoculteurs, des cageots de plastique, des tôles ondulées et des poteaux électriques : je les laisse de
  côté.
- **Pas d'écran vide.** Chaque fenêtre de la taille de l'écran de l'iPad, où qu'on la pose sur la terre, contient au
  moins un objet posé et une chose qui bouge. Le générateur le contrôle. Les nombres exacts se fixent après la
  mesure du lot 1.
- **Chaque îlot secret a sa trouvaille** : une cabane, une ruche, un nid, une barque oubliée, un banc face à l'étang.
- **Le vrai d'abord.** La liste des constructions et des objets vient de la recherche sur le marais audomarois
  (`projet-l/recherche/2026-12-18-constructions-objets-marais-audomarois.md`). Ce qu'aucune source n'atteste est
  marqué comme une proposition.
- **Les habitants au travail** (un maraîcher qui pousse sa barque) viendront avec les habitants, hors de ce chantier.
  Le décor laisse leur place.
- **Le coût** : les objets sont des décors comme les autres. Le rangement par carrés du lot 0 rend leur coût
  indépendant de la taille de la carte.

## Les bâtiments animés

Rodolphe, 18/12 : « que les bâtiments soient un petit peu animés. Mais je sais pas si ça c'est possible. » C'est
possible, et une partie existe déjà. Ce que j'ai lu dans le moteur :

- **Déjà là** : la nuit, la lumière d'une lampe à flamme vacille (`src/rendu/monde.js`) ; le vent fait onduler tout
  ce qui est planté (`src/rendu/shaders.js`) ; le moteur sème des effets qui naissent, vivent et s'effacent, dont
  une fumée (`src/da/motifs.js`, `src/app/main.js`) ; le héros et les habitants changent d'image en marchant
  (`src/da/figures.js`).
- **À ajouter** : un **décor animé**, qui change d'image avec le temps comme le héros quand il marche, mais posé
  sur un bâtiment ; et des **cheminées** qui sèment de la fumée de temps en temps. C'est un petit ajout au moteur, au
  lot 6.

Ce qui bouge, bâtiment par bâtiment. Ce sont mes propositions :

| Bâtiment | Ce qui bouge |
|---|---|
| Mairie | le drapeau au vent ; l'horloge ; la nuit, les fenêtres éclairées |
| Épicerie | le store rayé qui ondule ; l'enseigne qui se balance |
| Estaminet | la fumée de la cheminée ; l'enseigne qui grince ; la nuit, les fenêtres qui vacillent |
| Maison de Quinquin | le linge qui sèche sur un fil ; un volet qui bat |
| Atelier | la fumée de la forge ; des étincelles à la porte |
| Refuge | la lanterne de la porte ; des pigeons qui se posent sur le toit |
| Maison du Minot | un moulinet d'enfant qui tourne à la fenêtre |
| Maison d'habitant | la fumée ; des fleurs au rebord qui bougent au vent |
| Moulins | les ailes qui tournent ; la vis d'Archimède ou la roue à palettes qui monte l'eau |
| Portes de la ville | le jacquemart de la porte d'eau qui frappe les heures ; les lanternes la nuit ; les étendards |
| Ponts | le pont-levis à balancier qui se lève quand une barque passe |

Combien de choses bougent à l'écran : le chiffre se fixe après la mesure sur l'iPad, comme le reste.

## Les lots et leurs réceptions

| Lot | Contenu | Réception par Rodolphe |
|---|---|---|
| 0 | **Le moteur prêt pour 200 × 200.** La mini-carte en bas à droite. Le jeu démarre dans le marais. L'Atelier propose « Aller à la Côte d'Opale ». Le sol et les décors sont rangés par carrés de 16 × 16 cases : une image ne dessine que les carrés à l'écran, et son coût ne dépend plus de la taille de la carte. Le chiffre de l'iPad est relevé avant et après. | Courte : il lit le compteur d'images sur l'iPad. |
| 1 | **Le plan de masse jouable**, habillé avec les tuiles de la Côte d'Opale en attendant les siennes. Les bâtiments sont des blocs gris. L'image du plan est envoyée d'abord. | **Oui : il se promène et valide le plan**, les distances et les passages. |
| 2 | **Les sols peints**, les 20, avec tous leurs carreaux pleins (tableau de « La variété des surfaces planes »), d'abord sur une **zone témoin** : la place avec son pavage, une rue, un bout de chemin de terre et de prairie, une berge de gadoue. Ensuite, le reste des sols de la carte. Le catalogue « Marais » s'ouvre dans l'Atelier. | **Oui, deux fois** : la zone témoin fixe la finition, puis la carte entière. |
| 3 | **L'eau** (« L'eau, le cœur du marais ») : les huit eaux, l'écoulement, ce qui flotte et suit le courant, les fonds, les reflets du ciel et du décor, les risées, la vie au bord. D'abord une **mare témoin** et un bout de canal avec sa vanne, puis toute l'eau de la carte, puis **la grande fontaine** (bassin, vasque, jets, débordement, rides, reflets). | **Oui, deux fois** : la mare témoin fixe la finition, puis toute l'eau. |
| 4 | **La végétation** (les 20 végétaux), les potagers, les grands pontons et les pontons de pêche, les passerelles, les ponts du marais et les barques. | Oui. |
| 5 | **Les remparts et la ville pavée** : les murs, les tours, les quatre portes et leurs ponts, le pavage de toutes les rues et ruelles. D'abord une **porte témoin** (la porte de la Côte et sa rue jusqu'à la place), puis toute l'enceinte. | **Oui, deux fois** : la porte témoin fixe la finition, puis l'enceinte entière. |
| 6 | **Les 8 bâtiments peints et animés**, chacun reconnaissable (le générateur de maisons flamandes, `art/kit/flemish_house.py`, adapté au marais). Le moteur apprend le décor animé (voir « Les bâtiments animés »). | Oui. |
| 7 | **Les lieux et les petites constructions** : les trois lieux des missions finis, les quatre coins, les cabanes en bois, les petits moulins aux ailes qui tournent (le décor animé du lot 6), les ouvrages de l'eau. | Oui. |
| 8 | **Le foisonnement** : les objets posés et leurs saynètes, les trouvailles des îlots secrets, la faune animée, tout ce qui bouge ; puis le contrôle « pas d'écran vide » sur toute la carte. | **Oui : il se promène et cherche un coin vide.** |

Les intérieurs, les habitants et les répliques viendront dans une conception à part, après le lot 8.

## Critères d'acceptation (carte finie)

1. Les six règles de jouabilité passent à chaque génération.
2. La finition des sols est celle de la zone témoin reçue au lot 2 ; celle de l'eau, celle de la mare témoin reçue
   au lot 3. Rodolphe les juge.
3. **Sur l'iPad, la carte est fluide** : au moins 55 images par seconde pendant une minute de marche, et jamais une
   seconde sous 30. Sur le PC, le calcul d'une image reste sous 2 ms en médiane (mesuré le 18/12 sur la carte
   d'essai : 1,1 ms).
4. **La Côte d'Opale ne bouge pas.** Sa partie rejouée garde son empreinte `5135ec007ed9e0cb` (D5), et ses contrôles
   restent verts.
5. Le catalogue « Marais » contient chaque pièce du marais, et chaque pièce du catalogue est dans le jeu.
6. **Pas d'écran vide** : le contrôle de densité passe sur toute la terre de la carte.
7. **La variété des sols** : un test compte les carreaux pleins de chaque surface et échoue sous le seuil du tableau ;
   le moteur ne pose jamais le même carreau plein sur deux cases voisines.
8. L'heure se change sans erreur dans la console. La page ne défile pas, en paysage comme en portrait.
9. **L'eau magnifique** : le contrôle « eau » passe sur toute la carte (un reflet, une chose qui flotte, une
   chose qui bouge sur chaque écran qui montre de l'eau), et Rodolphe a reçu la mare témoin.

## Contraintes

- Aucun fichier de code au-delà de 600 lignes ou 50 Ko. La carte fine n'est pas un fichier de code : c'est un bloc
  de données intégré par l'assemblage.
- Les noms dans le code sont en anglais (D7). Les commentaires et les textes du joueur sont en français.
- Les dessins sont faits par code (Python), sans illustrateur ni génération d'image.
- On reprend les techniques de Sea of Stars, jamais ses dessins.
- La carte V2 du document guide la disposition et l'ambiance ; elle n'est jamais décalquée.
- Le moteur ne nomme aucun biome (D17) : le marais s'ajoute par les registres, comme la Côte d'Opale.

## Façons de construire envisagées

- **A. La carte lettre par lettre**, comme le village Côte d'Opale. Écartée : 40 000 cases à écrire, et chaque
  retouche de forme se fait à la main.
- **B. Le plan de masse et un générateur (retenue).** Le plan reste lisible, une retouche n'est qu'une lettre, et les
  règles de jouabilité se vérifient à chaque génération.
- **C. Un éditeur de carte sur l'iPad.** Écartée pour l'instant : c'est un outil entier à construire avant la moindre
  carte. Il pourra venir plus tard, pour les retouches à la main.

## Mesure du moteur (18/12, carte d'essai jetable)

Carte d'essai : 200 × 200 cases avec les tuiles de la Côte d'Opale (mares, herbes hautes, arbres, place pavée).
Mesurée dans Chrome sur le PC, sans carte graphique :

| | Village (62 × 58) | Essai (200 × 200) |
|---|---|---|
| Cases | 3 596 | 40 000 |
| Sommets du sol | 64 308 | 491 892 |
| Décors posés | 4 141 | 57 443 |
| Préparation de la carte | 0,2 s | 1,2 s |
| Calcul d'une image (médiane / pire 5 %) | 0,6 / 1,1 ms | 1,1 / 2,1 ms |
| Mémoire du script | 11 Mo | 82 Mo |

Conclusion : le processeur suit, sans découper la carte en morceaux chargés au fur et à mesure. Un marais garni aura
deux à trois fois plus de décors. La carte graphique, elle, dessine aujourd'hui tout le sol à chaque image (près
d'un demi-million de sommets) : le rangement par carrés du lot 0 rend ce coût indépendant de la taille de la carte,
quel que soit le chiffre de l'iPad. Ce chiffre est relevé sur la page d'essai envoyée le 18/12 et noté dans
`docs/MESURES.md`.

## Mes choix, à vérifier par Rodolphe à la lecture

- Les positions de l'esquisse : le village au centre, l'étang au sud-ouest, la mare et l'îlot au sud-est, le grand
  arbre au nord, les quatre coins.
- Les quatre coins proposés : la roselière et son observatoire, la héronnière, l'épave sous les nénuphars, le vieux
  lavoir et sa source.
- Les 8 bâtiments au nord, à l'ouest et à l'est de la place ; la rue de la porte du Marais au sud.
- L'enceinte en redans de 70 × 50 cases, ses douze tours, ses murs qui sortent de l'eau, ses quatre portes et leurs
  noms. Un
  chemin de ronde où l'on monte par un escalier, pour faire le tour de la ville en hauteur : une idée, pas encore
  chiffrée.
- La largeur des chemins : 2 cases pour les grands, 1 pour les petits.
- Le tracé des chemins de terre : des tronçons horizontaux ou verticaux qui ondulent de 2,5 cases, sur des digues.
- Les 11 îlots secrets et leurs trouvailles ; les 14 constructions de l'esquisse et leurs places.
- Les pontons : un chemin devient ponton au-delà de 5 cases d'eau ; 9 pontons de pêche ; 11 ponts, au moins
  quatre modèles.
- Ce qui bouge sur chaque bâtiment (tableau de « Les bâtiments animés »).
- La règle « pas d'écran vide » et les saynètes d'objets.
- La liste des 20 sols et des 8 eaux, et les seuils : 16 carreaux pleins par sol, 32 pour les cinq plus vus.
- La salamandre dans le sous-bois, le triton dans l'eau.
- Les 20 végétaux et les 11 animaux de la liste, et leur rôle dans le jeu.
- Les portes copiées sur de vraies portes (Bergues, Saint-Omer, Gravelines) ; le pont-levis de la porte de la Côte.
- Les abris des potagers, moitié brique (le vrai abri de parcelle), moitié planches.
- Une époque sans moteur ni plastique.
- Deux idées pas encore chiffrées : faire entrer un bras du canal dans la ville par la porte d'eau, jusqu'à un petit
  quai, comme les barques des maraîchers entraient à Saint-Omer [lu] ; la perche de tir à l'arc, haute de 25 à 30
  cases, avec ses oiseaux de bois garnis de plumes de couleur, dans un pré près d'une porte [lu].
- **La saison peinte : juin**, celle de la carte V2 (iris et nénuphars en fleur, potagers en pleine pousse). Le
  moteur n'a pas de saisons ; chaque plante est peinte dans son état de juin. Le chicon, légume d'hiver, apparaît en
  caisses et en sacs devant l'épicerie plutôt qu'en champ.
- Les portes au sud pour tous les bâtiments, comme à la Côte d'Opale.
- Le seuil de fluidité : 55 images par seconde, jamais une seconde sous 30.

## Laissé à mon jugement

- Les lettres du plan de masse, son format et le détail du générateur.
- Les couleurs exactes de la gadoue, réglées sur la zone témoin du lot 2 ; celles de l'eau, sur la mare témoin du
  lot 3.
- Le nombre de variantes de chaque végétal (au moins deux, pour ne pas voir de répétition).
- Le rangement des décors par carrés, dans le moteur.

## Hors du périmètre

- Les intérieurs, les habitants, les répliques et les missions jouées.
- Les bestioles (Flotte, Gadoue, Verdure, Bourrasque) et les combats.
- Pour le scénario, plus tard : la légende de Marie Groëtte, la sorcière qui attrape avec son crochet les
  enfants trop près des rives [lu] ; les joutes sur l'eau et les escutes fleuries des ducasses [lu].
- Le passage par la sortie ouest jusqu'à la Côte d'Opale : pendant le développement, c'est le bouton de l'Atelier.
