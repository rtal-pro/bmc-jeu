"""Tests de la boîte à outils. Usage : python3 -I art/kit/test_kit.py (pas de pytest sur ce poste)."""
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np                                    # noqa: E402
from PIL import Image                                 # noqa: E402
from kit.canvas import Canvas, to_ramp                # noqa: E402
from kit.charter import CELL, RAMPS                   # noqa: E402


def test_canvas_size():
    assert Canvas(5, 4).rgba.shape == (4 * CELL, 5 * CELL, 4)


def test_relief_roundtrip():
    canvas = Canvas(1, 1)
    canvas.normal[3, 5] = (-0.6, -0.8, 0.0)
    canvas.height[3, 5] = 17
    canvas.relief[3, 5] = True
    with tempfile.TemporaryDirectory() as folder:
        _, relief_path = canvas.save("essai", pathlib.Path(folder))
        px = np.asarray(Image.open(relief_path).convert("RGBA")).astype(float)
    nx, ny = px[3, 5, 0] / 255 * 2 - 1, px[3, 5, 1] / 255 * 2 - 1
    assert abs(nx + 0.6) < 0.02 and abs(ny + 0.8) < 0.02, (nx, ny)
    assert px[3, 5, 2] == 17 and px[3, 5, 3] == 255 and px[0, 0, 3] == 0


def test_relief_height_limit():
    """Une hauteur au-delà de 255 points (8 cases) ne tient pas dans l'image de relief : refusée, pas tronquée."""
    canvas = Canvas(1, 1)
    canvas.height[0, 0], canvas.relief[0, 0] = 256, True
    with tempfile.TemporaryDirectory() as folder:
        try:
            canvas.save("essai", pathlib.Path(folder))
        except ValueError:
            return
    raise AssertionError("une hauteur de 256 points a été enregistrée sans erreur")


def test_ramp_ends():
    ramp_colours = RAMPS["chalk"]
    assert (to_ramp(np.array(0.0), ramp_colours) == ramp_colours[0]).all()
    assert (to_ramp(np.array(1.0), ramp_colours) == ramp_colours[-1]).all()



def test_ramp_has_in_between_tones():
    """Entre deux tons voisins d'une rampe, des tons intermédiaires (D14, Rodolphe le 17/12 : « il faut augmenter le
    nombre de couleurs ») : à mi-chemin, la couleur est strictement entre les deux, canal par canal."""
    ramp_colours = RAMPS["chalk"]
    halfway = to_ramp(np.array(0.5 / (len(ramp_colours) - 1)), ramp_colours).astype(int)
    darker, lighter = ramp_colours[0].astype(int), ramp_colours[1].astype(int)
    assert (halfway > np.minimum(darker, lighter)).all() and (halfway < np.maximum(darker, lighter)).all(), (darker, halfway, lighter)



def test_volume_shows_top_above_its_face():
    """Lot 5, D25 : un volume vu de trois quarts (kit/volume.py). Une boîte de 32 points de haut, posée sur les rangs
    64 à 95 : son dessus se voit 32 points plus haut (rangs 32 à 63), sa face sud de 64 à 95 ; rien au-dessus ni à
    côté ; la face est tournée vers le sud, le dessus vers le ciel."""
    from kit.volume import march
    canvas = Canvas(2, 4)
    inside = lambda world_x, world_y: (world_x >= 8) & (world_x < 40) & (world_y >= 64) & (world_y < 96)
    hit = march(canvas, lambda world_x, world_y: np.where(inside(world_x, world_y), 32.0, 0.0), 32)
    rows = lambda mask: sorted(set(np.nonzero(mask)[0].tolist()))
    assert rows(hit.top) == list(range(32, 64)), rows(hit.top)
    assert rows(hit.side) == list(range(64, 96)), rows(hit.side)
    assert not hit.solid[:, :8].any() and not hit.solid[:, 40:].any() and not hit.solid[:32].any()
    middle = np.zeros(hit.solid.shape, bool)
    middle[:, 10:38] = True                                  # loin des arêtes, où la normale est celle d'un coin
    assert np.allclose(hit.normal[hit.side & middle], (0, 1, 0), atol=0.05)
    assert np.allclose(hit.normal[hit.top], (0, 0, 1), atol=0.05)
    assert np.allclose(hit.z[hit.top], 32, atol=0.5) and hit.z[hit.side].min() < 1

if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn()
                print("ok   ", name)
            except Exception as error:                    # un test raté ne cache pas les suivants
                failed += 1
                print("ÉCHEC", name, type(error).__name__, error)
    print(f"{failed} échec(s)")
    sys.exit(1 if failed else 0)
