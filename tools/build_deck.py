#!/usr/bin/env python3
"""
Build the picture deck (pics/*.png, pics/list.json, js/deck.js, icons/) from the pixel art in the
LightningLane-Live-LED repo: its board sprites, and the charts in its docs/references read with its
own analyze_reference tool. Needs Pillow and Node.

    python3 tools/build_deck.py [--led ../LightningLane-Live-LED]

Add a character with one line in DECK.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LONG_SIDE = 600  # px, the picture's long side before its outline
OUTLINE = 12  # px of white sticker edge
CARDS = ["#ffcf33", "#ff7a5c", "#37b6ff", "#3ecf8e", "#ff8fc4", "#9b7bff"]
PAIRS = "princesses_and_Princes.jpg"


def ref(file, box=None, **fix):
    return {"file": file, "box": box, **fix}


# (group, name, source). A source is a board sprite ("character/ART"), a ref() to a chart, or a
# "module:ART" from display/fireworks/actors. ref() fixes: erase drops the backdrop near an RGB,
# working in from the edges; recolor turns colours near one RGB into another; white fills the empty
# cells of a (left, top, right, bottom) box; rows replaces whole rows ({row: cells}, the chart's own
# letters).
DECK = [
    ("Mickey & Friends", "Mickey Mouse", ref("Mickey.jpg", recolor=((83, 142, 191), (22, 26, 23)))),
    ("Mickey & Friends", "Minnie Mouse", ref("Mickey.jpg", recolor=((83, 142, 191), (22, 26, 23)), rows={
        0: "..KKK..RRR...RRR..KKK..",  # the Mickey chart with her bow, lashes and polka-dot skirt
        1: ".KKKKK.RWRRRRRWR.KKKKK.",
        2: "KKKKKKKRRRRRRRRRKKKKKKK",
        3: "KKKKKKKRRRKKKRRRKKKKKKK",
        9: "....KKKOOOOOOOOOKKK....",
        20: "..KKWWK.KRRWRRK.KWWKK..",
        21: "...KKK.KRRRRRRRK.KKK...",
        22: "......KRRWRRRWRRK......",
        23: "......KRRRRWRRRRK......",
        24: "......KKKKKKKKKKK......",
    })),
    ("Mickey & Friends", "Donald Duck", "donald/ART"),
    ("Mickey & Friends", "Goofy", ref("Goofy_small.jpg", erase=(248, 236, 168))),
    ("Mickey & Friends", "Pluto", ref("Pluto_sitting.jpg", recolor=((140, 240, 180), (55, 55, 60)))),
    ("Mickey & Friends", "Chip", "chip_dale/CHIP_ART"),
    ("Mickey & Friends", "Dale", "chip_dale/DALE_ART"),
    ("Mickey & Friends", "Castle", "castle"),
    ("Toy Story", "Woody", ref("woody.jpg")),
    ("Toy Story", "Buzz Lightyear", ref("Buzz.jpg")),
    ("Toy Story", "Jessie", ref("jessie.jpg")),
    ("Toy Story", "Bullseye", ref("Bullseye.jpg", (676, 536, 856, 736))),
    ("Toy Story", "Rex", "rex/BIG_ART"),
    ("Toy Story", "Hamm", ref("Hamm.jpg")),
    ("Toy Story", "Slinky Dog", "slinky/BIG_FRONT_ART"),
    ("Toy Story", "Alien", ref("Green alien.jpg")),
    ("Toy Story", "Forky", "forky/ART"),
    ("Frozen & Moana", "Elsa", ref("Frozen.jpg", (12, 112, 236, 480))),
    ("Frozen & Moana", "Anna", ref("Frozen.jpg", (420, 112, 636, 480))),
    ("Frozen & Moana", "Olaf", ref("Frozen.jpg", (236, 212, 404, 480))),
    ("Frozen & Moana", "Moana", ref(PAIRS, (40, 972, 176, 1116))),
    ("Frozen & Moana", "Maui", ref(PAIRS, (188, 924, 348, 1116))),
    ("Frozen & Moana", "Pua", ref("pua.jpg")),
    ("Frozen & Moana", "Heihei", ref("hei-hei.jpg", white=(3, 14, 18, 21))),
    ("Princesses", "Snow White", ref("snow_white_stitched.png")),
    ("Princesses", "Cinderella", "princess_garden:CINDERELLA"),
    ("Princesses", "Aurora", ref(PAIRS, (48, 360, 204, 532))),
    ("Princesses", "Ariel", "princess_garden:ARIEL"),
    ("Princesses", "Belle", "princess_garden:BELLE"),
    ("Princesses", "Beast", "princess_garden:BEAST"),
    ("Princesses", "Jasmine", ref(PAIRS, (452, 64, 600, 228))),
    ("Princesses", "Mulan", ref(PAIRS, (880, 352, 996, 532))),
    ("Princesses", "Tiana", ref("Tiana chibi with crown.png")),
    ("Princesses", "Rapunzel", ref(PAIRS, (812, 664, 1004, 828))),
    ("Princesses", "Merida", ref("Brave.jpg")),
    ("Pixar", "Nemo", ref("Nemo.jpg")),
    ("Pixar", "Dory", ref("Dory.jpg")),
    ("Pixar", "Lightning McQueen", "mcqueen/ART"),
    ("Pixar", "Mater", "mater/ART"),
    ("Pixar", "Mike", ref("mike.jpg")),
    ("Pixar", "Sulley", ref("Sulley.jpg")),
    ("Pixar", "Boo", ref("Boo.jpg")),
    ("Pixar", "WALL-E", "walle/ART"),
    ("Pixar", "EVE", ref("WALL-E and EVE.jpg", (360, 5, 730, 450))),
    ("Pixar", "Dug", ref("Dug.jpg")),
    ("Pixar", "The Up House", ref("Up house with balloons chart.png")),
    ("More Disney", "Winnie the Pooh", "pooh/ART"),
    ("More Disney", "Tigger", "tigger/BOUNCE_ART"),
    ("More Disney", "Stitch", "stitch_surf/STAND_ART"),
    ("More Disney", "Dumbo", "dumbo/EARS_UP"),
    ("More Disney", "Simba", ref("Simba and Timon chart.jpg", (328, 732, 630, 1022))),
    ("More Disney", "Mufasa", ref("Mufasa and Simba cross-stitch.png")),
    ("More Disney", "Flounder", ref("Flounder.jpg")),
    ("More Disney", "Marie", ref("Marie sitting on pink.png")),
    ("More Disney", "Tinker Bell", ref("Tink.jpg")),
    ("More Disney", "Genie", "genie/ART"),
    ("More Disney", "Baymax", "baymax"),
    ("More Disney", "Judy Hopps", ref("Detailed Nick and Judy.png", (270, 670, 540, 1375))),
    ("More Disney", "Nick Wilde", ref("Detailed Nick and Judy.png", (545, 675, 885, 1375))),
    ("More Disney", "Wreck-It Ralph", "ralph/SHOULDER_ART"),
    ("More Disney", "Vanellope", ref("Vanellope kart.jpg")),
    ("More Disney", "Dopey", "mine_train/DWARFS[0]"),
    ("More Disney", "Grumpy", "mine_train/DWARFS[5]"),
    ("More Disney", "Happy", "mine_train/DWARFS[6]"),
    ("Bluey & Star Wars", "Bluey", ref("bluey_beads.png")),
    ("Bluey & Star Wars", "Bingo", ref("bingo.png")),
    ("Bluey & Star Wars", "Grogu", ref("Baby_Yoda.jpg")),
    ("Bluey & Star Wars", "Yoda", "saber_duel_yoda/YODA_ART"),
    ("Bluey & Star Wars", "Darth Vader", "saber_duel_luke/VADER_ART"),
]


def cells_from_rows(rows, colors):
    return {(x, y): tuple(colors[c])[:3] for y, row in enumerate(rows) for x, c in enumerate(row) if c != "."}


def near(a, b, reach=40):
    return all(abs(p - q) <= reach for p, q in zip(a, b))


def erase_backdrop(cells, rgb, w, h):
    """cells without the backdrop colour that reaches the edges; the same colour inside him stays."""
    out = dict(cells)
    todo = [(x, y) for x in range(w) for y in range(h) if x in (0, w - 1) or y in (0, h - 1)]
    seen = set(todo)
    while todo:
        x, y = todo.pop()
        if (x, y) in out and not near(out[(x, y)], rgb):
            continue
        out.pop((x, y), None)
        for n in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
            if n not in seen and 0 <= n[0] < w and 0 <= n[1] < h:
                seen.add(n)
                todo.append(n)
    return out


def biggest_piece(cells):
    """The largest connected piece: drops logos, watermarks and stray cells round a character."""
    left, best = set(cells), set()
    while left:
        piece, todo = set(), [left.pop()]
        while todo:
            x, y = todo.pop()
            piece.add((x, y))
            for near_cell in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if near_cell in left:
                    left.remove(near_cell)
                    todo.append(near_cell)
        best = max(best, piece, key=len)
    return {p: cells[p] for p in best}


def load(led):
    """A function from a DECK source to {(x, y): rgb}."""
    sys.path[:0] = [led, os.path.join(led, "tools")]
    import analyze_reference
    import build_sprite_editor
    animation = build_sprite_editor.load_animation()
    sprites = build_sprite_editor.collect_sprites(animation)

    def cells(source):
        if isinstance(source, dict):
            read = analyze_reference.read_image(
                os.path.join(analyze_reference.REFERENCES, source["file"]), box=source["box"])
            rows = [source.get("rows", {}).get(i, row) for i, row in enumerate(read["rows"])]
            out = cells_from_rows(rows, read["colors"])
            if "erase" in source:
                out = erase_backdrop(out, source["erase"], len(rows[0]), len(rows))
            if "white" in source:
                left, top, right, bottom = source["white"]
                out = {(x, y): (255, 255, 255) for x in range(left, right + 1) for y in range(top, bottom + 1)} | out
            if "recolor" in source:
                old, new = source["recolor"]
                out = {p: new if near(c, old) else c for p, c in out.items()}
            return biggest_piece(out)
        if source == "castle":
            from display.fireworks.fireworks import _CASTLE_COLORS, castle_sprite
            return {(x, y): _CASTLE_COLORS[k] for x, y, k in castle_sprite(32)[0]}
        if source == "baymax":  # drawn in code: catch what he paints
            out = {}

            class Canvas:
                def SetPixel(self, x, y, r, g, b):
                    out[(x, y)] = (r, g, b)
            animation.TRANSITIONS["baymax"](64, 64).overlay(Canvas(), 2.9)
            return out
        if ":" in source:
            import importlib
            module, art = source.split(":")
            module = importlib.import_module(f"display.fireworks.actors.{module}")
            return cells_from_rows(getattr(module, art), getattr(module, art + "_COLORS"))
        return cells_from_rows(sprites[source]["rows"], sprites[source]["colors"])
    return cells


def sticker(cells):
    xs, ys = [x for x, _ in cells], [y for _, y in cells]
    x0, y0, w, h = min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    z = max(1, LONG_SIDE // max(w, h))
    size = (w * z + 2 * OUTLINE, h * z + 2 * OUTLINE)
    im = Image.new("RGBA", size)
    edge, art = ImageDraw.Draw(im), Image.new("RGBA", size)
    draw = ImageDraw.Draw(art)
    for (x, y), rgb in cells.items():
        px, py = (x - x0) * z + OUTLINE, (y - y0) * z + OUTLINE
        edge.rounded_rectangle([px - OUTLINE, py - OUTLINE, px + z - 1 + OUTLINE, py + z - 1 + OUTLINE],
                               OUTLINE, fill="white")
        draw.rectangle([px, py, px + z - 1, py + z - 1], fill=rgb)
    # Holes inside a character (eyes, a chest) that the chart left empty read as white card, not background.
    im.alpha_composite(art)
    return im


def card_for(cells, last):
    """The card colour furthest from the character's own colours, and not the one before it."""
    def clash(card):
        rgb = tuple(int(card[i:i + 2], 16) for i in (1, 3, 5))
        return sum(near(c, rgb, 70) for c in cells.values()) / len(cells)
    return min((c for c in CARDS if c != last), key=lambda c: (round(clash(c), 2), used[c]))


used = dict.fromkeys(CARDS, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--led", default=os.path.join(os.path.dirname(ROOT), "LightningLane-Live-LED"))
    cells_of = load(os.path.abspath(parser.parse_args().led))
    with ThreadPoolExecutor(4) as pool:
        all_cells = list(pool.map(lambda entry: cells_of(entry[2]), DECK))
    deck, last = [], None
    for (group, name, _), cells in zip(DECK, all_cells):
        slug = "".join(c if c.isalnum() else "-" for c in name.lower())
        im = sticker(cells)
        im.quantize(64, method=Image.Quantize.FASTOCTREE).save(
            os.path.join(ROOT, "pics", slug + ".png"), optimize=True)
        last = card_for(cells, last)
        used[last] += 1
        deck.append({"id": slug, "name": name, "group": group, "src": f"pics/{slug}.png", "card": last})
        if name == "Mickey Mouse":
            for px in (180, 192, 512):
                icon = Image.new("RGB", (px, px), CARDS[0])
                art = im.copy()
                art.thumbnail((int(px * .7), int(px * .7)))
                icon.paste(art, ((px - art.width) // 2, (px - art.height) // 2), art)
                icon.save(os.path.join(ROOT, "icons", f"icon-{px}.png"), optimize=True)
    keep = {d["id"] + ".png" for d in deck} | {"list.json"}
    for old in set(os.listdir(os.path.join(ROOT, "pics"))) - keep:
        print("no longer in the deck, delete by hand:", old)
    with open(os.path.join(ROOT, "pics", "list.json"), "w", encoding="utf-8") as f:
        json.dump([d["src"] for d in deck], f)
    with open(os.path.join(ROOT, "js", "deck.js"), "w", encoding="utf-8") as f:
        f.write("// Made by tools/build_deck.py: change its DECK, not this file.\nexport const DECK = [\n")
        f.writelines(f"  {json.dumps(d)},\n" for d in deck)
        f.write("];\n")
    print(len(deck), "pictures")


if __name__ == "__main__":
    main()
