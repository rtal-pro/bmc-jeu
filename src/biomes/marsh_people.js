  // src/biomes/marsh_people.js
  // Les habitants du marais (lot 9, D35) : la distribution, seul endroit qui dit qui est qui, sa tenue (un personnage
  // peint, art/pieces/marsh_characters.py), son emploi du temps et ses répliques. Le moteur est src/core/residents.js ;
  // le vérificateur des cartes refuse un poste mal placé (src/core/resident_posts.js).
  //
  // Un emploi du temps est une liste triée de { from: heure, post, lines } lue en boucle sur la journée : avant la
  // première heure, c'est la dernière entrée qui vaut. post null : l'habitant n'est pas dans le monde (chez lui, on ne
  // le voit jamais). Un poste se nomme :
  //   { map: "<intérieur>", x, y }       une case d'un intérieur ;
  //   { door: "<maison>", dx, dy }        à côté de la porte de cette maison, dehors (dy 1 : sur la rue) ;
  //   { landmark: "<repère>", dx, dy }    près d'un repère de la carte : porte-ouest, porte-potagers, porte-marais,
  //                                       porte-eau, place, cabane-garde, potager-0 … potager-5 (art/maps/landmarks.py).
  // lines nomme la liste de répliques de l'entrée (deux à quatre, en ch'ti qui se lit sans dictionnaire) ; une quête
  // pourra plus tard les remplacer, d'où l'identifiant stable de chacun. light : une lumière le suit la nuit.
  var MARSH_PEOPLE = [
    {
      id: "abbe-dewitte", nom: "L’abbé Dewitte", tenue: "marsh_priest", light: false,
      schedule: [
        { from: 6, post: { map: "chapelle-bas", x: 5, y: 2 }, lines: "work" },
        { from: 12, post: { door: "chapelle", dx: 1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "chapelle-bas", x: 5, y: 2 }, lines: "work" },
        { from: 18, post: { map: "chapelle-bas", x: 5, y: 2 }, lines: "evening" },
        { from: 22, post: null }
      ],
      lines: {
        work: [
          "« Bonjour, min fiu. Intre, ch’est l’maison du bon Dieu : al est à tout l’monde. »",
          "« J’cire chés bancs, j’change chés cierges… Un curé, ch’est point qu’des sermons, hein. »",
          "« Dimanche, ch’est la messe ed’ dix heures. Et après, tout l’monde file au Poney Fringant. J’fais semblant d’point l’savoir. »"
        ],
        break: [
          "« Un tiot peu d’soleil su’ min parvis, cha fait du bien à l’âme. »",
          "« Chés gins du marais, y causent pus à leurs choux qu’au bon Dieu. Mais j’leur pardonne. »"
        ],
        evening: [
          "« J’ferme point tout d’suite. Y a toujours quéqu’un qui vient allumer eune bougie, l’soir. »",
          "« Allez, rinte à t’maison, min gamin. La nuit, al tombe vite su’ l’marais. »"
        ]
      }
    },
    {
      id: "m-delattre", nom: "M. Delattre, l’instituteur", tenue: "marsh_teacher", light: false,
      schedule: [
        { from: 7, post: { map: "ecole-bas", x: 3, y: 1 }, lines: "work" },
        { from: 12, post: { door: "ecole", dx: -1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "ecole-bas", x: 3, y: 1 }, lines: "work" },
        { from: 18, post: { door: "ecole", dx: -1, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        work: [
          "« Chut ! On est in classe, ichi. Assis-te et acoute, cha t’fra point d’mal. »",
          "« Aujourd’hui, ch’est la géographie : l’Aa, chés watergangs et la mer du Nord. »",
          "« Ech maître, y parle point patois dins s’classe… Sauf quand y s’fâche ! »"
        ],
        break: [
          "« La récré, ch’est sacré. Même pour ech maître. »",
          "« Chés tiots, y m’usent… Mais j’les aime bien, va. »"
        ],
        evening: [
          "« J’corrige chés cahiers. Y en a un qui a écrit “chou-fleur” avec un X. »",
          "« Bonne soirée, min gamin. Et fais tes devoirs, hein ! »"
        ]
      }
    },
    {
      id: "titine", nom: "Titine", tenue: "marsh_pupil_titine", light: false,
      schedule: [
        { from: 8, post: { map: "ecole-bas", x: 2, y: 5 }, lines: "school" },
        { from: 12, post: { door: "ecole", dx: 1, dy: 2 }, lines: "break" },
        { from: 14, post: { map: "ecole-bas", x: 2, y: 5 }, lines: "school" },
        { from: 16.5, post: { landmark: "place", dx: -2, dy: 0 }, lines: "square" },
        { from: 18, post: null }
      ],
      lines: {
        school: [
          "« J’ai point fini m’dictée… Tu m’souffles ? »",
          "« Ech maître, y dit qu’j’écris comme eune poule. Ch’est point vrai, hein ? »"
        ],
        break: [
          "« À midi, j’ai eune tartine d’maroilles. Cha sint fort, mais ch’est bon ! »",
          "« On joue à cat ! Ch’est ti qui l’es ! »"
        ],
        square: [
          "« Après l’école, on vient tourner autour d’la fontaine. »",
          "« Ichi, pour la ducasse, y a des manèges. Et des gaufres ! »"
        ]
      }
    },
    {
      id: "momo", nom: "Momo", tenue: "marsh_pupil_momo", light: false,
      schedule: [
        { from: 8, post: { map: "ecole-bas", x: 5, y: 5 }, lines: "school" },
        { from: 12, post: { door: "ecole", dx: 3, dy: 2 }, lines: "break" },
        { from: 14, post: { map: "ecole-bas", x: 5, y: 5 }, lines: "school" },
        { from: 16.5, post: { landmark: "place", dx: 1, dy: 1 }, lines: "square" },
        { from: 18, post: null }
      ],
      lines: {
        school: [
          "« Chut… J’ai muché eune guernouille dins l’pupitre d’Lulu. »",
          "« Quand j’s’rai grand, j’frai des bacôves, comme Albert. »"
        ],
        break: [
          "« T’as vu min béret ? Ch’est min pépère qui m’l’a donné. »",
          "« J’ai faim. Ch’est quo, l’manger, à midi, chez ti ? »"
        ],
        square: [
          "« J’parie qu’j’saute pus loin qu’ti par-d’sus l’watergang ! »",
          "« On a l’droit d’traîner jusqu’à six heures. Après, ch’est la soupe. »"
        ]
      }
    },
    {
      id: "lulu", nom: "Lulu", tenue: "marsh_pupil_lulu", light: false,
      schedule: [
        { from: 8, post: { map: "ecole-bas", x: 3, y: 7 }, lines: "school" },
        { from: 12, post: { door: "ecole", dx: 0, dy: 3 }, lines: "break" },
        { from: 14, post: { map: "ecole-bas", x: 3, y: 7 }, lines: "school" },
        { from: 16.5, post: { landmark: "place", dx: 3, dy: -1 }, lines: "square" },
        { from: 18, post: null }
      ],
      lines: {
        school: [
          "« Ch’est Momo qui a mis eune guernouille dins m’pupitre ! J’le dirai au maître ! »",
          "« J’connais tous chés départements par cœur. L’Pas-de-Calais : soixante-deux ! »"
        ],
        break: [
          "« À midi, j’mange chez m’mémère. Al fait des frites à la graisse ed’ bœuf. »",
          "« Tu viens jouer à la marelle ? »"
        ],
        square: [
          "« J’compte chés pièces dins la fontaine. Y en a eune toute dorée ! »",
          "« Quand la cloche al sonne six heures, faut rintrer. »"
        ]
      }
    },
    {
      id: "m-wattel", nom: "M. Wattel, le maire", tenue: "marsh_mayor", light: false,
      schedule: [
        { from: 8, post: { map: "mairie-bas", x: 6, y: 1 }, lines: "work" },
        { from: 12, post: { door: "mairie", dx: 1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "mairie-bas", x: 6, y: 1 }, lines: "work" },
        { from: 18, post: { map: "estaminet-bas", x: 1, y: 4 }, lines: "evening" },
        { from: 22, post: null }
      ],
      lines: {
        work: [
          "« Bienvenue à la mairie, min gamin. Ichi, ch’est la République, mais on cause ch’ti quand même. »",
          "« J’signe, j’tamponne, j’signe… Un maire, ch’est eune machine à tampons. »",
          "« L’année prochaine, j’veux un pont neuf su’ l’grand watergang. Si l’budget y veut bien. »"
        ],
        break: [
          "« Un maire, y doit s’montrer. Alors j’me montre, su’ l’pas d’min porte. »",
          "« Bonjour, bonjour ! N’oublie point d’voter pour mi, quand t’s’ras grand. »"
        ],
        evening: [
          "« Ichi, au Poney Fringant, j’sus point l’maire. J’sus Wattel, ch’est tout. »",
          "« Eune bistoule, Jojo ! Et pour l’gamin, un sirop d’grenadine. »"
        ]
      }
    },
    {
      id: "ginette", nom: "Ginette, l’épicière", tenue: "marsh_grocer", light: false,
      schedule: [
        { from: 6, post: { map: "epicerie-bas", x: 4, y: 3 }, lines: "work" },
        { from: 12, post: { door: "epicerie", dx: 1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "epicerie-bas", x: 4, y: 3 }, lines: "work" },
        { from: 18, post: { door: "epicerie", dx: 1, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        work: [
          "« Bonjour min gamin ! Ch’est pour quoi ? Des chicons, eune boîte ed’ sardines ? »",
          "« J’ai d’tout, ichi : du café, du maroilles, du sucre, des lacets… Et les nouvelles du village, gratis. »",
          "« Fais attintion à la marche in sortant, al est traîtresse. »"
        ],
        break: [
          "« J’ferme intre midi et deux. Même chés épicières, y mangent. »",
          "« T’as vu l’ciel ? Y va dracher, ch’est sûr. J’sins cha dins mes genoux. »"
        ],
        evening: [
          "« La journée, al est finie. Mes pieds, y n’in peuvent pus. »",
          "« Si t’as besoin d’quéqu’chose, reviens d’main. À c’t’heure, ch’est fermé. »"
        ]
      }
    },
    {
      id: "gaston", nom: "Gaston, le charron", tenue: "marsh_wheelwright", light: false,
      schedule: [
        { from: 6, post: { map: "atelier-bas", x: 5, y: 3 }, lines: "work" },
        { from: 12, post: { door: "atelier", dx: -1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "atelier-bas", x: 5, y: 3 }, lines: "work" },
        { from: 18, post: { map: "estaminet-bas", x: 3, y: 4 }, lines: "evening" },
        { from: 22, post: null }
      ],
      lines: {
        work: [
          "« Attintion, min gamin, cha brûle ! Reste derrière, qu’j’tape ech fer. »",
          "« Eune roue d’carette, ch’est du chêne, du frêne et du fer. Et d’la sueur. »",
          "« Fernand ! Ramène-mi l’grand marteau ! … Y m’acoute jamais, ch’ti-là. »"
        ],
        break: [
          "« Ouf. Un tiot peu d’air après la forge, ch’est l’paradis. »",
          "« Fernand, y apprind vite. Mais y cause trop. »"
        ],
        evening: [
          "« À c’t’heure, j’pose ech marteau et j’prinds eune bière. Ch’est mérité. »",
          "« Jojo, y sert la meilleure bière du marais. Mais l’dis point aux autes. »"
        ]
      }
    },
    {
      id: "fernand", nom: "Fernand, l’apprenti", tenue: "marsh_apprentice", light: false,
      schedule: [
        { from: 7, post: { map: "atelier-bas", x: 7, y: 5 }, lines: "work" },
        { from: 12, post: { door: "atelier", dx: 2, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "atelier-bas", x: 7, y: 5 }, lines: "work" },
        { from: 18, post: { door: "atelier", dx: 2, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        work: [
          "« J’sus l’apprenti d’Gaston. Pour l’instant, j’balie surtout. »",
          "« Un jour, ch’est mi qui frai chés roues. Les pus belles d’tout l’Audomarois ! »"
        ],
        break: [
          "« Gaston, y crie fort, mais y est brave. Y m’a appris à forger un clou, hier. »",
          "« Mes mains, al sont toutes noires. M’mère al va incore râler. »"
        ],
        evening: [
          "« J’ai fini m’journée ! J’sus mort ed’ fatigue. »",
          "« T’sais siffler avec eune feuille ed’ roseau ? Mi, oui. »"
        ]
      }
    },
    {
      id: "dede", nom: "Dédé, le boulanger", tenue: "marsh_baker", light: false,
      schedule: [
        { from: 3, post: { map: "boulangerie-bas", x: 1, y: 2 }, lines: "oven" },
        { from: 7, post: { map: "boulangerie-bas", x: 4, y: 3 }, lines: "shop" },
        { from: 11, post: null },
        { from: 17, post: { door: "boulangerie", dx: 1, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        oven: [
          "« Chut, la pâte al lève. Faut point la réveiller. »",
          "« J’sus d’bout d’puis trois heures. L’four, y attind point. »",
          "« Sins-mi cha : du pain tout caud. Rien qu’l’odeur, cha nourrit. »"
        ],
        shop: [
          "« Eune baguette ? Un pain d’campagne ? Ou eune tarte au chuc, min gamin ? »",
          "« La tarte au chuc, ch’est la recette ed’ min grand-père. J’la donnerai à personne. »",
          "« Pus d’pain après onze heures : après, j’dors ! »"
        ],
        evening: [
          "« J’prinds l’frais avant d’aller m’coucher. D’main, ch’est trois heures, comme toudis. »",
          "« Les gins, y croient qu’chés boulangers y dorment jamais. Y ont presque raison. »"
        ]
      }
    },
    {
      id: "jojo", nom: "Jojo, le patron", tenue: "marsh_innkeeper", light: false,
      schedule: [
        { from: 0, post: null },
        { from: 12, post: { map: "estaminet-bas", x: 1, y: 2 }, lines: "work" },
        { from: 18, post: { map: "estaminet-bas", x: 1, y: 2 }, lines: "evening" }
      ],
      lines: {
        work: [
          "« Intre, min gamin ! Ichi, ch’est l’Poney Fringant : on boit, on cause, on joue aux fléchettes. »",
          "« Pour ti, ch’est un sirop d’grenadine. La bière, ch’est quand t’auras d’la moustache. »",
          "« L’après-midi, ch’est calme. Ch’est l’soir qu’cha cante. »"
        ],
        evening: [
          "« Ch’soir, tout l’monde est là. Ch’est cha, la vie d’un estaminet. »",
          "« Eune bistoule, ch’est du café avec eune goutte. Eune tiote goutte. Bon, eune goutte. »",
          "« Si t’veux connaître chés histoires du marais, assis-te et acoute. »"
        ]
      }
    },
    {
      id: "raymonde", nom: "Raymonde, la postière", tenue: "marsh_postwoman", light: false,
      schedule: [
        { from: 7, post: { map: "poste-bas", x: 3, y: 3 }, lines: "work" },
        { from: 12, post: { door: "poste", dx: -1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "poste-bas", x: 3, y: 3 }, lines: "work" },
        { from: 18, post: { door: "poste", dx: -1, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        work: [
          "« Bonjour ! Eune lettre, un colis ? Ou t’viens juste vir chés timbres ? »",
          "« J’connais l’adresse ed’ tout l’monde dins l’marais. Même chés canards. »",
          "« Au marais, l’courrier y va in barque. Ch’est point pus lint, ch’est pus joli. »"
        ],
        break: [
          "« J’ai distribué tout l’courrier d’la matinée. Mes mollets, y s’in souviennent. »",
          "« Y a des gins qui m’écrivent rien qu’pour qu’j’passe les vir. Cha m’fait plaisir. »"
        ],
        evening: [
          "« Ch’est l’heure ed’ fermer l’guichet. Chés lettres, al attindront d’main. »",
          "« Bonne soirée, min gamin. Et si t’écris eune lettre, mets un timbre, hein ! »"
        ]
      }
    },
    {
      id: "memere-germaine", nom: "Mémère Germaine", tenue: "marsh_herbalist", light: false,
      schedule: [
        { from: 7, post: { map: "herboristerie-bas", x: 1, y: 2 }, lines: "work" },
        { from: 12, post: { door: "herboristerie", dx: 1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "herboristerie-bas", x: 1, y: 2 }, lines: "work" },
        { from: 18, post: { door: "herboristerie", dx: 1, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        work: [
          "« Approche, min tiot. T’as mal au vinte ? J’ai eune tisane pour cha. »",
          "« Chés plantes du marais, al soignent tout. Sauf la bêtise. »",
          "« La minthe d’iau, ch’est pour la digestion. L’ortie, ch’est pour chés ch’veux. »"
        ],
        break: [
          "« À m’n âge, on s’assied dès qu’y a un rayon d’soleil. »",
          "« Ichi, j’vois passer tout l’monde. J’sais tout, mais j’dis rien. Ou presque. »"
        ],
        evening: [
          "« L’soir, j’mets mes herbes à sécher. Ch’est l’moment où al sintent l’meilleur. »",
          "« Va t’coucher, min tiot. L’sommeil, ch’est l’meilleur des remèdes. »"
        ]
      }
    },
    {
      id: "roger", nom: "Roger, le fumeur d’anguilles", tenue: "marsh_smoker", light: false,
      schedule: [
        { from: 6, post: { map: "fumoir-bas", x: 4, y: 3 }, lines: "work" },
        { from: 12, post: { door: "fumoir", dx: 1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "fumoir-bas", x: 4, y: 3 }, lines: "work" },
        { from: 18, post: { map: "estaminet-bas", x: 1, y: 7 }, lines: "evening" },
        { from: 22, post: null }
      ],
      lines: {
        work: [
          "« Sins-mi cha : d’l’anguille fumée au bos d’hêtre. Y a rien d’meilleur. »",
          "« Ech fumoir, faut l’surveiller comme du lait su’ l’feu. »",
          "« Chés anguilles, al viennent du marais. On les prind la nuit, à la nasse. »"
        ],
        break: [
          "« J’sins la fumée d’la tête aux pieds. M’femme al dit qu’j’sus un hareng. »",
          "« Assis-te un tiot peu. Ch’est point tous les jours qu’on a d’la compagnie. »"
        ],
        evening: [
          "« Eune bière, eune partie d’fléchettes, et j’sus l’pus heureux des hommes. »",
          "« Wattel, y triche aux fléchettes. Mais ch’est l’maire, alors on dit rien. »"
        ]
      }
    },
    {
      id: "maurice", nom: "Maurice, le maraîcher", tenue: "marsh_farmer", light: false,
      schedule: [
        { from: 6, post: { landmark: "potager-3", dx: 0, dy: 0 }, lines: "work" },
        { from: 12, post: { door: "maraicher", dx: 1, dy: 1 }, lines: "break" },
        { from: 14, post: { landmark: "potager-3", dx: 0, dy: 0 }, lines: "work" },
        { from: 18, post: { door: "maraicher", dx: 1, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        work: [
          "« Chés choux-fleurs ed’ Saint-Omer, y n’a point d’pareils. Ch’est l’iau du marais qui fait cha. »",
          "« Ichi, on bine, on sème, on arrose… Et on prie qu’y drache point trop. »",
          "« Chés légumes, y partent in bacôve jusqu’au marché. Par l’iau, ch’est l’pus court. »"
        ],
        break: [
          "« Huguette, al fait eune soupe aux poireaux qu’on s’in lèche les doigts. »",
          "« Un maraîcher, ch’est d’bout avec l’soleil, et couché avec li. »"
        ],
        evening: [
          "« La terre, al est bonne, ch’t’année. On aura des poireaux gros comme min bras. »",
          "« À c’t’heure, j’compte chés cageots pour d’main. »"
        ]
      }
    },
    {
      id: "huguette", nom: "Huguette, la maraîchère", tenue: "marsh_farmer_wife", light: false,
      schedule: [
        { from: 6, post: { landmark: "potager-1", dx: 0, dy: 0 }, lines: "work" },
        { from: 12, post: { door: "maraicher", dx: -1, dy: 1 }, lines: "break" },
        { from: 14, post: { landmark: "potager-1", dx: 0, dy: 0 }, lines: "work" },
        { from: 18, post: { door: "maraicher", dx: -1, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        work: [
          "« Mes salades, al poussent mieux qu’chés mauvaises herbes. Ch’est déjà cha. »",
          "« Fais attintion où t’marches, min gamin : ch’est des carottes, là-d’sous ! »"
        ],
        break: [
          "« Maurice, y croit qu’ch’est li qui fait pousser chés choux. Ch’est mi, hein. »",
          "« Eune bonne soupe, du pain, du burre : ch’est tout c’qu’y faut. »"
        ],
        evening: [
          "« Ch’soir, on épluche chés poireaux. Y in a pour eune armée ! »",
          "« Bonne nuit, min gamin. Et mange tes légumes ! »"
        ]
      }
    },
    {
      id: "albert", nom: "Albert, faiseur de bacôves", tenue: "marsh_boatwright", light: false,
      schedule: [
        { from: 6, post: { map: "chantier-bas", x: 6, y: 5 }, lines: "work" },
        { from: 12, post: { door: "chantier", dx: 1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "chantier-bas", x: 6, y: 5 }, lines: "work" },
        { from: 18, post: { door: "chantier", dx: 1, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        work: [
          "« Eune bacôve, ch’est eune barque à fond plat. Pour chés légumes, chés vaques, et même chés mariés ! »",
          "« L’chêne, faut l’cauffer à la vapeur pour qu’y plie. Sinon, y casse. »",
          "« Chés escutes, chés bacôves… J’les fais toutes à la main, comme min père. »"
        ],
        break: [
          "« Respire-mi cha : l’goudron et l’bos frais. Ch’est l’meilleur parfum du monde. »",
          "« Eune bonne barque, al dure chinquante ans. Si on la soigne. »"
        ],
        evening: [
          "« D’main, j’mets eune bacôve à l’iau. S’y a point d’fuite, j’paie eune tournée. »",
          "« La nuit, j’intinds chés barques craquer dins l’watergang. Ch’est comme eune canchon. »"
        ]
      }
    },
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
      id: "solange", nom: "Solange, la soigneuse", tenue: "marsh_bird_keeper", light: false,
      schedule: [
        { from: 6, post: { map: "refuge-bas", x: 3, y: 2 }, lines: "work" },
        { from: 12, post: { door: "refuge", dx: 1, dy: 1 }, lines: "break" },
        { from: 14, post: { map: "refuge-bas", x: 3, y: 2 }, lines: "work" },
        { from: 18, post: { door: "refuge", dx: 1, dy: 1 }, lines: "evening" },
        { from: 20, post: null }
      ],
      lines: {
        work: [
          "« Douchemint, min gamin ! Ichi, y a des oiseaux qui s’reposent. »",
          "« Un héron avec eune patte cassée. J’l’ai soigné : y r’part d’main. »",
          "« Chés canards du marais, y m’connaissent tous. Y vienn’tent minger dins m’main. »"
        ],
        break: [
          "« J’ai d’la plume partout. Même dins mes ch’veux. »",
          "« L’marais, ch’est un grand nid. Faut point l’déranger. »"
        ],
        evening: [
          "« La nuit, j’veille chés tiots oiseaux. Y ont peur du noir, comme nous autes. »",
          "« Acoute… Ch’est l’butor. On l’intind, mais on l’vot jamais. »"
        ]
      }
    },
    {
      id: "pepere-marcel", nom: "Pépère Marcel", tenue: "marsh_old_marcel", light: false,
      schedule: [
        { from: 7, post: { map: "habitant-bas", x: 2, y: 3 }, lines: "home" },
        { from: 12, post: { door: "habitant", dx: -1, dy: 1 }, lines: "break" },
        { from: 14, post: { landmark: "place", dx: -3, dy: 2 }, lines: "square" },
        { from: 18, post: { map: "estaminet-bas", x: 6, y: 4 }, lines: "evening" },
        { from: 22, post: null }
      ],
      lines: {
        home: [
          "« Intre, intre ! Ch’est point souvint qu’on vient vir un vieux comme mi. »",
          "« J’ai été éclusier pindant quarante ans. Chés écluses, j’les connais comme mes poches. »",
          "« Dins min jeune temps, l’hiver, l’marais y gelait. On allait au bal in patins ! »"
        ],
        break: [
          "« J’regarde passer chés gins. Ch’est tout c’qu’y m’reste à faire, et j’le fais bien. »",
          "« M’femme, al faisait la meilleure carbonnade ed’ Saint-Omer. Al me manque, va. »"
        ],
        square: [
          "« Su’ la place, au soleil, à côté d’la fontaine : ch’est min bureau. »",
          "« Chés tiots, y font du bruit, mais y m’ramènent mes jeunes années. »"
        ],
        evening: [
          "« Eune bistoule, ch’est min r’mède du soir. Ordonnance ed’ Mémère Germaine… Infin, presque. »",
          "« Assis-te, min gamin. J’vas t’raconter la grande drache ed’ min jeune temps. »"
        ]
      }
    },
    {
      id: "leon", nom: "Léon, le garde du marais", tenue: "marsh_keeper", light: false,
      schedule: [
        { from: 6, post: { landmark: "cabane-garde", dx: 0, dy: 0 }, lines: "work" },
        { from: 12, post: null },
        { from: 14, post: { landmark: "cabane-garde", dx: 0, dy: 0 }, lines: "work" },
        { from: 18, post: { landmark: "cabane-garde", dx: -3, dy: 1 }, lines: "round" },
        { from: 20, post: { landmark: "cabane-garde", dx: 3, dy: -2 }, lines: "round" },
        { from: 22, post: null }
      ],
      lines: {
        work: [
          "« Ichi, ch’est la héronnière. Fais point d’bruit : chés hérons, y couvent. »",
          "« J’surveille l’marais : chés berges, chés oiseaux, et chés braconniers. »",
          "« T’as vu l’héron, là-haut ? Y est pus vieux qu’mi, ch’ti-là. »"
        ],
        round: [
          "« Ch’est l’heure ed’ m’ronde. L’soir, ch’est là qu’chés braconniers y sortent. »",
          "« Avec la brume, faut connaître l’marais par cœur. Mi, j’le connais. »",
          "« Rinte à t’maison, min gamin. Su’ l’marais, la nuit, on s’perd vite. »"
        ]
      }
    },
    {
      id: "gustave", nom: "Gustave, garde d’la porte", tenue: "marsh_guard_gustave", light: true,
      schedule: [
        { from: 6, post: { landmark: "porte-marais", dx: 0, dy: 0 }, lines: "day" },
        { from: 22, post: { landmark: "porte-marais", dx: 0, dy: 0 }, lines: "night" }
      ],
      lines: {
        day: [
          "« Halte ! … Bon, ch’est un gamin. Passe, passe. »",
          "« La porte du Marais, al ouvre su’ chés watergangs. Fais attintion à point tomber dins l’iau. »",
          "« Garder eune porte, ch’est un métier où on vot du monde sans bouger. »"
        ],
        night: [
          "« Ch’est point eune heure pour traîner dehors, hein, biloute. Rinte à t’maison. »",
          "« La nuit, j’compte chés guernouilles. J’in sus à trois mille. »"
        ]
      }
    },
    {
      id: "hector", nom: "Hector, garde d’la porte", tenue: "marsh_guard_hector", light: true,
      schedule: [
        { from: 6, post: { landmark: "porte-eau", dx: 0, dy: 0 }, lines: "day" },
        { from: 22, post: { landmark: "porte-eau", dx: 0, dy: 0 }, lines: "night" }
      ],
      lines: {
        day: [
          "« La porte d’Iau, ch’est par ichi qu’chés bacôves y passent. Faut ouvrir, fermer, ouvrir… »",
          "« Ma barbe ? Ch’est pour l’hiver. Et l’été… ch’est par habitude. »"
        ],
        night: [
          "« Chut. La nuit, l’iau al cause. Faut savoir l’acouter. »",
          "« Ch’est point eune heure pour un gamin, cha. Rinte vite. »"
        ]
      }
    },
    {
      id: "firmin", nom: "Firmin, garde d’la porte", tenue: "marsh_guard_firmin", light: true,
      schedule: [
        { from: 6, post: { landmark: "porte-ouest", dx: 0, dy: 0 }, lines: "day" },
        { from: 22, post: { landmark: "porte-ouest", dx: 0, dy: 0 }, lines: "night" }
      ],
      lines: {
        day: [
          "« Par ichi, ch’est la route d’la côte. La mer, al est loin, mais quand l’vint y souffle, on la sint. »",
          "« Trente ans qu’j’garde cheulle porte. Al a point bougé, mi non pus. »"
        ],
        night: [
          "« La nuit, j’ai point peur. J’ai mes moustaches pour m’tenir compagnie. »",
          "« Rinte à t’maison, biloute. La nuit, l’marais, ch’est point pour chés gamins. »"
        ]
      }
    },
    {
      id: "jules", nom: "Jules, garde d’la porte", tenue: "marsh_guard_jules", light: true,
      schedule: [
        { from: 6, post: { landmark: "porte-potagers", dx: 0, dy: 0 }, lines: "day" },
        { from: 22, post: { landmark: "porte-potagers", dx: 0, dy: 0 }, lines: "night" }
      ],
      lines: {
        day: [
          "« La porte des Potagers. L’matin, ch’est la cohue : chés brouettes, chés cageots, chés maraîchers. »",
          "« J’sus l’pus jeune des gardes. Les autes, y m’font faire toutes chés corvées. »"
        ],
        night: [
          "« La nuit, j’intinds chés choux pousser. Si, si, j’te jure. »",
          "« Allez, file au lit, biloute. Mi, j’veille pour tout l’monde. »"
        ]
      }
    }
  ];
