"""La planche avant / après des 23 plantes : python3 -I maquettes/plantes-vives/planche.py <dossier de sortie>."""
import pathlib
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dessins import Canvas, PLANTS, paint                                         # noqa: E402
from pieces import marsh_banks, marsh_gardens, marsh_plants                       # noqa: E402

TODAY = marsh_plants.PIECES + marsh_banks.PIECES + marsh_gardens.PIECES

OUT = pathlib.Path(sys.argv[1])
SCALE, COLS, W, H = 5, 6, 330, 410
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
rows = -(-len(PLANTS) // COLS)
sheet = Image.new("RGBA", (COLS * W, rows * H), (104, 152, 78, 255))
pen = ImageDraw.Draw(sheet)
for index, entry in enumerate(PLANTS):
    left, top = index % COLS * W, index // COLS * H
    pen.rectangle((left + 4, top + 4, left + W - 5, top + H - 5), fill=(116, 166, 86, 255))
    new = Image.fromarray(paint(entry).rgba, "RGBA")
    pictures = [(new, 165)]
    if entry[1]:                                      # l'actuelle, redessinée depuis son code (sans art/out, effaçable)
        canvas = Canvas(entry[2], entry[3])
        next(piece for piece in TODAY if piece.name == f"marsh_{entry[1]}").draw(canvas)
        pictures.append((Image.fromarray(canvas.rgba, "RGBA"), 5))
    else:
        pen.text((left + 40, top + 200), "NOUVELLE", font=FONT, fill=(255, 240, 140))
    for picture, dx in pictures:
        big = picture.resize((picture.width * SCALE, picture.height * SCALE), 0)
        sheet.alpha_composite(big, (left + dx, top + H - 45 - big.height))
    pen.text((left + 14, top + H - 36), entry[0], font=FONT, fill=(20, 40, 24))
sheet.save(OUT / "planche-plantes.png")
