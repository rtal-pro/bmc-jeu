  // src/core/items.js
  // Les objets du décor (D39), à côté des 42 de Rodolphe (src/core/bmc_objects.js) : son sac ne les montre pas, ils valent des
  // briques (D44). L'image d'un objet est la pièce item_<id>
  // (art/pieces/items.py). tab : l'onglet du sac ; price : ce qu'il vaudra en briques chez un marchand ; rare : une
  // trouvaille qu'il brandit. bait : ce qu'on peut mettre à l'hameçon.
  var ITEMS = {
    plank: { name: "Planche", tab: "harvest", price: 3, about: "Du bois de caisse, encore bon." },
    nail: { name: "Clou", tab: "harvest", price: 1, about: "Tordu. Un coup de marteau et il resservira." },
    hoop: { name: "Cerclage", tab: "harvest", price: 4, about: "Le fer qui tenait un tonneau." },
    log: { name: "Bûchette", tab: "harvest", price: 2, about: "Du bois sec, pour le poêle ou pour un manche." },
    osier: { name: "Brin d’osier", tab: "harvest", price: 2, about: "Souple. On en fait des nasses et des paniers." },
    hay: { name: "Foin", tab: "harvest", price: 1, about: "Il sent l’été." },
    clay: { name: "Argile", tab: "harvest", price: 3, about: "La terre grise du marais. Elle soigne, dit-on." },
    scrap: { name: "Vieille ferraille", tab: "harvest", price: 3, about: "Ça se fond, ça se tord, ça se récupère." },
    fiber: { name: "Fibre de massette", tab: "harvest", price: 2, about: "Solide une fois tressée : corde, toile, semelle." },
    down: { name: "Duvet de massette", tab: "harvest", price: 2, about: "Léger et chaud. Bon pour garnir un gilet." },
    string: { name: "Ficelle", tab: "harvest", price: 2, about: "Un bout de ligne, sauvé d’une nasse." },
    meadowsweet: { name: "Reine-des-prés", many: "Reines-des-prés", quest: true, tab: "harvest", price: 3, about: "Elle calme la fièvre. Solange en cherche." },
    loosestrife: { name: "Salicaire", many: "Salicaires", quest: true, tab: "harvest", price: 3, about: "Une tige pourpre du bord de l’eau. Solange en cherche." },
    agrimony: { name: "Eupatoire", tab: "harvest", price: 3, about: "Les papillons l’adorent." },
    iris: { name: "Iris jaune", tab: "harvest", price: 4, about: "La fleur des watergangs." },

    // Ce qu'une quête fait récolter (D59, src/core/quest_steps.json) ; leur image est celle du décor. quest : reste un objet, jamais des briques.
    carrot: { name: "Carotte", many: "Carottes", quest: true, picture: "marsh_carrots", tab: "harvest", price: 1, about: "Elle sort de terre avec ses fanes." },
    leek: { name: "Poireau", many: "Poireaux", quest: true, picture: "marsh_leeks", tab: "harvest", price: 1, about: "Le blanc dans la terre, le vert au vent." },
    lettuce: { name: "Salade", many: "Salades", quest: true, picture: "marsh_lettuces", tab: "harvest", price: 1, about: "Fraîche du matin." },
    cauliflower: { name: "Chou-fleur", many: "Choux-fleurs", quest: true, picture: "marsh_cauliflowers", tab: "harvest", price: 2, about: "Celui de Saint-Omer, le meilleur." },

    worm: { name: "Ver de vase", tab: "bait", bait: true, price: 1, about: "Le meilleur ami du pêcheur : tout y mord." },
    grasshopper: { name: "Sauterelle", tab: "bait", bait: true, price: 2, about: "Les poissons de surface en raffolent." },
    butterfly: { name: "Papillon", tab: "bait", bait: true, price: 2, about: "Les carpes montent le gober." },
    dragonfly: { name: "Libellule", tab: "bait", bait: true, price: 3, about: "La perche ne lui résiste pas." },
    firefly: { name: "Luciole", tab: "bait", bait: true, price: 4, about: "Elle brille sous l’eau. Pour les poissons de nuit." },
    bleak: { name: "Ablette", tab: "bait", bait: true, price: 2, about: "Un petit poisson, pour en prendre un gros." },

    roach: { name: "Gardon", tab: "catch", price: 4, about: "L’œil rouge, partout dans le marais." },
    rudd: { name: "Rotengle", tab: "catch", price: 5, about: "Les nageoires rouge vif." },
    perch: { name: "Perche", tab: "catch", price: 8, about: "Rayée comme un maillot." },
    bream: { name: "Brème", tab: "catch", price: 7, about: "Plate comme une assiette." },
    tench: { name: "Tanche", tab: "catch", price: 9, about: "Verte et dorée, elle dort dans la vase." },
    carp: { name: "Carpe", tab: "catch", price: 14, about: "Vieille, lourde et têtue." },
    pike: { name: "Brochet", tab: "catch", price: 20, about: "Le loup du marais. Attention aux doigts." },
    zander: { name: "Sandre", tab: "catch", price: 18, about: "Il chasse quand la lumière baisse." },
    eel: { name: "Anguille", tab: "catch", price: 16, about: "Roger la fume au bois de hêtre." },
    flounder: { name: "Flet", tab: "catch", price: 6, about: "Il se cache dans le sable." },
    sole: { name: "Sole", tab: "catch", price: 12, about: "La fierté de la côte." },
    mackerel: { name: "Maquereau", tab: "catch", price: 7, about: "Il file en bancs, au large." },
    bass: { name: "Bar", tab: "catch", price: 17, about: "Un combattant argenté." },
    cod: { name: "Cabillaud", tab: "catch", price: 15, about: "Il vient avec le froid." },
    frog: { name: "Grenouille verte", tab: "catch", price: 3, about: "Elle proteste." },

    boot: { name: "Vieille botte", tab: "finds", price: 1, about: "Il manque l’autre." },
    coin: { name: "Pièce ancienne", tab: "finds", rare: true, price: 30, about: "Un roi de profil, usé par la vase." },
    pipe: { name: "Pipe en terre", tab: "finds", rare: true, price: 25, about: "On en faisait à Saint-Omer, dans le temps." },
    medal: { name: "Médaille", tab: "finds", rare: true, price: 40, about: "Le ruban a pourri, pas le courage." },
    compass: { name: "Boussole", tab: "finds", rare: true, price: 60, about: "Elle montre encore le nord. À peu près." },
    old_photo: { name: "Vieille photographie", quest: true, keepsake: "Le message en bouteille", picture: "quest_photo", tab: "finds", rare: true, price: 0, about: "Le village, avant la catastrophe. Au dos : « Pour ceux qui viendront. »" },
    bottle: { name: "Bouteille cachetée", tab: "finds", rare: true, price: 35, about: "Il y a un papier dedans." },

    rod: { name: "Canne à pêche", tab: "gear", tool: true, about: "Face à l’eau. Quand le bouchon plonge, ferre !" },
    net: { name: "Épuisette", tab: "gear", tool: true, about: "Pour les bêtes. Reste appuyé pour avancer à pas de loup. Son manche casse les caisses." },
    sickle: { name: "Serpe", tab: "gear", tool: true, about: "Coupe massettes, fleurs et fagots. Reste appuyé pour couper large." },
    brick: { name: "Brique", tab: "gear", hidden: true, about: "La monnaie du pays." }
  };
