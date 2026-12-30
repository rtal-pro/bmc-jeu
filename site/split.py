"""Découpe dist/bmc-jeu.html en morceaux dans dist/site/ : Cloudflare refuse un fichier de plus de 25 Mio (D80)."""
import hashlib, json, pathlib, shutil
root = pathlib.Path(__file__).resolve().parent.parent
PART_BYTES = 20 * 1024 * 1024
page = (root / "dist/bmc-jeu.html").read_bytes()
out = root / "dist/site"
shutil.rmtree(out, ignore_errors=True)
(out / "parts").mkdir(parents=True)
version = hashlib.sha256(page).hexdigest()[:16]
parts = []
for start in range(0, len(page), PART_BYTES):
    name = f"/parts/{version}-{len(parts)}.bin"
    (out / name[1:]).write_bytes(page[start:start + PART_BYTES])
    parts.append(name)
(root / "dist/site_manifest.json").write_text(json.dumps({"version": version, "parts": parts}), encoding="utf-8")
print("dist/site", version, len(page), "octets,", len(parts), "morceaux")
