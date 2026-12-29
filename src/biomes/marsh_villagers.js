  // src/biomes/marsh_villagers.js
  // Les habitants des fiches de quête de Rodolphe qui n'étaient pas au village (D65) : mêmes règles que les autres (src/biomes/marsh_people.js).
  var MARSH_VILLAGERS = [
    {
      id: "habitant-4", nom: "Le caïd des marais", tenue: "marsh_villager_4", light: false,
      schedule: [
        { from: 9, post: { landmark: "place", dx: 5, dy: 1 }, lines: "day" },
        { from: 19, post: { landmark: "place", dx: 5, dy: 1 }, lines: "evening" },
        { from: 22, post: null }
      ],
      lines: {
        day: [
          "« Quo qu’te r’gardes ? T’as jamais vu un caïd ? »",
          "« Ichi, tout l’monde y sait qui qu’ch’est l’pus fort. Et ch’est point l’Minot ! »"
        ],
        evening: [
          "« M’mère, al veut qu’j’rinte pour l’soupe. Dis-l’ point à personne, hein. »",
          "« Un caïd, cha dort jamais. Bon… un tiot peu. »"
        ]
      }
    }
  ];
