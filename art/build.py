"""Fabrique les pièces du village (D12) : pour chacune, son image et son relief dans art/out/, puis l'index
des pièces pour le moteur (src/da/pieces_index.js, noms et tailles seulement : les images sont intégrées
à la page par outils/assembler.py). Usage : python3 -I art/build.py
"""
import importlib
import json
import pathlib
import pkgutil
import sys

ART = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ART))
from kit.canvas import Canvas          # noqa: E402
from kit.charter import LIGHT          # noqa: E402
import pieces                          # noqa: E402
import piece_index                     # noqa: E402

OUT = ART / "out"
INDEX = ART.parent / "src/da/pieces_index.js"
PAINTED_LIGHT_JS = ART.parent / "src/da/painted_light.js"


def collect():
    found = []
    for info in sorted(pkgutil.iter_modules(pieces.__path__), key=lambda module_info: module_info.name):
        found.extend(getattr(importlib.import_module(f"pieces.{info.name}"), "PIECES", []))
    names = [piece.name for piece in found]
    doubles = {name for name in names if names.count(name) > 1}
    assert not doubles, f"deux pièces portent le même nom : {sorted(doubles)}"
    return found


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.png"):                      # une pièce retirée ne doit pas rester dans la page
        old.unlink()
    entries, terrains, figures, groups = [], set(), {}, {}
    for piece in collect():
        canvas = Canvas(piece.cells_w, piece.cells_h)
        piece.draw(canvas)
        canvas.save(piece.name, OUT)
        if piece.terrain:                              # un sol peint : une seule entrée pour ses 18 carreaux (D15)
            if piece.terrain not in terrains:
                terrains.add(piece.terrain)
                entries.append({"terrain": piece.terrain, **({"coins": True} if piece.terrain_corners else {}),
                                **({"bords": True} if piece.terrain_edges else {}),
                                **({"parite": piece_index.PLAIN_DRAWS} if piece.terrain_parity else {}),
                                **({"humeurDe": piece.terrain_mood_of} if piece.terrain_mood_of else {})})
            continue
        if piece.figure:                               # un personnage peint : une seule entrée pour ses images (D16)
            figure_name, counts, rod_tips = piece.figure
            if figure_name not in figures:
                entry = {"figure": figure_name, "poses": counts, "l": piece.cells_w, "h": piece.cells_h,
                         "ax": piece.anchor_x, "ay": piece.anchor_y}
                if rod_tips:
                    entry["canne"] = {view: [round(value, 4) for value in tip] for view, tip in rod_tips.items()}
                if piece.idle_ms:                      # les durées de ses images de repos (D38)
                    entry["repos"] = list(piece.idle_ms)
                if piece.line_tips:                    # le bout de sa canne, image par image (D39)
                    entry["bouts"] = piece.line_tips()
                figures[figure_name] = entry
                entries.append(entry)
            continue
        if piece.group:                                # des images de même taille : une seule entrée (D39)
            if piece.group not in groups:
                groups[piece.group] = {"groupe": piece.group, "noms": [], "l": piece.cells_w, "h": piece.cells_h,
                                       "ax": piece.anchor_x, "ay": piece.anchor_y}
                entries.append(groups[piece.group])
            groups[piece.group]["noms"].append(piece.name[len(piece.group) + 1:])
            continue
        entry = {"nom": piece.name, "l": piece.cells_w, "h": piece.cells_h,
                 "ax": piece.anchor_x, "ay": piece.anchor_y, "jointif": piece.tiling}
        if piece.lamp:
            entry["lampe"] = [round(value, 4) for value in piece.lamp]
        if piece.glows:                                # ses petites lumières, où viennent les lucioles (D58)
            entry["luit"] = [[round(value, 3) for value in glow] for glow in piece.glows]
        if piece.spout:                                # le jet d'une fontaine (D21)
            entry["jaillit"] = {key: round(value, 4) for key, value in piece.spout.items()}
        if piece.smoke:                                # les bouches de ses cheminées, qui fument (D31)
            entry["fume"] = [[round(value, 4) for value in vent] for vent in piece.smoke]
        if piece.turns:                                # ce qui tourne sur elle, ailes ou roue (D32)
            entry["tourne"] = {key: round(value, 4) for key, value in piece.turns.items()}
        if piece.moves:                                # ce qui bouge sur elle, drapeau, store, enseigne (D33)
            entry["bouge"] = [{key: round(value, 4) if isinstance(value, float) else value for key, value in move.items()}
                              for move in piece.moves]
        entries.append(entry)
    for figure_name, entry in figures.items():       # les noms que le moteur déduira sont ceux des images dessinées
        drawn = sorted(piece.name for piece in collect() if piece.figure and piece.figure[0] == figure_name)
        assert sorted(piece_index.figure_frame_names(entry)) == drawn, f"{figure_name} : images et index en désaccord"
    # Une entrée par ligne, sans espaces : l'index ne porte que des noms et des tailles (test_index_is_small).
    rows = ",\n".join("    " + json.dumps(entry, ensure_ascii=False, separators=(",", ":")) for entry in entries)
    INDEX.write_text("  // src/da/pieces_index.js : fichier fabriqué par art/build.py, ne pas modifier à la main.\n"
                     f"  var PIECE_INDEX = [\n{rows}\n  ];\n\n", encoding="utf-8")
    # La lumière peinte dans les pièces, que la lumière en relief compare au soleil de l'heure (D11).
    PAINTED_LIGHT_JS.write_text("  // src/da/painted_light.js : fichier fabriqué par art/build.py depuis LIGHT de "
                                "art/kit/charter.py, ne pas modifier à la main.\n"
                                f"  var PAINTED_LIGHT = {json.dumps([round(float(value), 6) for value in LIGHT])};\n\n",
                                encoding="utf-8")
    return entries


if __name__ == "__main__":
    for entry in main():
        if "terrain" in entry:
            print(f"{entry['terrain']:<22} sol peint{' à coins' if entry.get('coins') else ''}")
        elif "figure" in entry:
            print(f"{entry['figure']:<22} personnage, {sum(entry['poses'].values()) * len(piece_index.FIGURE_VIEWS)} images")
        elif "groupe" in entry:
            print(f"{entry['groupe']:<22} {len(entry['noms'])} images")
        else:
            print(f"{entry['nom']:<22} {entry['l']} × {entry['h']} cases")
