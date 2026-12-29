  // src/biomes/marsh_fishers.js
  // Les trois pêcheurs des pontons (D63), ceux des fiches de Rodolphe : mêmes règles que les autres habitants (src/biomes/marsh_people.js).
  var MARSH_FISHERS = [
    {
      id: "pecheur-1", nom: "Le pêcheur du ponton est", tenue: "marsh_fisher_1", light: true,
      schedule: [
        { from: 6, post: { landmark: "ponton-est", dx: 0, dy: 0 }, lines: "day" },
        { from: 20, post: { landmark: "ponton-est", dx: 0, dy: 0 }, lines: "evening" }
      ],
      lines: {
        day: [
          "« Chut… Parle point trop fort. Y m’intindent, là-d’sous. »",
          "« L’perche, ch’est par ichi. L’épinoche, al est au nord, passé l’moulin. L’brochet, y s’muche au sud. »"
        ],
        evening: [
          "« L’soir, cha mord mieux. Mais faut avoir l’patience. »",
          "« Rinte point trop tard, min tiot. Mi, j’ai l’habitude. »"
        ]
      }
    },
    {
      id: "pecheur-2", nom: "La pêcheuse du ponton nord", tenue: "marsh_fisher_2", light: true,
      schedule: [
        { from: 6, post: { landmark: "ponton-nord", dx: 0, dy: 0 }, lines: "day" },
        { from: 20, post: { landmark: "ponton-nord", dx: 0, dy: 0 }, lines: "evening" }
      ],
      lines: {
        day: [
          "« Mi, j’pêche à l’épuisette. L’canne, ch’est pour chés gins qui sont pressés d’attinde. »",
          "« Y a des nuits, in vot passer eune drôle d’ombre, au fond. J’te jure. »"
        ],
        evening: [
          "« R’garde l’iau, quand al dort. Al raconte des histoires. »",
          "« T’as point peur du noir, ti ? Bon signe. »"
        ]
      }
    },
    {
      id: "pecheur-3", nom: "Le pêcheur du ponton sud", tenue: "marsh_fisher_3", light: true,
      schedule: [
        { from: 6, post: { landmark: "ponton-sud", dx: 0, dy: 0 }, lines: "day" },
        { from: 20, post: { landmark: "ponton-sud", dx: 0, dy: 0 }, lines: "evening" }
      ],
      lines: {
        day: [
          "« Un jour, j’ai r’monté eune botte. L’lindemain, j’ai r’monté l’aute. A sont point d’la même taille. »",
          "« L’marais, y rind toudis cha qu’in y perd. Faut juste attinde. »"
        ],
        evening: [
          "« Y fait frais, à ch’t’heure. Heureus’mint qu’j’ai m’caban. »",
          "« Allez, eune dernière ligne, et j’y vas. J’dis cha tous les soirs. »"
        ]
      }
    }
  ];
