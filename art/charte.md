# Charte du village de la Côte d'Opale

Les règles que suit toute pièce dessinée du village (D12). Les valeurs exactes (couleurs, échelle,
direction de la lumière) vivent dans `art/kit/charter.py` et nulle part ailleurs : pour retoucher une
couleur partout, on change une ligne de ce fichier et on relance `python3 -I art/build.py`.

## Échelle et vue

- **32 points par case.** Le village existe en Pixel HD seulement.
- **Vue de dessus en trois quarts**, comme Pokémon Rubis : on voit le toit d'en haut et la façade sud de face.
  Un bâtiment cache ce qui est derrière lui (au nord). Un personnage passe derrière un toit.
- **L'image d'un bâtiment déborde vers le haut** de son emprise au sol. Le toit recouvre les cases situées
  derrière, comme dans Rubis.
- **Devant chaque façade, de la place pour le toit d'en face.** Entre le seuil d'une maison et la maison
  suivante au sud, il faut autant de rangées libres que le toit de celle-ci déborde (2 pour les blocs gris).
  Sinon le toit cache la porte et l'habitant du seuil. Le test `test_village_nothing_hidden_behind_roofs`
  (art/test_build.py) le vérifie sur la carte.

## Lumière

- **Elle vient du nord-ouest et d'en haut** (en haut à gauche de l'écran). Les toits et les dessus éclairés
  sont du côté gauche, l'ombre portée tombe en bas à droite.
- **La lumière est peinte dans la couleur.** Une façade sud est à contre-jour : on choisit sa couleur à la main,
  pour qu'elle reste claire et gaie.
- **Le relief accompagne chaque pièce** (une deuxième image, invisible) pour les variations : l'heure, les
  lampes, la météo. Il n'a aucun rôle tant que la preuve D11 n'est pas faite, au lot 2.

## Couleurs

- **Une rampe par matière**, de l'ombre à la lumière. Les ombres tirent vers le violet, les lumières vers le
  jaune : c'est ce qui rend les couleurs chatoyantes plutôt que grises.
- **Jamais de noir** :
  - un contour, c'est la couleur voisine assombrie ;
  - une ombre portée assombrit ce qu'elle couvre, en le refroidissant.
- **Une trame régulière** (motif de points 4 × 4) pour les dégradés lents : l'eau, les bandes mouillées.
  Jamais de bruit au hasard sur un aplat.

## Matières du village

| Matière | Rampe | Où |
|---|---|---|
| Brique flamande | `brick` | façades, pignons à gradins |
| Badigeon blanc | `whitewash` | façades peintes, encadrements, chaperons des gradins |
| Goudron | `tar` | soubassement noir des maisons de pêcheurs |
| Tuile flamande | `roof_tile` | toits rouges |
| Ardoise, tuile vernissée | `slate`, `glazed` | toits sombres, à reflets |
| Volets | `shutter_blue`, `shutter_green`, `shutter_red` | volets, portes |
| Pavé de grès | `cobble` | rues et place |
| Craie, grès, herbe, sable, mer… | les rampes des essais | paysage |

## L'eau

On dessine d'abord le fond (sable, galets, algues). On l'assombrit ensuite selon la profondeur, différemment
pour le rouge, le vert et le bleu : c'est l'absorption. Enfin, on ramène le résultat à la palette `sea`, avec la
trame. Le bord de l'eau porte :

- une ligne claire d'un point (le contact) ;
- de l'écume en traits ;
- une ombre portée par la berge.
