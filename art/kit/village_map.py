"""Le village lu dans src/biomes/opal_coast.js, la seule source de son plan (D12) : bâtiments, portes et
habitants. Les blocs gris, le générateur de maisons et les tests le lisent ici, jamais ailleurs.
"""
import pathlib
import re
from typing import NamedTuple, Optional

VILLAGE = pathlib.Path(__file__).resolve().parents[2] / "src/biomes/opal_coast.js"


class Building(NamedTuple):
    name: str                  # nom de la pièce, aussi motif du bâtiment dans la carte
    x: int                     # coin haut gauche de l'emprise au sol, en cases
    y: int
    width: int                 # emprise au sol, en cases
    height: int
    door_x: Optional[int]      # colonne de la porte dans l'emprise ; None pour une maison fermée
    label: str                 # le nom en clair, écrit en commentaire sur la ligne de la carte


def village_text():
    """La carte du village seule, sans les intérieurs (leurs portes de sortie ne sont pas celles du village)."""
    text = VILLAGE.read_text(encoding="utf-8")
    return text[text.index('id: "opal-coast-village"'):text.index('id: "interior-')]


def doors():
    return [(int(x), int(y)) for x, y in re.findall(r'genre: "porte", nom: "[^"]+", x: (\d+), y: (\d+)', village_text())]


def buildings():
    found = []
    for name, x, y, width, height, label in re.findall(
            r'genre: "batiment", motif: "(\w+)", x: (\d+), y: (\d+), l: (\d+), h: (\d+) \},\s*// (.+)', village_text()):
        x, y, width, height = int(x), int(y), int(width), int(height)
        inside = [door_x - x for door_x, door_y in doors() if x <= door_x < x + width and y <= door_y < y + height]
        found.append(Building(name, x, y, width, height, inside[0] if inside else None, label.strip()))
    return found


def people():
    return [(who, int(x), int(y)) for who, x, y in re.findall(r'genre: "pnj", id: "([^"]+)", x: (\d+), y: (\d+)', village_text())]
