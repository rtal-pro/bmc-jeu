# BMC — Progression V07

Le seuil d’XP augmente à partir du passage du niveau 20 au niveau 21. Les gains par victoire restent ceux de la V06.

## Barème

La bestiole de Quinquin gagne 35 + 5 × (niveau adverse − 1) XP par victoire. Les autres bestioles de Quinquin ne gagnent rien. Une défaite ou une égalité rapporte 0 XP.

Pour passer du niveau N au suivant, il faut accumuler
- 100 + 20 × (N − 1) XP du niveau 1 au niveau 19 inclus,
- (N + 5)² XP du niveau 20 au niveau 49 inclus.

Au niveau 50, la progression s’arrête. L’XP en surplus est reportée d’un niveau au suivant jusqu’à ce plafond. La dernière victoire ne crédite que les points encore nécessaires.

| Niveau de départ | Seuil V06 | Seuil V07 | Gain à niveau égal | Victoires depuis 0 XP en V07 |
|---|---:|---:|---:|---:|
| 1 | 100 | 100 | 35 | 3 |
| 19 | 460 | 460 | 125 | 4 |
| 20 | 480 | 625 | 130 | 5 |
| 25 | 580 | 900 | 155 | 6 |
| 30 | 680 | 1 225 | 180 | 7 |
| 35 | 780 | 1 600 | 205 | 8 |
| 40 | 880 | 2 025 | 230 | 9 |
| 45 | 980 | 2 500 | 255 | 10 |
| 49 | 1 060 | 2 916 | 275 | 11 |

Pour tester le rythme, ouvre Stats avant le combat et laisse le niveau du Minot sur Auto. En partant du niveau 20 à 0 XP, il faut 232 victoires pour atteindre le niveau 50, contre 115 en V06. Ce total tient compte des reports. En mode manuel, le niveau du Minot détermine le gain et celui de ta bestiole détermine le seuil.

## Sauvegarde

La V07 utilise sa propre sauvegarde. Lors du premier lancement, si la sauvegarde V06 est accessible dans le même espace de stockage, elle reprend les niveaux et les points d’XP de chaque bestiole. La proportion remplie de la jauge peut diminuer puisque le seuil augmente. Le stockage des fichiers locaux peut dépendre de leur chemin et du profil de navigateur. Si le stockage est bloqué, la progression dure le temps de la session.

## Périmètre et tests

Les six caractéristiques conservent leur progression V06. Les affinités restent celles de la V05. Le laboratoire reste en 1 contre 1, avec sélection directe des formes du registre initial. Les quatre évolutions exclusives de la V15 reprennent le niveau et l’XP de leur forme de départ au sein de l’équipe.

Dans le dossier sources, lance les commandes suivantes avec Node.js.

- `node test-seuils.cjs` vérifie les seuils, les gains des niveaux 1 à 49 contre les 50 niveaux adverses et le trajet 20 à 50.
- `node test-progression.cjs` simule 178 929 duels et vérifie les caractéristiques, les récompenses et le plafond.
- `node test-affinites.cjs` vérifie les 81 interactions et simule 19 881 duels.

- `node test-minot.cjs` vérifie les 12 paires, les accès et les évolutions après capture ou adoption.
