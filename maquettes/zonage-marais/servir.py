"""Sert sur le réseau local les outils de placement, les bestioles (/) et les objets (/objets), et la version d'essai du jeu (/jeu).
    python3 maquettes/zonage-marais/servir.py <adresse> [port]
Garde zonage.json (bestioles) et objets-places.json (objets). Ne sert rien d'autre du projet. Chaque appareil envoie ses
seuls changements, un par un : deux personnes peuvent placer en même temps."""
import gzip, hashlib, json, os, re, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1] / "dist/essai/index.html"
MAX_BODY, MAX_ZONES = 200_000, 1000


def names(page):
    """Ce que cette page laisse placer : code et nom, lus dans ses propres données."""
    text = (HERE / page).read_text(encoding="utf-8")
    data = re.search(r'<script type="application/json" id="donnees">(.*?)</script>', text, re.S).group(1)
    return {thing["code"]: thing["nom"] for thing in json.loads(data)["bestioles"]}


class Board:
    def __init__(self, page, store, radius):
        self.page, self.store, self.radius = page, HERE / store, radius
        self.codes, self.version, self.lock = names(page), 1, threading.Lock()
        self.edition = hashlib.sha256("".join(sorted(self.codes)).encode()).hexdigest()[:12]      # ce que cette page sait placer
        self.zones = {zone["id"]: zone for zone in json.loads(self.store.read_text(encoding="utf-8"))} if self.store.exists() else {}

    def clean(self, zone):
        """La zone reçue, réduite à ses champs connus ; lève une erreur si elle est fausse."""
        ident, code = zone["id"], zone["code"]
        x, y, r = (zone[key] for key in "xyr")
        if not (isinstance(ident, str) and re.fullmatch(r"[a-z0-9]{1,24}", ident) and code in self.codes):
            raise ValueError("inconnu")
        low, high = self.radius
        if not all(type(value) is int for value in (x, y, r)) or not (0 <= x < 200 and 0 <= y < 200 and low <= r <= high):
            raise ValueError("hors de la carte")
        return {"id": ident, "code": code, "nom": self.codes[code], "x": x, "y": y, "r": r}

    def state(self):
        return json.dumps({"edition": self.edition, "version": f"{os.getpid()}-{self.version}", "zones": list(self.zones.values())}).encode()

    def change(self, placed, removed):
        if len(self.zones) + len(placed) > MAX_ZONES:
            raise ValueError("trop de zones")
        self.zones.update((zone["id"], zone) for zone in placed)
        for ident in removed:
            self.zones.pop(ident, None)
        self.version += 1
        ordered = sorted(self.zones.values(), key=lambda zone: (zone["code"], zone["x"], zone["y"]))
        draft = self.store.with_suffix(".tmp")
        draft.write_text(json.dumps(ordered, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        draft.replace(self.store)


CREATURES = Board("zonage-marais.html", "zonage.json", (2, 60))
OBJECTS = Board("objets-marais.html", "objets-places.json", (0, 0))
PAGES, LISTS = {"/": CREATURES, "/objets": OBJECTS}, {"/zonage": CREATURES, "/objets/liste": OBJECTS}


class Game:
    """La page du jeu, compressée une fois par version : elle pèse 59 Mo."""
    made, body, lock = None, b"", threading.Lock()

    @classmethod
    def read(cls):
        with cls.lock:
            changed = GAME.stat().st_mtime_ns
            if changed != cls.made:
                cls.body, cls.made = gzip.compress(GAME.read_bytes(), 6), changed
            return cls.body


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def game(self):
        if not GAME.exists():
            return self.reply(404, b"{}")
        body = Game.read()
        self.send_response(200)
        for name, value in (("Content-Type", "text/html; charset=utf-8"), ("Content-Encoding", "gzip"), ("Content-Length", str(len(body))), ("Cache-Control", "no-store")):
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0].rstrip("/") == "/jeu":
            return self.game()
        if self.path in PAGES:
            return self.reply(200, (HERE / PAGES[self.path].page).read_bytes(), "text/html")
        board = LISTS.get(self.path)
        if not board:
            return self.reply(404, b"{}")
        with board.lock:
            self.reply(200, board.state())

    def do_POST(self):
        size, board = int(self.headers.get("Content-Length") or 0), LISTS.get(self.path)
        # Le type JSON oblige un autre site à demander la permission, que ce serveur ne donne jamais.
        if not board or self.headers.get("Content-Type") != "application/json" or not 0 < size <= MAX_BODY:
            return self.reply(400, b"{}")
        try:
            change = json.loads(self.rfile.read(size))
            # Une page restée ouverte d'avant ne connaît pas les nouvelles venues : elle les croirait retirées et les effacerait (29/12).
            if change.get("edition") != board.edition:
                return self.reply(409, b"{}")
            placed, removed = [board.clean(zone) for zone in change["mettre"]], [str(ident) for ident in change["oter"]]
            with board.lock:
                board.change(placed, removed)
                self.reply(200, board.state())
        except (ValueError, KeyError, TypeError):
            self.reply(400, b"{}")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    address, port = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8765
    print(f"http://{address}:{port}/", flush=True)
    ThreadingHTTPServer((address, port), Handler).serve_forever()
