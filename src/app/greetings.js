  // src/app/greetings.js
  // L'accueil d'un habitant selon l'honneur de Quinquin (D124) : ce qu'il dit avant ses paroles du moment. Les répliques viennent de la livraison
  // (bloc « greeting-data », outils/greetings.py), une par palier de profile.wild.respect ; null : il n'ajoute rien.
  var GREETINGS = JSON.parse(document.getElementById("greeting-data").textContent);
  var greetingOf = (profile, who) => GREETINGS[who]?.[respectTier(profile.wild.respect)] ?? null;
