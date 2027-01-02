"""Les bestioles que Rodolphe a livrées après son labo V18 : les 21 de son carnet (D56, art/sources/carnet_creatures.json), puis
celles qui ont leur propre fiche (D50, art/sources/added_creatures.json). Leurs images restent dans ses zips, seule source.
Lu par l'écran de combat, le bestiaire et la carte du marais."""
import base64, io, json, pathlib, re, struct, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB = ROOT / "maquettes/labo-combat-v18/index.html"
CARNET = ROOT / "art/sources/carnet_creatures.json"
POSES = {"idle": "repos", "walk": "repos", "attack": "attaque", "hurt": "repos", "victory": "repos"}
CELL = 192                                             # une pose du carnet ; sept par planche, tournées vers la droite
FEET = 176                                             # la ligne du sol dans une pose du carnet
REST, BLINK, READY, STRIKE, CAST, RECOIL, WIN = range(7)
# L'ordre des poses pendant le combat : celui de son installer.cjs.
FIGHT = {"idle": (REST, BLINK), "walk": (READY, REST, STRIKE, REST, READY, REST), "attack": (REST, READY, STRIKE, CAST, REST),
         "hurt": (RECOIL,) * 4, "victory": (READY, WIN, WIN, WIN, REST, WIN, WIN, WIN, WIN, WIN)}
BLOWS = (REST, READY, STRIKE, CAST)
# Le bestiaire veut huit images par rangée : gauche, droite, réaction, face, dos.
STEPS, JOY, BREATH = (READY, REST, STRIKE, REST) * 2, (READY, WIN, WIN, WIN, REST, WIN, WIN, WIN), (REST,) * 7 + (BLINK,)
BOOK_ROWS = ((STEPS, True), (STEPS, False), (JOY, False), (BREATH, False), (BREATH, True))
SHRUNK = 0.92                                          # les bestioles du labo posent leurs pieds plus haut que celles du carnet
SINGLE = 352                                           # le côté d'un dessin unique : celui de sa livraison, le moteur en lit 360 au plus (D121)
MARGIN = round(CELL * (1 - SHRUNK) / 2, 2)
OUT_OF_DRAW = {"rencontre": "Évolution seule", "categorie": "Évolution"}


def registry():
    """Son registre, tel que le labo V18 le porte : une fiche par code."""
    found = re.search(r"const Registre = (\[.*?\]);?\n", LAB.read_text(encoding="utf-8"), re.S)
    return {record["code"]: record for record in json.loads(found.group(1))}


def join_families(records):
    """L'évolution d'une bestiole du labo dont la forme suivante vient du carnet."""
    named = {one["n"]: one for one in records}
    for one in records:
        if one.get("version") == 20 and one["origine"] in named:
            named[one["origine"]]["evolution"] = one["n"]


def carnet():
    """Les 21 du carnet : une fiche de même forme que celles du labo, et leur planche."""
    made = json.loads(CARNET.read_text(encoding="utf-8"))
    archive = zipfile.ZipFile(ROOT / made["archive"])
    drawn = {one["code"]: one for one in json.loads(archive.read("animations.json"))["formes"]}
    if set(drawn) != set(made["creatures"]):
        raise SystemExit(f"carnet : fiches et planches ne se répondent pas : {sorted(set(drawn) ^ set(made['creatures']))}")
    known, out = registry(), []
    for code, own in made["creatures"].items():
        picture, origin = drawn[code], known.get(own.get("from"))
        record = {"n": picture["nom"], "t": picture["type"], "s": own["stats"], "moves": picture["capacites"], "eff": picture["soutiens"], "essai": True,
                  "rang": own["rarity"], "code": code, "types": picture["type"], "categorie": "Base", "rarete": own["rarity"], "zone": known["BMC-005"]["zone"],
                  "rencontre": "Pêche exclusive", "stade": 1, "origine": "—", "evolution": "—", "role": own["role"], "nomStatut": "Proposé", "version": 20}
        if own.get("night"):
            record["periode"] = "nuit"
        if own.get("from"):
            record.update(OUT_OF_DRAW, zone=origin["zone"], stade=origin["stade"] + 1, origine=origin["n"])
        known[code] = record
        join_families([origin, record] if origin else [])
        out.append({"record": record, "atlas": archive.read(picture["planche"]), "learns": own.get("learns"), "from": own.get("from")})
    return out


def added():
    out = carnet()
    for one in json.loads((ROOT / "art/sources/added_creatures.json").read_text(encoding="utf-8")):
        archive = zipfile.ZipFile(ROOT / one["archive"])
        if one.get("motion") or one.get("still"):      # sa fiche est ici : sa livraison n'a que ses dessins (D112), ou un seul (D121)
            record = {"version": 20, "essai": True, "types": one["record"]["t"], "rang": one["record"]["rarete"], "categorie": "Base",
                      "zone": registry()["BMC-005"]["zone"], "stade": 1, "origine": "—", "evolution": "—", "nomStatut": "Proposé", **one["record"], "code": one["code"]}
            drawn = {"atlas": strip(archive, one["motion"])} if one.get("motion") else both_sides(archive, one["still"], record)
            out.append({**one, "record": record, **drawn})
            continue
        out.append({**one, "record": {**json.loads(archive.read(one["record"])), "code": one["code"]}, "atlas": archive.read(one["atlas"])})
    return out


def strip(archive, motion):
    """Ses sept poses du bestiaire (repos, clin d'œil, élan, coup, sort, recul, victoire), à la taille d'une planche du carnet, le corps au même endroit."""
    from PIL import Image
    poses, atlas = json.loads(archive.read(motion["poses"]))["poses"], Image.open(io.BytesIO(archive.read(motion["sheet"]))).convert("RGBA")
    shown = [poses[index] for index in motion["book"]]
    sides = [(x * one["scale"], y * one["scale"], (one["w"] - x) * one["scale"], (one["h"] - y) * one["scale"]) for one in shown for x, y in [one["anchor"]]]
    left, high, right, low = (max(side) for side in zip(*sides))
    ratio = (CELL - 4) / max(left + right, high + low)
    made = Image.new("RGBA", (CELL * len(shown), CELL))
    for column, one in enumerate(shown):
        x, y, w, h = one["atlas"]
        size = ratio * one["scale"]
        small = atlas.crop((x, y, x + w, y + h)).resize((round(w * size), round(h * size)), Image.LANCZOS)
        made.alpha_composite(small, (column * CELL + 2 + round(left * ratio - one["anchor"][0] * size), round(FEET - low * ratio - one["anchor"][1] * size)))
    out = io.BytesIO()
    made.save(out, "PNG", optimize=True)
    return out.getvalue()


def both_sides(archive, name, record):
    """Son seul dessin, tourné vers la gauche, et son reflet : l'image de toutes ses poses, comme une planche de Silurne (D50)."""
    from PIL import Image, ImageOps
    drawn = Image.open(io.BytesIO(archive.read(name))).convert("RGBA")
    # ses proportions gardées, les pieds en bas (D126)
    fitted = ImageOps.contain(drawn, (SINGLE, SINGLE), Image.LANCZOS)
    drawn = Image.new("RGBA", (SINGLE, SINGLE))
    drawn.paste(fitted, ((SINGLE - fitted.width) // 2, SINGLE - fitted.height))
    made, out = Image.new("RGBA", (2 * SINGLE, SINGLE)), io.BytesIO()
    made.paste(drawn, (0, 0))
    made.paste(ImageOps.mirror(drawn), (SINGLE, 0))
    made.save(out, "PNG", optimize=True)
    cases = {f"{pose}_{side}": [column * SINGLE, 0] for pose in ("repos", "attaque") for column, side in enumerate(("gauche", "droite"))}
    del record["version"]                              # 20 : une planche animée du carnet, ce qu'il n'a pas
    return {"record": {**record, "atlas": {"largeurCase": SINGLE, "hauteurCase": SINGLE, "cases": cases}}, "atlas": out.getvalue()}


def data_url(data):
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def cells(sheet, order):
    return [[sheet, one * CELL, 0, CELL, CELL] for one in order]


def poses(one, sheet):
    """Ses cases, vues par le moteur du labo : à gauche (le joueur) elle regarde à droite, en face elle regarde à gauche."""
    atlas = one["record"].get("atlas")
    if not atlas:                                      # une planche du carnet : le moteur la retourne lui-même
        return [{"flip": flip, "times": [1720 + sheet % 7 * 104, 140], **{act: cells(sheet, order) for act, order in FIGHT.items()}} for flip in (False, True)]
    size = [atlas["largeurCase"], atlas["hauteurCase"]]
    return [{**{act: [[sheet, *atlas["cases"][f"{pose}_{side}"], *size]] for act, pose in POSES.items()}, "times": [1000]} for side in ("droite", "gauche")]


def book_frame():
    """La planche animée du bestiaire : les poses d'une bestiole du carnet ({sheet}), posées dans la grille de celles du labo."""
    shown = []
    for row, (order, mirrored) in enumerate(BOOK_ROWS):
        for column, pose in enumerate(order):
            side, sign = (CELL - MARGIN, "-") if mirrored else (MARGIN, "")
            turn = f"translate({column * CELL + side} {row * CELL}) scale({sign}{SHRUNK} {SHRUNK})"
            shown.append(f'<use href="#p{pose}" transform="{turn}"/>')
    frames = "".join(f'<symbol id="p{pose}" width="{CELL}" height="{CELL}" viewBox="{pose * CELL} 0 {CELL} {CELL}"><use href="#s"/></symbol>' for pose in range(7))
    wide, high = 8 * CELL, len(BOOK_ROWS) * CELL
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{wide}" height="{high}" viewBox="0 0 {wide} {high}"><defs>'
            f'<image id="s" href="{{sheet}}" width="{7 * CELL}" height="{CELL}"/>{frames}</defs>{"".join(shown)}</svg>')


def still(one):
    """Son repos, seul, pour sa vignette du bestiaire."""
    atlas = one["record"].get("atlas")
    if not atlas:
        from PIL import Image
        out = io.BytesIO()
        Image.open(io.BytesIO(one["atlas"])).convert("RGBA").crop((0, 0, CELL, CELL)).save(out, "PNG", optimize=True)
        return out.getvalue()
    wide, high = struct.unpack(">II", one["atlas"][16:24])
    x, y = atlas["cases"]["repos_gauche"]
    side, tall = atlas["largeurCase"], atlas["hauteurCase"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {side} {side}"><svg y="{(side - tall) // 2}" width="{side}" height="{tall}" '
            f'viewBox="{x} {y} {side} {tall}"><image href="{data_url(one["atlas"])}" width="{wide}" height="{high}"/></svg></svg>').encode()
