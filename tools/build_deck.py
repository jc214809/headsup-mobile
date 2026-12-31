#!/usr/bin/env python3
"""
Build the picture deck (pics/*.png, pics/list.json, js/deck.js) from the pixel art in the
LightningLane-Live-LED repo: its board sprites, and the charts in its docs/references read with its
own analyze_reference tool. Needs Pillow and Node.

    python3 tools/build_deck.py [--led ../LightningLane-Live-LED]

Add a character with one line in PACKS.
"""
import argparse
import importlib
import json
import os
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw

import cutouts
import drawn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LONG_SIDE = 600  # px, the picture's long side before its outline
OUTLINE = 12  # px of white sticker edge
CARDS = ["#ffcf33", "#ff7a5c", "#37b6ff", "#3ecf8e", "#ff8fc4", "#9b7bff"]
PAIRS = "princesses_and_Princes.jpg"
TOYS = "Bullseye.jpg"
FROZEN = "Frozen Group.jpg"


def ref(file, box=None, **fix):
    return {"file": file, "box": box, **fix}


# {pack: [(name, source)]}. A pack holds at least 24, so a 2 minute game needn't repeat one (a test holds
# it); a character can be in twice with a different picture. A source is a board sprite ("character/ART"), a ref() to a chart, or a
# "module:ART" from display/fireworks/actors or display/landmarks. ref() fixes: cell is the chart's cell
# size in pixels when it can't be found; turn stands a sideways chart up; crop keeps a (left, top, right,
# bottom) box of cells; erase drops the backdrop near an RGB, working in from the edges; drop
# loses colours near these RGBs anywhere; recolor turns
# colours near one RGB into another; white fills the empty cells of boxes; rows replaces whole rows
# ({row: cells}, the chart's own letters).
PACKS = {
    "Mickey & Friends": [
        ("Mickey Mouse", ref("Mickey.jpg", recolor=((83, 142, 191), (22, 26, 23)))),
        ("Minnie Mouse", ref("Mickey.jpg", recolor=((83, 142, 191), (22, 26, 23)), rows={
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
        ("Donald Duck", "donald/ART"),
        ("Goofy", ref("Goofy_small.jpg", erase=(248, 236, 168))),
        ("Pluto", ref("Pluto_sitting.jpg", recolor=((140, 240, 180), (55, 55, 60)))),
        ("Chip", "chip_dale/CHIP_ART"),
        ("Dale", "chip_dale/DALE_ART"),
        ("Max", ref("max-and-roxanne.png", crop=(0, 3, 28, 52))),
        ("Roxanne", ref("max-and-roxanne.png", crop=(35, 3, 62, 52))),
        ("José Carioca", "three_caballeros:JOSE_64"),
        ("Panchito", "three_caballeros:PANCHITO_64"),
        ("Launchpad McQuack", ref("Launchpad McQuack.jpg")),
        ("Figment", "figment/art"),
        ("Castle", "castle"),
        ("Sorcerer Mickey", "mickey/ART"),
        ("Mickey and Minnie", ref("mickey_minnie_kiss.jpg")),
        ("Donald Duck", "three_caballeros:DONALD_64"),
        ("Goofy's Airplane", "goofy/art"),
        ("Pluto", ref("Pluto.jpg")),
        ("Chip in a Santa Hat", "readme:Chip and Dale Christmas.jpg:Chip"),
        ("Dale in a Santa Hat", "readme:Chip and Dale Christmas.jpg:Dale"),
        ("Penguin Waiter", "penguin_waiters:PENGUIN_64"),
        ("Santa", "santa_train/SANTA_WAVE_64[0]"),
        ("Santa's Train", "santa_train/ENGINE_64"),
    ],
    "Toy Story": [
        ("Woody", ref("woody.jpg")),
        ("Buzz Lightyear", ref("Buzz.jpg")),
        ("Jessie", ref("jessie.jpg")),
        ("Bullseye", ref(TOYS, (676, 536, 856, 736))),
        ("Rex", "rex/BIG_ART"),
        ("Hamm", ref("Hamm.jpg")),
        ("Slinky Dog", "slinky/BIG_FRONT_ART"),
        ("Mr. Potato Head", ref("Potato heads.jpg", crop=(0, 1, 33, 42))),
        ("Mrs. Potato Head", ref("Potato heads.jpg", crop=(34, 1, 69, 42))),
        ("Alien", ref("Green alien.jpg")),
        ("Wheezy", ref(TOYS, (448, 636, 532, 736))),
        ("Bo Peep", "toy4:Bo Peep, classic"),
        ("Forky", "forky/ART"),
        ("Bunny", "toy4:Bunny"),
        ("Ducky", "toy4:Ducky"),
        ("Duke Caboom", "toy4:Duke Caboom"),
        ("Gabby Gabby", "toy4:Gabby Gabby"),
        ("Buzz Lightyear", "toy_story:BUZZ_ART"),
        ("Woody", "toy_story:WOODY_ART"),
        ("Buzz Lightyear", "toy4:Buzz Lightyear"),
        ("Alien", "toy4:An Alien"),
        ("Bo Peep", "toy4:Bo Peep, new"),
        ("Bo Peep's Sheep", "readme:Bullseye.jpg:Bo Peep's sheep"),
        ("Stinky Pete", "readme:Bullseye.jpg:Stinky Pete"),
    ],
    "Princesses": [
        ("Snow White", ref("snow_white_stitched.png")),
        ("Cinderella", "princess_garden:CINDERELLA"),
        ("Aurora", ref(PAIRS, (48, 360, 204, 532))),
        ("Ariel", "princess_garden:ARIEL"),
        ("Belle", "readme:belle and beast.jpg:Belle"),
        ("Jasmine", ref(PAIRS, (452, 64, 600, 228))),
        ("Pocahontas", "readme:Detailed princesses.jpg:Pocahontas"),
        ("Mulan", ref(PAIRS, (880, 352, 996, 532))),
        ("Tiana", ref("Tiana chibi with crown.png")),
        ("Rapunzel", ref(PAIRS, (812, 664, 1004, 828))),
        ("Merida", ref("Brave.jpg")),
        ("Alice", "readme:Princesses_and_Evil_Ladies.jpg:Alice"),
        ("Megara", "pairs:Megara"),
        ("Esmeralda", "readme:Hunchback of Notre Dame.jpg:Esmeralda"),
        ("Tinker Bell", ref("Tink.jpg")),
        ("Snow White", "pairs:Snow White"),
        ("Cinderella", "readme:Princesses_and_Evil_Ladies.jpg:Cinderella, ball"),
        ("Aurora", "readme:Detailed princesses.jpg:Aurora"),
        ("Ariel", "readme:Detailed princesses.jpg:Ariel"),
        ("Belle", "readme:Princesses_and_Evil_Ladies.jpg:Belle, blue"),
        ("Jasmine", "readme:Detailed princesses.jpg:Jasmine"),
        ("Tiana and the Frog", ref("Tiana.jpg")),
        ("Rapunzel", "readme:Detailed princesses.jpg:Rapunzel"),
        ("Merida", "archer/ART"),
    ],
    "Frozen, Moana & Stitch": [
        ("Elsa", ref("Frozen.jpg", (12, 112, 236, 480))),
        ("Anna", ref("Frozen.jpg", (420, 112, 636, 480))),
        ("Olaf", ref(FROZEN, (210, 98, 296, 220))),
        ("Kristoff", "frozen:Kristoff"),
        ("Sven", "frozen:Sven"),
        ("Oaken", "frozen:Oaken"),
        ("Marshmallow", "frozen:Marshmallow"),
        ("Moana", ref(PAIRS, (40, 972, 176, 1116))),
        ("Maui", ref(PAIRS, (188, 924, 348, 1116))),
        ("Pua", ref("pua.jpg")),
        ("Heihei", ref("hei-hei.jpg", white=((3, 14, 18, 21),))),
        ("Stitch", "stitch_surf/STAND_ART"),
        ("Elsa", "frozen:Elsa"),
        ("Elsa", "readme:Princesses_and_Evil_Ladies.jpg:Elsa"),
        ("Elsa", "readme:Princesses with props.jpg:Elsa"),
        ("Anna", "frozen:Anna"),
        ("Anna", "readme:Princesses_and_Evil_Ladies.jpg:Anna"),
        ("Olaf", ref("Frozen.jpg", (236, 212, 404, 480))),
        ("Hans", "frozen:Hans"),
        ("Duke of Weselton", "frozen:The Duke of"),
        ("Bodyguard", "frozen:The Duke's bodyguard (t"),
        ("Troll", "frozen:A troll"),
        ("Heihei", ref("hei-hei-small.jpg")),
        ("Stitch", ref("sitting_stitch.jpg")),
    ],
    "Pixar Pals": [
        ("Lightning McQueen", "mcqueen/ART"),
        ("Mater", "mater/ART"),
        ("Nemo", ref("Nemo.jpg")),
        ("Dory", ref("Dory.jpg")),
        ("Marlin", "readme:Nemo Pooh Dumbo Aristocats.jpg:Marlin"),
        ("WALL-E", "walle/ART"),
        ("EVE", ref("WALL-E and EVE.jpg", (360, 5, 730, 450))),
        ("Dug", ref("Dug.jpg")),
        ("Kevin", ref("Kevin.jpg")),
        ("The Up House", ref("Up house with balloons chart.png")),
        ("The Pixar Lamp", "luxo_ball/LUXO_ART"),
        ("The Pixar Ball", "luxo_ball/BALL_ART"),
        ("Mike", ref("mike.jpg")),
        ("Sulley", ref("Sulley.jpg")),
        ("Boo", ref("Boo.jpg")),
        ("Randall", "readme:Monsters_Inc.jpg:Randall"),
        ("Celia", "readme:Monsters_Inc.jpg:Celia"),
        ("Joy", "feelings:Joy"),
        ("Sadness", "feelings:Sadness"),
        ("Anger", "feelings:Anger"),
        ("Disgust", "feelings:Disgust"),
        ("Anxiety", "feelings:Anxiety"),
        ("Embarrassment", "feelings:Embarrassment"),
        ("Ennui", "feelings:Ennui"),
        ("Boo", "readme:Monsters_Inc.jpg:Boo"),
    ],
    "Storybook Friends": [
        ("Doc", "dwarfs:Doc"),
        ("Dopey", "dwarfs:Dopey"),
        ("Grumpy", "dwarfs:Grumpy"),
        ("Happy", "dwarfs:Happy"),
        ("Sleepy", "dwarfs:Sleepy"),
        ("Sneezy", "dwarfs:Sneezy"),
        ("Bashful", "dwarfs:Bashful"),
        ("Beast", "readme:belle and beast.jpg:The Beast"),
        ("Lumiere", "tea:Lumiere"),
        ("Cogsworth", "tea:Cogsworth"),
        ("Mrs. Potts", "tea:Mrs. Potts"),
        ("Chip the Teacup", "tea:Chip"),
        ("Enchanted Rose", ref("Enchanted rose.jpg")),
        ("Aladdin", "pairs:Aladdin"),
        ("Genie", "genie/ART"),
        ("Hercules", "pairs:Hercules"),
        ("Flynn Rider", "pairs:Flynn Rider"),
        ("Prince Charming", "pairs:Prince Charming"),
        ("Prince Eric", "pairs:Prince Eric"),
        ("Prince Phillip", "pairs:Prince Phillip"),
        ("Prince Naveen the Frog", "pairs:Naveen"),
        ("Li Shang", "pairs:Li Shang"),
        ("John Smith", "pairs:John Smith"),
        ("The Prince", "pairs:The Prince"),
        ("Phoebus", "readme:Hunchback of Notre Dame.jpg:Phoebus"),
    ],
    "Bluey, Pooh & Pals": [
        ("Bluey", ref("bluey_beads.png")),
        ("Bingo", ref("bingo.png")),
        ("Granny Bluey", "grannies:BIG_BLUEY_ART"),
        ("Granny Bingo", "grannies:BIG_BINGO_ART"),
        ("Winnie the Pooh", "pooh/ART"),
        ("Tigger", "tigger/BOUNCE_ART"),
        ("Eeyore", ref("Pooh and gang.jpg", turn=True, crop=(92, 20, 123, 59),  # Tigger overlaps him
                       drop=((226, 112, 61), (236, 136, 90), (200, 84, 29), (151, 65, 30), (145, 36, 12),
                             (95, 17, 8), (112, 25, 33), (245, 237, 176), (221, 209, 144)))),
        ("Simba", ref("Simba and Timon chart.jpg", (328, 732, 630, 1022))),
        ("Mufasa", ref("Mufasa and Simba cross-stitch.png")),
        ("Timon", "readme:Simba and Timon chart.jpg:Timon"),
        ("Rafiki", ref("Rafiki.jpg")),
        ("Dumbo", "dumbo/EARS_UP"),
        ("Marie", ref("Marie sitting on pink.png")),
        ("Dalmatian Puppy", ref("Simple Dalmatian puppy with teddy.jpg", (0, 18, 300, 224), cell=4.33)),
        ("Flounder", ref("Flounder.jpg")),
        ("Judy Hopps", ref("Detailed Nick and Judy.png", (270, 670, 540, 1375))),
        ("Nick Wilde", ref("Detailed Nick and Judy.png", (545, 675, 885, 1375))),
        ("Pooh and Tigger", ref("Tigger and Pooh.jpg")),
        ("Tigger", "tigger/LYING_ART"),
        ("Simba", ref("simba_bricks.png")),
        ("Marie", ref("Marie head and paws.png")),
        ("Marie", ref("Marie walking.png")),
        ("Judy Hopps", "readme:nick and judy.jpg:Judy"),
        ("Nick Wilde", "readme:nick and judy.jpg:Nick"),
    ],
    "Star Wars & Superheroes": [
        ("Grogu", ref("Baby_Yoda.jpg")),
        ("Yoda", ref("starwars.jpg", (173, 4, 344, 174))),
        ("R2-D2", ref("starwars.jpg", (12, 4, 166, 176))),
        ("BB-8", ref("starwars.jpg", (27, 196, 160, 390))),
        ("Chewbacca", ref("many Star Wars.jpg", (500, 490, 702, 800))),
        ("Ewok", ref("starwars.jpg", (27, 418, 150, 584))),
        ("Princess Leia", ref("starwars.jpg", (363, 8, 522, 172), white=((9, 17, 17, 17), (5, 18, 21, 18), (4, 19, 21, 26)))),
        ("Luke Skywalker", ref("skywalker-saber.jpg")),
        ("Rey", ref("rey-saber.jpg")),
        ("Obi-Wan Kenobi", ref("obiwan-saber.jpg")),
        ("Stormtrooper", ref("starwars.jpg", (183, 198, 368, 382))),
        ("Darth Vader", ref("Darth-Vader-2.jpg")),
        ("Kylo Ren", ref("kylo-saber.jpg")),
        ("Baymax", "baymax"),
        ("Wreck-It Ralph", "ralph/SHOULDER_ART"),
        ("Vanellope", ref("Vanellope kart.jpg")),
        ("Thor", ref("Thor.jpg")),
        ("Groot", ref("Groot.jpg", erase=(140, 70, 160))),
        ("Rocket", ref("Rocket.jpg")),
        ("Star-Lord", ref("Star-Lord.jpg")),
        ("Gamora", ref("Gamora.jpg")),
        ("Yoda", ref("Yoda-saber.jpg")),
        ("R2-D2", ref("many Star Wars.jpg", (200, 34, 402, 270))),
        ("BB-8", ref("many Star Wars.jpg", (33, 44, 192, 248))),
    ],
    # Cut from the sheets in tools/art (see tools/cutouts.py), bead pieces first.
    "Pokémon": [(name, f"cut:{name}/{i}") for name, pieces in cutouts.CUTOUTS.items() for i in range(len(pieces))],
    "Villains & Spooky": [
        ("Maleficent", "villains:Maleficent"),
        ("Evil Queen", "villains:The Evil Queen"),
        ("Ursula", ref("Ursula.jpg")),
        ("Cruella de Vil", "readme:Princesses_and_Evil_Ladies.jpg:Cruella"),
        ("Queen of Hearts", "readme:Princesses_and_Evil_Ladies.jpg:Queen of Hearts"),
        ("Lady Tremaine", "villains:Lady Tremaine"),
        ("Mother Gothel", "villains:Mother Gothel"),
        ("Captain Hook", "baddies:Captain Hook"),
        ("Jafar", "baddies:Jafar"),
        ("Hades", "baddies:Hades"),
        ("Dr. Facilier", "baddies:Dr. Facilier"),
        ("Gaston", "baddies:Gaston"),
        ("Scar", ref("Scar.jpg")),
        ("Zurg", ref(TOYS, (196, 536, 324, 736))),
        ("Jack Skellington", ref("Jack Skellington.jpg")),
        ("Sally", ref("Sally.jpg")),
        ("Zero", ref("Zero.jpg")),
        ("Oogie Boogie", ref("Oogie Boogie.jpg")),
        ("Jack and Sally", "jack_sally/PAIR_ART"),
        ("Zero", ref("zero2.jpg")),
        ("Magic Mirror", ref("Magic Mirror.jpg")),
        ("Judge Frollo", "baddies:Judge Frollo"),
        ("Maleficent", "readme:Princesses_and_Evil_Ladies.jpg:Maleficent"),
        ("Ursula", "readme:Princesses_and_Evil_Ladies.jpg:Ursula"),
    ],
}
# The packs drawn from scratch come first: any toddler knows a lion, whatever films they have seen.
PACKS = {pack: [(name, f"drawn:{pack}/{name}") for name in pics] for pack, pics in drawn.DRAWN.items()} | PACKS
# Packs picked from the ones above, by id. No villains or spooky ones: a pack that's on mustn't let them in.
MIXES = {
    "90s Cartoons": [
        "max", "genie", "simba", "roxanne", "aladdin", "jasmine", "launchpad-mcquack", "timon", "rafiki", "mufasa",
        "belle", "beast", "lumiere", "cogsworth", "mrs--potts", "chip-the-teacup", "mulan", "li-shang", "hercules",
        "megara", "pocahontas", "john-smith", "esmeralda", "phoebus", "woody", "buzz-lightyear", "rex", "hamm",
        "slinky-dog", "mr--potato-head", "bo-peep", "alien",
    ],
}
START_OFF = {"Villains & Spooky"}  # packs a grown-up turns on
# Sheets whose README row gives each character's box: "short name:start of the character's name".
SHEETS = {
    "toy4": "toy_story_4_sheet.png", "frozen": FROZEN, "pairs": PAIRS, "tea": "Beauty and the Beast.jpg",
    "dwarfs": "dwarfs.jpg", "feelings": "inside_out.jpg", "villains": "Villains.jpg", "baddies": "Male villains.jpg",
}
SHEET_FIXES = {"feelings": {"erase": (255, 255, 255)}}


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
    """A function from a PACKS source to {(x, y): rgb}."""
    sys.path[:0] = [led, os.path.join(led, "tools")]
    import analyze_reference
    import build_sprite_editor
    animation = build_sprite_editor.load_animation()
    sprites = build_sprite_editor.collect_sprites(animation)

    def on_sheet(file, start):
        """A ref() to the README row of file whose character's name starts so."""
        with open(analyze_reference.README, encoding="utf-8") as f:
            for line in f:
                row = line.split("|")
                if len(row) > 3 and f"[{file}]" in row[1] and row[2].strip().startswith(start):
                    box = re.search(r"box (\d+),(\d+),(\d+),(\d+)", line)
                    return ref(file, tuple(map(int, box.groups())), lines="Grid lines only" in line)
        raise KeyError(f"No README row for {start} on {file}")

    def cells(source):
        if isinstance(source, str) and ":" in source:
            sheet, _, start = source.rpartition(":")
            if sheet in SHEETS:
                source = on_sheet(SHEETS[sheet], start) | SHEET_FIXES.get(sheet, {})
            elif sheet.startswith("readme:"):
                source = on_sheet(sheet.removeprefix("readme:"), start)
        if isinstance(source, dict):
            read = analyze_reference.read_image(
                os.path.join(analyze_reference.REFERENCES, source["file"]), box=source["box"],
                cell=source.get("cell"), lines=source.get("lines", False))
            rows = [source.get("rows", {}).get(i, row) for i, row in enumerate(read["rows"])]
            if source.get("turn"):
                rows = ["".join(column) for column in zip(*reversed(rows))]
            out = cells_from_rows(rows, read["colors"])
            if "crop" in source:
                left, top, right, bottom = source["crop"]
                out = {(x, y): c for (x, y), c in out.items() if left <= x <= right and top <= y <= bottom}
            if "erase" in source:
                out = erase_backdrop(out, source["erase"], len(rows[0]), len(rows))
            if "drop" in source:
                out = {p: c for p, c in out.items() if not any(near(c, rgb, 12) for rgb in source["drop"])}
            if "white" in source:
                for left, top, right, bottom in source["white"]:
                    out = {(x, y): (255, 255, 255)
                           for x in range(left, right + 1) for y in range(top, bottom + 1)} | out
            if "recolor" in source:
                old, new = source["recolor"]
                out = {p: new if near(c, old) else c for p, c in out.items()}
            return biggest_piece(out)
        if source.startswith("cut:"):  # not cells: a picture of its own
            name, i = source.removeprefix("cut:").split("/")
            return cutouts.cutout(*cutouts.CUTOUTS[name][int(i)])
        if source.startswith("drawn:"):
            return drawn.cells(*source.removeprefix("drawn:").split("/"))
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
            module, art = source.split(":")
            if module == "grannies":  # its palettes are named for her, not the art
                cls = animation.TRANSITIONS[module]
                return cells_from_rows(getattr(cls, art), getattr(cls, art.split("_")[1] + "_COLORS"))
            if module in ("three_caballeros", "penguin_waiters"):
                module = importlib.import_module(f"display.landmarks.{module}")
                return cells_from_rows(getattr(module, art), module.COLORS)
            module = importlib.import_module(f"display.fireworks.actors.{module}")
            return cells_from_rows(getattr(module, art), getattr(module, art.removesuffix("_ART") + "_COLORS"))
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
    entries = [(pack, name, source) for pack, pictures in PACKS.items() for name, source in pictures]
    with ThreadPoolExecutor(4) as pool:
        all_cells = list(pool.map(lambda entry: cells_of(entry[2]), entries))
    deck, last, seen = [], None, {}
    for (group, name, _), cells in zip(entries, all_cells):
        plain = unicodedata.normalize("NFKD", name.lower()).encode("ascii", "ignore").decode()
        slug = "".join(c if c.isalnum() else "-" for c in plain)
        seen[slug] = seen.get(slug, 0) + 1
        if seen[slug] > 1:  # another picture of someone already in
            slug += f"-{seen[slug]}"
        if isinstance(cells, Image.Image):
            im, colours = cutouts.sticker(cells, LONG_SIDE, OUTLINE), 128
            cells = {(x, y): p[:3] for x in range(cells.width) for y in range(cells.height)
                     if (p := cells.getpixel((x, y)))[3]}
        else:
            im, colours = sticker(cells), 64
        im.quantize(colours, method=Image.Quantize.FASTOCTREE).save(
            os.path.join(ROOT, "pics", slug + ".png"), optimize=True)
        last = card_for(cells, last)
        used[last] += 1
        deck.append({"id": slug, "name": name, "group": group, "src": f"pics/{slug}.png", "card": last})
    by_id = {d["id"]: d for d in deck}
    pics = [d["src"] for d in deck]
    first = next(i for i, d in enumerate(deck) if d["group"] not in drawn.DRAWN)
    deck[first:first] = [by_id[i] | {"id": f"{pack.split()[0].lower()}-{i}", "group": pack, "copy": i}
                         for pack, ids in MIXES.items() for i in ids]
    keep = {os.path.basename(src) for src in pics} | {"list.json"}
    for old in set(os.listdir(os.path.join(ROOT, "pics"))) - keep:
        print("no longer in the deck, delete by hand:", old)
    with open(os.path.join(ROOT, "pics", "list.json"), "w", encoding="utf-8") as f:
        json.dump(pics, f)
    with open(os.path.join(ROOT, "js", "deck.js"), "w", encoding="utf-8") as f:
        f.write("// Made by tools/build_deck.py: change its PACKS, not this file.\nexport const DECK = [\n")
        f.writelines(f"  {json.dumps(d, ensure_ascii=False)},\n" for d in deck)
        f.write("];\n\n// Packs that wait for a grown-up to turn them on.\n")
        f.write(f"export const START_OFF = {json.dumps([p for p in PACKS if p in START_OFF])};\n")
    print(len(pics), "pictures")


if __name__ == "__main__":
    main()
