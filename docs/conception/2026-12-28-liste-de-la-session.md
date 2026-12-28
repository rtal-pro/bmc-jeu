# Ce qu'on met en place — la liste de Rodolphe

Validée par Rodolphe le 28/12/2026 (« Ok, c'est bon »). Détail des bestioles et des appâts : `2026-12-28-bestioles-sauvages.md`.

## La règle qui vaut partout
**L'inventaire et le combat sont absolument identiques à ses écrans** (direction artistique, mise en page, animations). On reprend ses
fichiers (code, styles, images), on ne les redessine pas ; on compare ensuite nos captures aux siennes.
- Inventaire : `zone 1/BMC, les écrans du jeu (2).zip`.
- Combat : le labo V18, « ANIMATION ET MOTEUR DE COMBAT » (copié dans `maquettes/labo-combat-v18/`).
- Pêche et gestes : `zone 1/BMC_Quinquin_Peche_V03.zip`. Objets : `BMC_Objets_Carte_V01.zip`.

## Les étapes
- [x] Le zonage des 21 bestioles (66 zones), l'outil pour placer les objets, les règles des appâts.
- [x] 1. **Les objets cachés dans des choses à casser.** Chaque objet est caché à l'endroit précis où Rodolphe l'a posé, jamais visible par
  terre. Posé sur un décor, ce décor devient cassable, quel qu'il soit ; sur un sol vide, on ajoute de quoi casser. Canne, épuisette
  ou pied : l'objet tremble, éclate, l'item saute vers Quinquin. Base : `actions-quinquin`. L'outil de placement accepte les décors.
- [x] 2. **Les bestioles sur la carte** : visibles, cachées dans les fourrés, ou en ombre dans l'eau. Chauvelune la nuit.
- [x] 3. **Les appâts**, posés ou lancés.
- [x] 4. **La rencontre**, toujours engagée par le joueur : Observer, Caresser, Nourrir, Épuisette, Combattre, Quitter.
- [x] 5. **La capture** : la pêche V03, l'épuisette.
- [x] 6. **Le combat** : l'écran de la V18, puis la capture en combat.
- [x] 7. **Le sac** : ses 42 objets et son écran d'inventaire, à la place du sac provisoire d'`actions-quinquin`.
- [ ] 8. **L'assemblage** des trois sessions dans le jeu, après validation sur captures.
