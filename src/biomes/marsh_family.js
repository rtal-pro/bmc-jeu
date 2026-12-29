  // src/biomes/marsh_family.js
  // La famille de Quinquin et le Minot, son rival (D62) : mêmes règles que les autres habitants (src/biomes/marsh_people.js).
  // Ce qu'ils disent pendant le prologue est dans src/core/prologue_lines.json.
  var MARSH_FAMILY = [
    {
      id: "papa", nom: "Papa", tenue: "marsh_father", light: false,
      schedule: [
        { from: 6, post: { door: "quinquin", dx: 1, dy: 1 }, lines: "work" },
        { from: 12, post: { map: "quinquin-bas", x: 8, y: 6 }, lines: "break" },
        { from: 14, post: { door: "quinquin", dx: 1, dy: 1 }, lines: "work" },
        { from: 20, post: { map: "quinquin-bas", x: 8, y: 6 }, lines: "evening" }
      ],
      lines: {
        work: [
          "« Pus tu lances loin, pus ch’est gros. Mais au bord, y a d’quo faire aussi. »",
          "« Quand l’fil y rougit, lâche ! Un poichon, cha s’fatigue. Un fil, cha casse. »",
          "« Un ver d’vase, cha s’trouve dins chés tas d’curage. Mets-le à t’n hameçon, tu verras. »"
        ],
        break: [
          "« Assis-te, min fiu. On minge, et après on r’tourne à l’iau. »",
          "« T’mère al dit qu’on sint l’poichon. Mi j’trouve point. »"
        ],
        evening: [
          "« L’nuit, ch’est l’heure d’chés anguilles. Et du sandre. »",
          "« T’tiote sœur, al dort. Fais point d’bruit. »"
        ]
      }
    },
    {
      id: "maman", nom: "Maman", tenue: "marsh_mother", light: false,
      schedule: [
        { from: 0, post: { map: "quinquin-bas", x: 5, y: 2 }, lines: "home" }
      ],
      lines: {
        home: [
          "« T’as mis tes bottes, min tiot ? L’marais, y pardonne point. »",
          "« T’tiote sœur, al va mieux. Mais y m’manque incore sept ingrédients pour l’guérir. »"
        ]
      }
    },
    {
      id: "grand-pere", nom: "Grand-père", tenue: "marsh_grandfather", light: false,
      schedule: [
        { from: 0, post: { map: "quinquin-bas", x: 9, y: 5 }, lines: "home" }
      ],
      lines: {
        home: [
          "« D’min temps, l’vieille mare, al soignait tout l’village. »",
          "« Eune bestiole, cha s’commande point. Cha s’mérite. »"
        ]
      }
    },
    {
      id: "grande-soeur", nom: "Grande sœur", tenue: "marsh_big_sister", light: false,
      schedule: [
        { from: 0, post: { map: "quinquin-bas", x: 2, y: 3 }, lines: "home" }
      ],
      lines: {
        home: [
          "« J’ai lu tout l’livre des plantes. Deux fois. »",
          "« L’grand arbre, y chuchote quand y a du vint. J’te jure ! »"
        ]
      }
    },
    {
      id: "petite-soeur", nom: "Petite sœur", tenue: "marsh_little_sister", light: false,
      schedule: [
        { from: 0, post: { map: "quinquin-haut", x: 7, y: 5 }, lines: "home" }
      ],
      lines: {
        home: [
          "« Quinquin… T’m’racontes chés bestioles que t’as vues ? »",
          "« J’ai moins caud à m’tête. Ch’est grâce à ti. »"
        ]
      }
    },
    {
      id: "minot", nom: "Le Minot", tenue: "marsh_minot", light: false,
      schedule: [
        { from: 7, post: { door: "minot", dx: 1, dy: 1 }, lines: "day" },
        { from: 20, post: { map: "minot-bas", x: 6, y: 4 }, lines: "home" }
      ],
      lines: {
        day: [
          "« Te v’là, ti. M’bestiole al est pus forte que l’tienne. »",
          "« J’m’intraîne tous les jours. Et ti, tu fais quo ? »"
        ],
        home: [
          "« Quo, t’intres comme cha chez les gins ? »",
          "« R’viens d’main. J’te battrai d’main. »"
        ]
      }
    }
  ];
