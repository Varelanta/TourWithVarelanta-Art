"""Read-only checks for the Tour with Varelanta art notes. Python 3.9+."""
import argparse
import base64
import csv
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIGEST = re.compile("[0-9a-f]{64}")


def require(ok, message):
    if not ok:
        raise SystemExit(f"FAIL: {message}")


def local(base, name):
    path = (base / name).resolve()
    require(path.is_relative_to(base) and path.is_file(), f"Missing or outside root: {name}")
    return path


def read(path):
    return path.read_text(encoding="utf-8-sig")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def records(name):
    with local(ROOT, name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check_files():
    sums = read(ROOT / "Evidence/SHA256SUMS")
    seen = set()
    for line in sums.splitlines():
        expected, name = line.split("  ", 1)
        require(name not in seen, f"Duplicate: {name}")
        require(sha(local(ROOT, name).read_bytes()) == expected, name)
        seen.add(name)
    require(len(seen) == 11, "Public file count excluding SHA256SUMS")
    print(f"Public file digests OK: {len(seen)}")


def check_index(cards, sources):
    require(len(sources) == len({s["Path"] for s in sources}) == 67, "Sources")
    for s in sources:
        require(DIGEST.fullmatch(s["SHA256"]) and int(s["Bytes"]) > 0, s["Path"])
    require(len(cards) == len({r["ID"] for r in cards}) == 36, "Plate count")
    require([int(r["Plate"]) for r in cards] == list(range(1, 37)), "Plate order")
    require([r["类别"] for r in cards] == ["大阿卡纳"] * 22 + ["衍生牌"] * 12
            + ["变化", "牌背"], "Plate groups")
    for key in ("VectorSVG", "StudyPNG", "PromptUTF8", "ColorWebP"):
        column = key + "_SHA256"
        nonempty = [r[column] for r in cards if r[column]]
        require(all(DIGEST.fullmatch(value) for value in nonempty), column)
        require(len(nonempty) == len(set(nonempty)) == (34 if key == "ColorWebP" else 36),
                f"Count or duplicate: {column}")
    require({r["ID"] for r in cards if not r["ColorWebP_SHA256"]} == {"tower", "card_back"},
            "Unadjusted paintings")
    print("Indexes OK: 36 designs, 34 colour studies, 67 source records")


def interpolate(points, x):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise ValueError("Outside profile")


def distance(point, span):
    x, y = span["a"]
    dx, dy = span["b"][0] - x, span["b"][1] - y
    u, v = point[0] - x, point[1] - y
    t = min(1, max(0, (u * dx + v * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - t * dx, v - t * dy)


def protection(d, span):
    t = min(1, max(0, (d - span["full"]) / (span["fade_end"] - span["full"])))
    return 1 - t * t * (3 - 2 * t)


def check_geometry():
    geo = json.loads(read(ROOT / "Zeya/Geometry.json"))
    ledge, river, spans = geo["ledge_xy"], geo["river_yx"], geo["bridges"]
    for points, size, count in ((ledge, geo["plate_size"], 51),
                                (river, geo["basin_size"][::-1], 43)):
        require(len(points) == count and points[0][0] == 0 and points[-1][0] == size[0],
                "Profile size or endpoints")
        require(all(a[0] < b[0] for a, b in zip(points, points[1:])), "Profile order")
        require(all(0 <= v <= size[1] for _, v in points), "Profile bounds")
    require([b["id"] for b in spans] == ["far", "mid", "near"], "Bridge count or order")
    require(sum(len(b["checks"]) for b in spans) == 7, "Bridge samples")
    for b in spans:
        name = b["id"]
        require(0 < b["full"] < b["fade_end"] and b["checks"], name)
        x, y = [(a + z) / 2 for a, z in zip(b["a"], b["b"])]
        px, py = [(v - o) / s for v, o, s in zip((x, y), geo["offset"], geo["scale"])]
        clearance = interpolate(ledge, px) - py
        require(clearance > 0, f"{name} occluded by cliff")
        a, z = b["a"], b["b"]
        deltas = [u - interpolate(river, v) for u, v in (a, z)]
        require(deltas[0] * deltas[1] <= 0, f"{name} misses river centreline")
        distances = [distance(p, b) for p in b["checks"]]
        require(all(protection(d, b) == 1 for d in distances), f"{name} wet deck")
        require(protection(b["fade_end"], b) == 0, f"{name} outside mask")
        print(f"{name}: {len(distances)} dry samples, max distance {max(distances):.2f} px"
              f" (basin), clearance {clearance:.2f} px (plate)")


def check_project(project, cards, sources):
    base = project.resolve()
    for entry in sources:
        raw = local(base, entry["Path"]).read_bytes()
        require(len(raw) == int(entry["Bytes"]) and sha(raw) == entry["SHA256"], entry["Path"])
    studies = "build/ArtTrials/BattleStudy/"
    lines = read(local(base, studies + "Prompts.jsonl")).splitlines()
    wanted = {row["StudyFile"] for row in cards}
    prompts = {p["out"]: p["prompt"] for p in map(json.loads, filter(str.strip, lines))
               if p.get("out") in wanted and "prompt" in p}
    require(set(prompts) == wanted, "Missing card prompts")
    page = read(local(base, studies + "Preview.html"))
    colors = json.JSONDecoder().raw_decode(page.split("const studies=", 1)[1].lstrip())[0]
    require(set(colors) == {r["ID"] for r in cards if r["ColorWebP_SHA256"]}, "Study IDs")
    for row in cards:
        name, key = row["StudyFile"], row["ID"]
        require(sha(local(base, studies + name).read_bytes()) == row["StudyPNG_SHA256"], name)
        require(sha(prompts[name].encode("utf-8")) == row["PromptUTF8_SHA256"], name + " prompt")
        if key in colors:
            raw = base64.b64decode(colors[key].split(",", 1)[1], validate=True)
            require(sha(raw) == row["ColorWebP_SHA256"], name + " colour study")
    print("Project bytes OK: 67 sources, 36 PNGs, 36 prompts, 34 WebPs.")
    print("For individual SVG regeneration in Godot see Tarot/Process.md.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Optional original project directory")
    args = parser.parse_args()
    check_files()
    cards = records("Tarot/Index.csv")
    sources = records("Evidence/Sources.csv")
    check_index(cards, sources)
    check_geometry()
    if args.project:
        check_project(args.project, cards, sources)
