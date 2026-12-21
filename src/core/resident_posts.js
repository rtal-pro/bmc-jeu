  // src/core/resident_posts.js
  // Le contrôle des postes des habitants (lot 9, D35), pour le vérificateur des cartes (src/core/verif.js). Un poste
  // se refuse quand ce qu'il nomme manque, quand un habitant ne peut s'y tenir (standingFault, src/core/residents.js :
  // la règle même de sa promenade), quand deux habitants y sont au même moment, ou quand, dans un intérieur, les
  // habitants présents ensemble coupent une partie de la pièce. Un habitant sans images peintes, ou sans répliques là
  // où on peut le trouver, se refuse aussi : ces fautes sans case vont à la carte du dehors de son biome.
  var hourLabel = (hour) => `${Math.floor(hour)} h${hour % 1 ? String(Math.round(hour % 1 * 60)).padStart(2, "0") : ""}`;

  // reachWith(occupe) : les cases que l'on atteint depuis les entrées de la carte quand `occupe` dit lesquelles sont
  // prises (fourni par verifier).
  function verifyPosts(sources, id, esp, reachWith) {
    const residents = residentsOf(sources), faults = [], said = /* @__PURE__ */ new Set();
    if (!residents.length) return faults;
    const source = sources.find((candidate) => candidate.id === id), placed = esp.cartes.find((map) => map.id === id);
    const ground = residentGround(sources, esp);
    const fault = (x, y, quoi, pourquoi) => {
      const key = `${x},${y},${quoi},${pourquoi}`;
      if (!said.has(key)) faults.push({ code: "poste", x, y, quoi, pourquoi });
      said.add(key);
    };
    const resolvedHere = (entry) => {
      const resolved = entry.post ? resolvePost(sources, entry.post) : null;
      return resolved && !resolved.missing && resolved.map === id ? resolved : null;
    };
    for (const { biome, resident } of residents) {
      const who = `habitant \xAB ${resident.nom} \xBB`;
      if (sources.find((candidate) => candidate.biome === biome && !candidate.interieur)?.id === id) {
        if (!FIGURES[resident.tenue]) fault(0, 0, who, `tenue \xAB ${resident.tenue} \xBB sans images peintes`);
        for (const entry of resident.schedule) {
          if (!entry.post) continue;
          if (!resident.lines[entry.lines]?.length) fault(0, 0, who, `aucune r\xE9plique \xE0 ${hourLabel(entry.from)}`);
          const resolved = resolvePost(sources, entry.post);
          if (resolved.missing) fault(0, 0, `${who} \xE0 ${hourLabel(entry.from)}`, resolved.missing);
        }
      }
      for (const entry of resident.schedule) {
        const resolved = resolvedHere(entry);
        const why = resolved && standingFault(ground, resolved.x + placed.ox, resolved.y + placed.oy);
        if (why) fault(resolved.x, resolved.y, `${who} \xE0 ${hourLabel(entry.from)}`, why);
      }
    }
    // Au même moment : jamais deux sur une case ; dans un intérieur, rien de la pièce coupé par ceux qui s'y tiennent.
    const hours = [...new Set(residents.flatMap(({ resident }) => resident.schedule.map((entry) => entry.from)))].sort((a, b) => a - b);
    const reachedAlone = source.interieur ? reachWith(() => false) : null;
    for (const hour of hours) {
      const here = /* @__PURE__ */ new Map();
      for (const { resident } of residents) {
        const resolved = resolvedHere(scheduleEntry(resident.schedule, hour));
        if (!resolved) continue;
        const key = (resolved.y + placed.oy) * esp.l + resolved.x + placed.ox;
        if (here.has(key)) fault(resolved.x, resolved.y, `habitant \xAB ${resident.nom} \xBB \xE0 ${hourLabel(hour)}`, `m\xEAme case que \xAB ${here.get(key)} \xBB`);
        else here.set(key, resident.nom);
      }
      if (!reachedAlone || here.size < 2) continue;
      const reached = reachWith((x, y) => here.has(y * esp.l + x));
      const lost = [];
      for (let y = placed.oy; y < placed.oy + placed.h; y++) {
        for (let x = placed.ox; x < placed.ox + placed.l; x++) {
          if (praticable(esp.cases[y * esp.l + x]) && reachedAlone(x, y) && !reached(x, y) && !here.has(y * esp.l + x)) lost.push({ x, y });
        }
      }
      if (lost.length) fault(lost[0].x - placed.ox, lost[0].y - placed.oy, `habitants \xE0 ${hourLabel(hour)}`, `${here.size} habitants ensemble coupent ${lost.length} case${lost.length > 1 ? "s" : ""} de la pi\xE8ce`);
    }
    return faults;
  }
