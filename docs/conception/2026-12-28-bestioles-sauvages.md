# Les bestioles sauvages du marais — conception

Demande de Rodolphe, 28/12/2026. État : **validée par Rodolphe le 28/12 (« Go »)**.

## Pourquoi
Le marais doit vivre : on s'y promène, on aperçoit une bestiole, et c'est nous qui décidons quoi en faire.

**Réussi quand** on croise en marchant les 21 bestioles là où Rodolphe les a posées, sans qu'aucun pas ne déclenche rien.
**Raté si** une rencontre s'ouvre sans que le joueur l'ait voulue ; si la carte paraît vide, ou trop pleine.

## Les références (dépôt, `zone 1/`, 28/12)
- `BMC_Quinquin_Peche_V03.zip` : la pêche (attendre, ferrer, viser), l'appât posé au sol, les gestes de Quinquin (planche V02 : poser un
  appât, nourrir, caresser, examiner, épuisette) et les choix face à une bestiole.
- `BMC, les écrans du jeu (2).zip` : le sac, le bestiaire, la boutique ; la liste des appâts et de ce qu'ils attirent.
- `BMC_Objets_Carte_V01.zip` (racine du dépôt) : les 42 objets, leurs dessins (32 points pour la carte), le sac, le tirage des appâts. Ses
  identifiants, noms et images ne changent pas. C'est la source des objets ; `items.js` d'`actions-quinquin` s'y pliera au lot 2.

## Les choix de Rodolphe
- Une bestiole de terre est visible ; une bestiole d'eau est dans l'eau et se pêche ; une bestiole Verdure se cache dans les
  fourrés et surgit.
- Le déplacement du joueur ne déclenche rien. C'est toujours lui qui engage.
- Deux façons de rencontrer : **la croiser** et l'engager, ou **l'attirer** avec un appât posé à terre ou lancé.
- Un appât attire les bestioles de la zone qui ont de l'affinité avec lui.
- Une cachée sort toute seule, à son rythme ; le fourré tremble avant.
- Les bois restent fermés : les bestioles sortent à la lisière.
- Les données (zone, rareté, type de rencontre) viennent du labo V18.
- L'interface de combat sera celle du labo **V18** (choisi le 28/12), qui a déjà le mode Sauvage, Adopter et Capturer.

## Où vit chacune
| Mode | Bestioles | Cases possibles, dans leurs zones |
|---|---|---|
| Visible à terre | Gadoue et Air ; Flotte « Terrestre » ou « Terre et pêche » | terre que le héros peut atteindre, hors chemins, rues et pontons |
| Cachée | Verdure « Terrestre » ou « Terre et pêche » | roseaux, hautes herbes ou bois qui touchent une case atteignable |
| Dans l'eau | toutes celles qui se pêchent | eau à 4 cases au plus d'une case atteignable (la portée de la canne, `actions-quinquin`) |

Une « Terre et pêche » a les deux modes. Une zone de Chouflou, en (136, 32), n'a que 2 cachettes : le générateur y ajoute
quelques touffes de hautes herbes.

## Comment elles se comportent
- **Visible** : elle marche, s'arrête, repart, sans quitter sa zone. Elle ne bloque pas le héros.
- **Cachée** : le fourré tremble 2 à 3 s, elle surgit, reste une dizaine de secondes sur la case voisine, puis y retourne.
- **Dans l'eau** : une ombre et des ronds ; elle ne se voit vraiment qu'au bout de la ligne.
- **Le bouton d'action**, à 2 cases au plus, ouvre le choix. Elle s'arrête et attend. Les choix sont ceux de la pêche V03, plus le combat :
  Observer, Caresser, Nourrir, Épuisette, Combattre, Quitter. « Quitter » referme ; elle repart.
- Une bestiole prise disparaît ; une autre revient plus tard dans la zone (la population se renouvelle, bible 112).
- La rareté règle la présence : une commune souvent, une très rare presque jamais. Chauvelune ne sort que la nuit (écran Bestiaire).

Tous ces nombres (distance, durées, présence par rareté) sont dans un seul fichier de réglages, provisoires.

## Les appâts
- **Poser** : appui court, l'appât tombe devant Quinquin. **Lancer** : appui long, jusqu'à 4 cases, avec un repère au sol, comme
  la canne (`actions-quinquin`). Lancé dans l'eau, il attire celles de l'eau.
- **Qui vient** : seulement les bestioles dont la zone couvre l'endroit, et dont le type aime cet appât. Les communes viennent plus
  souvent que les rares. Rien d'accordé dans la zone : rien ne vient, et un mot le dit.
- **Comment** : au bout de quelques secondes, l'une d'elles arrive de sa cachette, de l'eau ou des environs, renifle et goûte. Elle est
  occupée un moment : c'est l'occasion de l'engager. Sinon elle finit et repart.
- **Lesquels** : les six appâts du sac. Tous sont **permanents** : Quinquin reprend le sien après usage. La Bouillette attire Verdure,
  Flotte, Gadoue et Air, soit tout le marais ; le père la donne devant la maison. Vieux maroilles (Crasse), Capsule de bière (Ferraille),
  Jeton porte-bonheur (Farfelu), Sauce samouraï (Braise) et Écaille dorée (légendaires) n'attirent personne dans le marais. La liste est
  une donnée : elle servira telle quelle aux autres zones.
- **Dans le marais, c'est donc l'endroit qui choisit** : poser la Bouillette au bon endroit, c'est décider qui peut venir.
- **Un défaut à corriger dans `bmc-objets.js`** : il écarte les bestioles de rang de combat « Essai », donc Brochet, Perche, Épinoche,
  Fraizelle et Pomroule ne viendraient jamais. On tire sur leur rareté de rencontre (`rarete`), pas sur leur rang de combat.
- Un seul appât à la fois. Attirer n'est pas engager : le choix ne s'ouvre que si le joueur appuie.
- **Appât n'est pas aliment.** L'appât fait venir, sur la carte. L'aliment (moules, tarte au sucre…) s'offre pendant la rencontre,
  pour adopter (mécaniques V06, 41 et 61).

## Les objets à ramasser
28 objets peuvent être posés sur une carte ; l'argile et la fleur médicinales attendent la mission, et 7 bricoles vont aux villes 2 à 8.
Il en reste 19 pour le marais : 9 aliments, 6 trésors, 4 objets de combat. Aucun n'est à nu : chacun est caché dans ce qui se casse à l'endroit précis où Rodolphe l'a posé (D41) ; un objet pris ne revient pas.
**Leur emplacement reste à choisir** (LISEZ-MOI du zip).

## Les lots
1. **La vie sur la carte.** Les trois modes, poser et lancer un appât, et les choix face à une bestiole.
   Observer, Caresser et Nourrir (adopter, règles V18) marchent ; Épuisette et Combattre sont verrouillés. Fini quand Rodolphe a validé les captures.
2. **Attraper.** La pêche V03 et l'épuisette. `actions-quinquin` a commencé une autre pêche (tenir puis relâcher, vers de vase, sauterelles) :
   la V03 de Rodolphe, plus récente, fait foi ; on garde de cette branche le reste.
3. **Combattre.** L'écran du labo, sur les règles d'`integration-combat` ; puis la capture en combat.

## Façons de faire
- **A. Des bestioles calculées près du joueur (proposé).** Comme la faune (D33) : seules celles proches du héros vivent, les
  autres n'existent pas. Fluide quelle que soit la taille de la carte.
- B. Toutes vivantes en permanence. Plus simple à imaginer, mais on calcule des dizaines de bêtes hors de vue pour rien.
- C. Des habitants comme les autres (D35). Déjà fait, mais ils bloquent le passage et suivent des horaires.

## Le code
- `src/wild/data/` : les bestioles, les zones de Rodolphe et les réglages ; seule source, mis dans la page par l'assembleur.
- `src/wild/` : qui est là, comment elle bouge, le choix à l'écran. Rien dans les règles de marche : le rejeu garde son empreinte.
- `art/` : les dessins du labo V18, à l'échelle du jeu. Les 17 qui vont à terre ont leur marche ; les 4 de pêche n'en ont pas besoin.
- Noms en anglais (D7), 600 lignes au plus par fichier.

## Mes choix, à corriger au besoin
- Coulervrine, Flotte mais « Terrestre » : visible sur les berges.
- Offrir un aliment le consomme ; pour les essais, le joueur en a un stock, comme dans le labo.
- Les adoptées vont dans une liste simple, gardée sur l'appareil ; l'écran du Refuge viendra avec le combat.
- Au lot 1, une bestiole n'attaque jamais la première. Dans la V18, au-dessus de 80 % d'agressivité, elle agit d'abord, mais
  seulement une fois la rencontre ouverte : à reprendre au lot 3.

## À trancher plus tard
- Lot 2 : l'épuisette attrape-t-elle une bestiole directement sur la carte, ou seulement à 50 % de Forme (V18) ?
