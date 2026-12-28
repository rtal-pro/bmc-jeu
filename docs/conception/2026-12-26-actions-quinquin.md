# Les actions de Quinquin : outils, butin, inventaire (D39)

Demande de Rodolphe, 26/12/2026 : pêcher plus loin en restant appuyé, une épuisette, une serpe, des décors cassables qui
donnent des objets, le ramassage, un inventaire, une animation complète par action. Les objets serviront plus tard au
commerce (appâts, pêche, chasse, habillement).

## Ses choix
- Un objet cassé **revient** après un temps de jeu.
- Le bouton d'action choisit l'outil selon la cible, **et** on peut le choisir soi-même : bouton rapide et sac.
- **Canne** au départ ; **épuisette** donnée par le père, devant la maison ; **serpe** donnée par Solange, la soigneuse,
  pour lui rapporter des plantes.
- L'épuisette attrape insectes, grenouilles et petits poissons ; elle casse aussi, comme la canne. La serpe coupe.

## Un seul bouton, appui court ou long
| Devant Quinquin | Outil | Appui court | Appui long |
|---|---|---|---|
| l'eau | canne | lancer au bord | lancer jusqu'à 4 cases |
| rien, ou une bête | épuisette | coup de filet | pas de loup, le filet levé |
| cageot, caisses, tonneaux | épuisette ou canne | un coup | un coup qui compte double |
| massettes, fleurs, fagots | serpe | une case | trois cases de front |
| foin, bûches, vase, nasses, coffre | mains | fouiller | — |

Pêche : le bouchon tombe à la distance de l'appui ; plus loin, de plus beaux poissons. Quand il mord, un appui ferre ;
puis on tient le bouton pour ramener, et on lâche quand le fil rougit, sinon il casse.

## Cassable ou non
Un dessin a une seule règle, écrite dans `src/core/harvest.js`. Ce qui n'y est pas ne se casse pas (barques, ruches,
légumes, outils des habitants). De près, une étiquette dit le geste : « Casser », « Couper », « Fouiller ».
Cassé, l'objet laisse ses restes, sur lesquels on passe. Il repousse hors de la case où quelqu'un se tient.

## Le butin et le sac
Le butin saute, rebondit, puis vient à Quinquin quand il approche. Sac : 24 cases, 99 par case. Plein, le butin reste au
sol. Onglets : Récolte, Appâts, Prises, Trouvailles, Équipement. Les briques (la monnaie) sont comptées à part.
Le sac, les outils, les missions et les objets cassés sont gardés dans le navigateur.

## Où ça vit
| Fichier | Rôle |
|---|---|
| `src/core/items.js` | les objets, la seule liste |
| `src/core/harvest.js` | ce qui se casse, se coupe, se fouille, et ce que ça donne |
| `src/core/fish.js` | les poissons de chaque zone, et ce qui les attire |
| `src/core/satchel.js` | le sac : ranger, retirer, sauvegarder |
| `src/core/errands.js` | les dons du père et de Solange |
| `src/app/actions.js` | le déroulé des gestes |
| `src/app/angling.js` | la pêche |
| `src/app/loot.js` | le butin au sol, les éclats, les décors cassés |
| `src/app/satchel_view.js` | le sac et le bouton rapide à l'écran |
| `art/kit/action_poses.py`, `art/kit/figure_tools.py` | les poses et les outils tenus |
| `art/pieces/items.py`, `art/pieces/remains.py` | les objets, les restes |

Les règles de marche (`src/core/regles.js`) ne changent pas : le rejeu garde son empreinte.

## Pas dans ce lot
Les bestioles sauvages (aucune ne vit encore dans le monde), les marchands, les vêtements à porter.
