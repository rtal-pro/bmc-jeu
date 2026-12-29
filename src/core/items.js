  // src/core/items.js
  // Les objets du décor (D39), à côté des 42 de Rodolphe (src/core/bmc_objects.js) : son sac ne les montre pas, ils valent des
  // briques (D44), sauf les plantes, qui ont leur poche (D70). L'image d'un objet est la pièce item_<id>
  // (art/pieces/items.py). tab : l'onglet du sac ; price : ce qu'il vaudra en briques chez un marchand ; rare : une
  // trouvaille qu'il brandit. bait : ce qu'on peut mettre à l'hameçon.
  var ITEMS = {
    plank: { name: "Planche", tab: "harvest", price: 3, about: "Du bois de caisse, encore bon." },
    nail: { name: "Clou", tab: "harvest", price: 1, about: "Tordu. Un coup de marteau et il resservira." },
    hoop: { name: "Cerclage", tab: "harvest", price: 4, about: "Le fer qui tenait un tonneau." },
    log: { name: "Bûchette", tab: "harvest", price: 2, about: "Du bois sec, pour le poêle ou pour un manche." },
    clay: { name: "Argile", tab: "harvest", price: 3, about: "La terre grise du marais. Elle soigne, dit-on." },
    scrap: { name: "Vieille ferraille", tab: "harvest", price: 3, about: "Ça se fond, ça se tord, ça se récupère." },
    string: { name: "Ficelle", tab: "harvest", price: 2, about: "Un bout de ligne, sauvé d’une nasse." },

    // Les plantes (D70) : chacune donne la sienne, et reste un objet, jamais des briques ; les noms sont ceux de son zip de quêtes.
    // picture : à défaut d'un dessin à elle, la plante telle qu'elle pousse. price à 0 : trop commune, l'épicière n'en veut pas.
    reed: { name: "Roseau commun", many: "Roseaux communs", plant: true, picture: "marsh_reed_a", tab: "harvest", price: 0, about: "Il plie, il ne rompt pas. Il y en a partout." },
    bulrush: { name: "Massette", many: "Massettes", plant: true, picture: "marsh_bulrush", tab: "harvest", price: 2, about: "Son épi brun part en duvet dès que le vent se lève." },
    narrow_bulrush: { name: "Massette à feuilles étroites", many: "Massettes à feuilles étroites", plant: true, picture: "marsh_narrow_bulrush", tab: "harvest", price: 2, about: "Plus fine que sa cousine, et bien droite." },
    club_rush: { name: "Scirpe des lacs", many: "Scirpes des lacs", plant: true, picture: "marsh_club_rush", tab: "harvest", price: 2, about: "De longues tiges rondes, bonnes à tresser." },
    soft_rush: { name: "Jonc épars", many: "Joncs épars", plant: true, picture: "marsh_soft_rush_a", tab: "harvest", price: 0, about: "Souple et solide : on en fait des liens." },
    bur_reed: { name: "Rubanier", many: "Rubaniers", plant: true, picture: "marsh_bur_reed", tab: "harvest", price: 2, about: "Ses fruits ont des piquants de hérisson." },
    tussock: { name: "Touradon de laîche", many: "Touradons de laîche", plant: true, picture: "marsh_tussock", tab: "harvest", price: 1, about: "Une grosse touffe, les pieds dans l’eau." },
    tall_grass: { name: "Herbe haute", many: "Herbes hautes", plant: true, picture: "marsh_tall_grass_a", tab: "harvest", price: 0, about: "Les bestioles s’y cachent." },
    arrowhead: { name: "Sagittaire", many: "Sagittaires", plant: true, picture: "marsh_arrowhead", tab: "harvest", price: 3, about: "Ses feuilles sont des pointes de flèche." },
    flowering_rush: { name: "Butome en ombelle", many: "Butomes en ombelle", plant: true, picture: "marsh_flowering_rush", tab: "harvest", price: 4, about: "Un bouquet rose au bout d’une seule tige." },
    water_violet: { name: "Hottonie des marais", many: "Hottonies des marais", plant: true, picture: "marsh_water_violet", tab: "harvest", price: 4, about: "Elle fleurit au-dessus de l’eau claire." },
    iris: { name: "Iris des marais", many: "Iris des marais", plant: true, tab: "harvest", price: 4, about: "La fleur jaune des watergangs." },
    meadowsweet: { name: "Reine-des-prés", many: "Reines-des-prés", plant: true, tab: "harvest", price: 3, about: "Elle calme la fièvre. Solange en cherche." },
    loosestrife: { name: "Salicaire", many: "Salicaires", plant: true, tab: "harvest", price: 3, about: "Une tige pourpre du bord de l’eau. Solange en cherche." },
    agrimony: { name: "Eupatoire chanvrine", many: "Eupatoires chanvrines", plant: true, tab: "harvest", price: 3, about: "Les papillons l’adorent." },
    yellow_loosestrife: { name: "Lysimaque commune", many: "Lysimaques communes", plant: true, picture: "marsh_yellow_loosestrife", tab: "harvest", price: 3, about: "Des étoiles jaunes, serrées le long de la tige." },
    water_mint: { name: "Menthe aquatique", many: "Menthes aquatiques", plant: true, picture: "marsh_water_mint", tab: "harvest", price: 3, about: "Froisse une feuille : tout le marais sent bon." },
    carrot: { name: "Carotte", many: "Carottes", plant: true, picture: "marsh_carrots", tab: "harvest", price: 2, about: "Elle sort de terre avec ses fanes." },
    leek: { name: "Poireau", many: "Poireaux", plant: true, picture: "marsh_leeks", tab: "harvest", price: 2, about: "Le blanc dans la terre, le vert au vent." },
    lettuce: { name: "Salade", many: "Salades", plant: true, picture: "marsh_lettuces", tab: "harvest", price: 2, about: "Fraîche du matin." },
    cauliflower: { name: "Chou-fleur", many: "Choux-fleurs", plant: true, picture: "marsh_cauliflowers", tab: "harvest", price: 3, about: "Celui de Saint-Omer, le meilleur." },
    pumpkin: { name: "Potiron", many: "Potirons", plant: true, picture: "marsh_pumpkins", tab: "harvest", price: 4, about: "Lourd, orange, et bon pour la soupe." },
    bean: { name: "Haricot à rames", many: "Haricots à rames", plant: true, picture: "marsh_beans", tab: "harvest", price: 2, about: "Il grimpe tout seul le long de sa perche." },
    osier: { name: "Brin d’osier", many: "Brins d’osier", plant: true, tab: "harvest", price: 2, about: "Souple. On en fait des nasses et des paniers." },
    hay: { name: "Foin", many: "Foin", plant: true, tab: "harvest", price: 0, about: "Il sent l’été." },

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
    bait_tin: { name: "Boîte à asticots cabossée", quest: true, keepsake: "Le filet déchiré", picture: "quest_boite", tab: "finds", rare: true, price: 0, about: "Première bricole du compas, 1 sur 8. Elle a vu passer plus d’asticots que de poissons." },
    bottle: { name: "Bouteille cachetée", tab: "finds", rare: true, price: 35, about: "Il y a un papier dedans." },

    rod: { name: "Canne à pêche", tab: "gear", tool: true, about: "Face à l’eau. Quand le bouchon plonge, ferre !" },
    net: { name: "Épuisette", tab: "gear", tool: true, about: "Pour les bêtes. Reste appuyé pour avancer à pas de loup. Son manche casse les caisses." },
    sickle: { name: "Serpe", tab: "gear", tool: true, about: "Coupe massettes, fleurs et fagots. Reste appuyé pour couper large." },
    brick: { name: "Brique", tab: "gear", hidden: true, about: "La monnaie du pays." }
  };
