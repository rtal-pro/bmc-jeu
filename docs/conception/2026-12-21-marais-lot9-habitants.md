# Lot 9 — Les habitants du marais

21/12/2026. Conception à part annoncée par le cahier du marais (`2026-12-18-marais-audomarois.md` : « Les
intérieurs, les habitants et les répliques viendront dans une conception à part, après le lot 8 »).

## Intention

Faire vivre le marais. Chaque bâtiment ouvert a son habitant : on le trouve à son poste le jour, il fait quelques pas
autour, il se retrouve avec d'autres le soir, il dort la nuit ; on lui parle, il répond en ch'ti. Ce ne sont pas les
personnages de l'histoire : aucun n'a de mission ni d'objet à donner.

## Ce que Rodolphe a décidé (21/12/2026)

| Sujet | Décision | Ses mots ou son choix |
|---|---|---|
| Qui | Les habitants liés aux bâtiments, pas ceux de l'histoire : un prêtre, deux personnes à l'atelier, l'épicier, le maître d'école et quelques élèves, le maire ; dehors, ceux qui font le potager et la maison du garde ; un garde par entrée de la ville. | « pas encore ceux qui sont liés à l'histoire, mais plutôt ceux qui sont liés au bâtiment » |
| Combien | Un habitant par bâtiment ouvert, en plus de sa liste. | « Un par bâtiment (Recommandé) » |
| Rythme | Chacun a un rythme de jour et de nuit, simple. | « un pattern pour simuler quand même une activité le jour et la nuit. Pas quelque chose de trop compliqué » |
| Mouvement | Un poste par moment de la journée, quelques pas autour ; le changement de lieu se fait hors de la vue du joueur. | « Poste + quelques pas (Recommandé) » |
| Journée | Une journée du jeu dure 20 minutes réelles (une heure : 50 secondes), au lieu de 4. | « Ralentir à 20 minutes (Recommandé) » |
| Ton | Le ch'ti, bien prononcé. | « Chti bien prononcer comment cha vo min gamin » |
| Paroles | Quelques répliques par habitant. | « Et quelques dialogues aussi » |
| Validation | Conception acceptée telle quelle (21/12/2026) ; plus tard, des quêtes secondaires pourront s'attacher à ces habitants. | « Aucune de mission à donner pour l'instant, mais il se pourrait qu'il y ait des quêtes secondaires liées à ces PNJ. Mais ok, ça me va. » |

## Buts

1. Vingt-quatre habitants dans le marais (la distribution, plus bas), chacun avec un nom, une tenue peinte, une maison,
   un emploi du temps et ses répliques.
2. Leur emploi du temps suit l'heure du jeu, par moments de la journée ; à chaque moment, un poste.
3. À son poste, un habitant fait de temps en temps quelques pas (au plus trois cases du poste), puis s'arrête et
   regarde autour de lui.
4. Ses répliques dépendent du moment : au travail, à la pause, le soir, la nuit pour ceux qui veillent.
5. La journée du jeu passe à 20 minutes réelles.

## Hors du lot

- Les personnages de l'histoire : la famille de Quinquin (sa petite sœur), le Minot, et tout ce qui donne une mission.
  Leurs deux maisons restent sans habitant (mon choix, à confirmer : voir « Mes choix »).
- Marcher d'un bout de la ville à l'autre pour aller au travail (Rodolphe a choisi « Poste + quelques pas »).
- Les barques qui naviguent, le maraîcher qui pousse sa barque (le cahier le renvoie aux habitants au travail, plus
  tard), le pont-levis.
- Les habitants entre eux (ils ne se parlent pas), le commerce, les cadeaux, l'amitié, les jours de la semaine et les
  saisons.
- La Côte d'Opale : ses habitants restent tels quels.

Ce qui doit rester possible : attacher plus tard une quête secondaire à un habitant. Chacun garde donc un identifiant
stable, et ses répliques se lisent par moment depuis un seul endroit, qu'une quête pourra remplacer ou compléter.

## Ce qui ferait échouer le lot même s'il marche

- **Un habitant qui bloque le héros.** Il ne se tient ni ne marche jamais sur une porte, un escalier, un pont, une
  passerelle, le passage d'une porte de la ville, ni sur un chemin d'une case de large.
- **Un habitant qui apparaît ou disparaît sous les yeux du joueur.** Le changement de poste attend que l'habitant soit
  hors de vue.
- **La Côte d'Opale qui change.** Son rejeu garde l'empreinte `5135ec007ed9e0cb` (D17) ; ses pièces restent identiques.
- **Le jeu qui ralentit.** Une image reste sous 2 ms de calcul en médiane sur le PC (cahier, critère 3).
- **Des répliques illisibles.** Le ch'ti est franc mais se lit sans dictionnaire.

## Contraintes du projet

- Les règles du jeu sont dans `src/core/` (D7 : noms en anglais pour le code neuf ; pas de nom d'une lettre).
- Aucun fichier de code au-delà de 600 lignes ou 50 Ko (`~/.claude/CLAUDE.md`, règle 3) : `src/core/regles.js` est
  à mesurer avant d'y ajouter ; le moteur des habitants peut vivre dans un fichier à lui.
- Une donnée de référence vit dans un seul fichier : la distribution (qui, quelle tenue, quel horaire, quelles
  répliques) en est une.
- Les décisions qui contraignent le code vont dans `.claude/DECISIONS.md` (D35 pour ce lot) ; le code les cite.
- Travail visuel : pas de tests neufs pour l'aspect ; des captures, et Rodolphe valide (mémoire `valider-par-captures`).
  Les règles qui protègent le jeu (un habitant ne bloque pas, un poste existe) se contrôlent, comme le reste des
  cartes, par le vérificateur (`src/core/verif.js`).

## Ce qui existe

- **Les habitants de la Côte** (`src/biomes/opal_coast.js`) sont des objets `pnj` de la carte : `id`, case, direction,
  `nom`, `tenue`, `texte` (une liste de répliques). `src/core/regles.js` en fait `partie.pnjs` ; `regarderAutour` les
  tourne au hasard (`p.alea`) ; toucher A devant l'un d'eux ouvre ses répliques, il se tourne vers le héros
  (`agirDevant`). Ils ne bougent jamais.
- **Les tenues** sont des personnages peints (D16, `art/pieces/characters.py`, `art/kit/figure.py`) : un corps
  (`ADULT_MAN`, `ADULT_WOMAN`, `ELDER`, `OLD_WOMAN`, `CHILD`, `GIRL`), un habit (`Outfit` : haut, bas, chapeau,
  tablier, jupe…), des poses (`art/kit/gait.py`). Les villageois n'ont que `idle` et `blink` ; seul le héros a `walk`.
- **Le moteur choisit l'image** d'un personnage (`src/da/figures.js`, `figureFrame`) : il sait déjà prendre `walk`
  quand une figure en a et qu'elle se déplace.
- **La recherche de chemin** du héros (`src/core/chemin.js`).
- **L'heure du jeu** avance dans `src/app/main.js` (`heure = (heure + 24 / (240 * 60)) % 24`, une journée en
  4 minutes) ; l'Atelier la règle et l'arrête.
- **Les bâtiments** : seize maisons de ville à deux niveaux, chacune son intérieur (`<maison>-bas` et `-haut`,
  `art/maps/marsh_interior_plans.py`) ; la chapelle, l'école, l'atelier, l'épicerie, la mairie, la maison du
  maraîcher en sont. Dehors : la cabane du garde sous la héronnière (`marsh_cabin_keeper`), les potagers près des
  abris. Quatre portes dans l'enceinte (D28, `art/maps/marsh_plan.py`) : la porte du Marais au sud, la porte d'Eau
  au nord, la porte de l'Ouest (vers la côte) et la porte des Potagers à l'est.
- **Ce que la carte ne marque pas** : les objets de `art/out/maps/marsh.json` sont des panneaux, des bâtiments, des
  portes de bâtiment, des meubles, des lieux, des tapis et le départ. Ni les portes de la ville ni les potagers n'y
  sont nommés.
- **Le visage fait partie de la tenue** (`Outfit` : `skin`, `hair`, `beard`, `art/kit/figure.py`) : deux habitants
  qui ne se ressemblent pas sont deux personnages peints.
- **`art/kit/figure.py` fait 496 lignes** et `art/maps/generate.py` 557 : près des 600 où un fichier gèle.

## Les approches pesées

1. **La distribution dans un seul fichier du biome, les postes nommés par repères** (retenue). Un fichier,
   `src/biomes/marsh_people.js`, dit qui est qui, sa tenue, sa maison, son emploi du temps et ses répliques. Un poste
   se nomme par un repère de la carte (l'intérieur d'un bâtiment et sa case, le devant d'une porte de bâtiment, une
   porte de la ville, un potager), traduit en case au chargement ; le générateur de la carte écrit les repères qui
   manquent (portes de la ville, potagers). Les règles des habitants vivent dans `src/core/`. Pourquoi :
   tout ce qu'on écrit à la main (horaires, répliques) tient en un endroit, et les postes suivent la carte si le
   générateur la change.
2. **Les postes posés par le générateur** (`art/maps/generate.py`, comme les objets du lot 8). Les postes seraient
   toujours valides après une nouvelle carte, mais la distribution serait coupée en deux : les postes en Python, les
   horaires et les répliques en JavaScript. Écartée.
3. **Des habitants à besoins** (faim, sommeil, envie de sortir) qui choisissent eux-mêmes. Plus vivant, mais c'est ce
   que Rodolphe ne veut pas (« pas quelque chose de trop compliqué »). Écartée.

## La conception

### La distribution

Un habitant par bâtiment ouvert, sa liste comprise. Noms et tenues sont mes propositions.

| Bâtiment ou lieu | Habitant(s) | Corps | Ce qui le distingue |
|---|---|---|---|
| Chapelle | l'abbé Dewitte, le curé | homme âgé | soutane noire, col blanc |
| École | M. Delattre, le maître | homme | blouse grise, barbe |
| École | trois élèves : Titine, Momo, Lulu | enfant, fille | tabliers d'écolier |
| Mairie | M. Wattel, le maire | homme | costume sombre, écharpe tricolore |
| Épicerie | Ginette Caron, l'épicière | femme | tablier clair, chignon |
| Atelier | Gaston Vandamme, le charron, et Fernand, son apprenti | homme, enfant | tablier de cuir ; casquette |
| Boulangerie | Dédé Leroy, le boulanger | homme | tenue blanche, toque |
| Estaminet | Jojo Lefebvre, le tenancier | homme | gilet, moustache |
| Poste | Raymonde Coolen, la postière | femme | uniforme bleu, casquette |
| Herboristerie | Mémère Germaine, l'herboriste | vieille femme | châle, chignon blanc |
| Fumoir | Roger Deconinck, le fumeur d'anguilles | homme âgé | tablier, bonnet |
| Maraîcher | Maurice et Huguette Dubois, les maraîchers | homme, femme | bottes, chapeau de paille ; ils font les potagers |
| Chantier | Albert Vanhove, le faiseur de bacôves | homme | bleu de travail |
| Refuge | Solange, la soigneuse des oiseaux | femme | gilet vert |
| Maison d'habitant | Pépère Marcel, retraité | homme âgé | béret |
| Cabane du garde | Léon, le garde du marais | homme | veste de garde, chapeau de feutre |
| Porte du Marais (sud) | Gustave, garde de la porte | homme | uniforme, képi |
| Porte d'Eau (nord) | Hector, garde de la porte | homme | même uniforme, barbe rousse |
| Porte de l'Ouest | Firmin, garde de la porte | homme âgé | même uniforme, moustache blanche |
| Porte des Potagers (est) | Jules, garde de la porte | homme | même uniforme, cheveux noirs |

Vingt-quatre habitants, vingt-quatre personnages peints : le visage fait partie de la tenue, deux habitants qui ne se
ressemblent pas sont deux personnages. Les quatre gardes partagent l'uniforme et se distinguent par l'âge, les cheveux
et la barbe ; les trois élèves, par leurs couleurs.

Ce qui les distingue est leur habit : couleurs, chapeau, tablier, jupe, barbe, chignon. Aucun objet tenu dans ce lot
(ni canne, ni panier, ni cartable, ni lanterne) : un objet tenu se dessine dans toutes les images de la marche, dans
les quatre directions.

### Les moments de la journée

Cinq moments, communs à tous (heures du jeu) :

| Moment | Heures | Ce qu'on y voit |
|---|---|---|
| Matin | 6 h – 12 h | chacun à son poste de travail |
| Midi | 12 h – 14 h | la pause : sur le pas de leur porte, les élèves devant l'école |
| Après-midi | 14 h – 18 h | au travail de nouveau |
| Soir | 18 h – 22 h | l'estaminet se remplit (le maire, le charron, Pépère Marcel, le fumeur…), le curé à la chapelle, les autres sur le pas de leur porte jusqu'à 20 h |
| Nuit | 22 h – 6 h | chacun chez soi : on ne le voit pas |

Ceux qui ne suivent pas la règle commune :

- **Le boulanger** travaille la nuit (3 h – 11 h au four), dort l'après-midi.
- **Les gardes des portes** sont là jour et nuit, sans relève ; la nuit, une lumière les suit, comme la lampe du
  héros (aucune lanterne dessinée).
- **Le tenancier** ouvre l'estaminet à midi et le ferme à minuit.
- **Le garde du marais** fait sa ronde le soir autour de sa cabane.
- **Les élèves** : l'école le matin et l'après-midi, devant l'école à midi, sur la place en fin d'après-midi
  (16 h 30 – 18 h), chez eux ensuite.

L'emploi du temps d'un habitant est une liste courte de (heure de début, poste), lue en boucle sur la journée.

### Un poste

Un poste est un repère et une case : dans un intérieur (`epicerie-bas`, derrière le comptoir), devant la porte d'un
bâtiment, au pied d'une porte de la ville, côté ville, à côté du passage, dans un potager. Le moteur le traduit en
case de la carte au chargement. « Chez soi » n'est pas une case : l'habitant n'est simplement pas dans le monde, à
midi comme la nuit pour ceux qui rentrent ; aucun habitant n'a de maison qu'on visite.

Les repères qui manquent à la carte, le générateur les écrit dans `art/out/maps/marsh.json` : un par porte de la
ville (le passage, côté ville) et un par potager. Il les écrit dans un module à lui si `art/maps/generate.py`
approche les 600 lignes.

Le vérificateur des cartes (`src/core/verif.js`) refuse une carte dont un poste tombe hors de la carte, sur une case
qui bloque, sur un passage (porte, escalier, pont, passerelle, passage d'une porte de la ville, chemin d'une case,
seuil), sur une case dont l'occupation couperait une partie de la pièce ou du chemin, ou sur la case d'un autre poste
du même moment.

Les intérieurs sont étroits (le relecteur a compté, en gros, 10 cases libres à `ecole-bas`, 14 à `estaminet-bas`, 6 à
`maraicher-bas`) : les meubles du lot 6, que Rodolphe a validés, ne bougent pas. Dans un intérieur, un habitant fait
au plus un pas autour de son poste, et reste sur place s'il n'a pas de case libre ; le nombre d'habitants d'une pièce
au même moment s'arrête à ce que la pièce tient.

### Quelques pas

À son poste, un habitant attend quelques secondes (tirées au hasard, de 4 à 10 s réelles), puis va vers une case
libre à trois cases au plus de son poste dehors (une dans un intérieur), au pas, par le plus court chemin, sans passer par un passage. Il s'arrête,
regarde autour de lui comme ceux de la Côte, puis recommence. Il ne marche jamais sur la case du héros ni sur celle où
le héros va.

Quand le joueur lui parle, il s'arrête net, se tourne vers le héros, et ne repart qu'après la dernière réplique.

### Changer de poste hors de vue

Quand son moment change, l'habitant doit passer à son nouveau poste. Il y passe dès que ni son ancienne place ni la
nouvelle ne se voient : le héros est dans un autre espace (un intérieur, un autre biome), ou les deux cases sont hors
de l'écran, avec une marge de trois cases. Sinon il attend, et continue ce qu'il faisait. Il ne se montre ni ne
disparaît jamais sous les yeux du joueur ; s'il faut attendre, l'épicière reste à son comptoir tant que le héros est
dans la boutique.

Au chargement d'une partie, chacun est déjà au poste de l'heure.

### Le hasard

Le hasard des habitants du marais ne prend rien à `p.alea`, le tirage des règles : il vient d'un hachage de
l'identifiant de l'habitant et du numéro de l'image. Ainsi les tirages de la Côte ne changent pas, et son rejeu garde
son empreinte.

### Les répliques

Pour chaque habitant, et pour chaque moment où on peut le trouver : deux à quatre répliques, lues dans l'ordre comme
celles de la Côte. Le nom de l'habitant s'affiche au-dessus (déjà le cas : `dialogue.nom`).

Le ch'ti est franc et bien prononcé, et chaque réplique se lit sans dictionnaire. Par exemple :

- l'épicière : « Bonjour min gamin ! Ch'est pour quoi ? Des chicons, eune boîte ed' sardines ? »
- le garde de la porte, la nuit : « Ch'est point eune heure pour traîner dehors, hein, biloute. Rinte à t'maison. »
- le maraîcher : « Ches choux-fleurs ed' Saint-Omer, y n'a point d'pareils. Ch'est l'iau du marais qui fait cha. »

Le vocabulaire du marais audomarois y entre : bacôves et escutes (les barques), watergangs (les canaux), choux-fleurs
de Saint-Omer, chicons, la drache (la grosse pluie), la ducasse (la fête), l'estaminet, eune bistoule (le café arrosé).
Un habitant n'évoque jamais une mission ni un personnage de l'histoire.

### La journée de 20 minutes

L'heure avance de `24 / (1200 × 60)` par image au lieu de `24 / (240 × 60)` : une journée en 20 minutes réelles, une
heure du jeu en 50 secondes. Le ciel et la lumière suivent, sur les deux biomes. L'Atelier règle et arrête toujours
l'heure.

### Les images

- Les tenues neuves vont dans un fichier à elles (`art/pieces/marsh_characters.py`), sur le modèle de
  `characters.py`.
- Les habitants du marais ont la marche : une suite de poses villageoises `idle`, `blink`, `walk`. La marche des
  villageois se dessine sur celle du héros, au pas, sans sac ni canne. Les tenues et les poses de la Côte ne changent
  pas.
- Quelques pièces d'habit neuves : soutane et col blanc, képi, béret, toque de boulanger, écharpe tricolore. Un habit
  neuf ne change pas le dessin d'un habit existant. `art/kit/figure.py` (496 lignes) se découpe d'abord, dans un pas à
  part, s'il doit dépasser 600 lignes.

## Ce qui sera montré à Rodolphe

Une page pour l'iPad, vérifiée aux deux tailles :

- chaque habitant à son poste le jour, en jeu ;
- la marche de chaque tenue, dans les quatre directions ;
- le même coin de la ville à 10 h, à 19 h et à 23 h (l'estaminet plein le soir, les gardes de nuit) ;
- une bulle de réplique par habitant ;
- les mesures (calcul d'une image, rejeu de la Côte).

## Mes choix, à vérifier

- Les noms, les tenues et les familles de la distribution.
- La maison de Quinquin et celle du Minot restent sans habitant : elles appartiennent à l'histoire.
- Quatre gardes, un par porte, présents jour et nuit sans relève ; la nuit, une lumière les suit, sans lanterne
  dessinée.
- Aucun objet tenu (canne, panier, cartable, lanterne) : chacun se distingue par son habit.
- « Chez soi » ne se voit jamais : à midi, ceux qui ne restent pas sur le pas de leur porte, et tout le monde la nuit,
  sortent simplement du monde.
- Les meubles des intérieurs ne bougent pas ; dans une pièce étroite, les habitants font un pas au plus, ou restent
  sur place.
- Les cinq moments et leurs heures ; l'estaminet comme lieu du soir.
- La journée de 20 minutes s'applique aussi à la Côte d'Opale (une seule horloge pour le jeu).

## Laissé au constructeur

- La case exacte de chaque poste, dans le respect des règles du poste.
- La forme des données de `src/biomes/marsh_people.js`, tant qu'il reste le seul fichier de la distribution.
- Le découpage du moteur des habitants en fichiers, sous les 600 lignes.
- Le nombre d'images de la marche.
