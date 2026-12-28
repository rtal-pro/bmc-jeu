# Le thème du marais : recherche et partition

*26/12/2026. Demande de Rodolphe : une musique dans l'esprit de Pokémon, avec les mêmes codes. État : **maquette à
écouter**, pas branchée dans le jeu.*

## Ce qui a été mesuré

Douze morceaux de Pokémon Rouge/Bleu, lus dans le désassemblage public du jeu (`pret/pokered`, `audio/music/`), pas
dans des articles : Bourg Palette, Routes 1, 3 et 4 (noms de fichiers `routes1`, `routes3`, `routes4`), Centre
Pokémon, `cities1`, `cities2`, Céladopole, Carmin sur Mer, Cramois'Île, le labo, le surf. Notes et rythmes sont exacts. Les **accords
sont devinés par un programme** toutes les deux noires : leurs comptes donnent une tendance, pas une vérité.

| Code | Ce que disent les partitions | Dans notre thème |
|---|---|---|
| Vitesse | 120 à 137 noires par minute | 122 (jour), 126 (console), 88 (nuit) |
| Longueur | boucles de 12 à 18 mesures, 32 pour `cities1` | 32 mesures, environ une minute |
| Gamme | majeure, presque sans note étrangère (moins de 1 % du temps dans 9 morceaux sur 12) | fa majeur |
| La couleur ♭VII | la seule note étrangère qui compte : 11,8 % dans `routes3`, 6,7 % à Céladopole, 3,4 % dans `routes4` | mi♭ dans C |
| Cadence plagale (IV → I) | 6 retours à la tonique sur 74, contre 19 par V → I. Elle vit surtout en **balancement** I–IV, à Céladopole | balancement dans A, vraie cadence à la fin de A′ |
| Voix | trois : mélodie, deuxième voix, basse. La deuxième voix est un chant, pas un remplissage | contre-chant écrit à la main dans A et A′ |
| Arpège | en croches régulières (deuxième moitié de Bourg Palette, basse de Céladopole) | deuxième voix de B et C, harpe |
| Rythme | basse de Bourg Palette : 6+6+4 doubles croches, soit 3+3+2 | basse de A |
| Mélodie | 48 à 80 % de notes voisines | 51 % |

L'emprunt mineur (si♭ mineur, avant la fin de B et de C) est **mon ajout** : les morceaux mesurés ne l'emploient presque pas.

## Sources

- Partitions : <https://github.com/pret/pokered/tree/master/audio/music>
- ♭VII dans l'écran-titre et l'arène : <https://splice.com/blog/pokemon-most-important-chord-progression/>
- Contrepoint et 3+3+2 dans les combats : <https://jasonyu.me/pokemon-battle/>
- Vitesses, et rôle des trois canaux : <https://www.nayuki.io/page/transcription-of-pokemon-game-boy-music>
- Non lu (accès refusé) : la thèse de la CUNY sur la « flex voice » de la Game Boy.

## Originalité

La mélodie est neuve. Comparée note à note (écarts et rythmes) aux 16 fichiers téléchargés, sa plus longue suite commune
est de 6 notes, avec une ligne de basse de `cities1`.

## Où ça vit

| Fichier | Contenu |
|---|---|
| `src/musique/theme_marais.js` | la partition : c'est là qu'on change une note |
| `src/musique/orchestre.js` | les instruments, fabriqués par calcul (aucun fichier son), et les trois habillages |
| `src/musique/ecoute.html` | la page d'écoute |
| `outils/assembler_musique.py` | l'assemblage : `python3 -I outils/assembler_musique.py` → `dist/musique-ecoute.html` |

Rien n'est dans `src/ordre.json` : le jeu ne change pas tant que Rodolphe n'a pas validé à l'oreille.
