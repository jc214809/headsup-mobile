"""
Pictures cut straight out of the sheets in tools/art: a photo of bead Pokémon on grey cloth, and a page of
Christmas stickers on white. Needs Pillow.

CUTOUTS is {name: [(sheet, box), ...]}; cutout(sheet, box) is that piece with its backdrop gone.
"""
import functools
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art")


def backdrop(sheet, rgb):
    r, g, b = rgb
    if sheet == "beads":  # grey cloth
        return max(rgb) - min(rgb) < 30 and 118 < (r + g + b) / 3 < 185
    return min(rgb) > 205  # white paper, the stickers' own edges and their soft shadows


@functools.cache
def sheet_mask(sheet):
    """The sheet, and where it isn't backdrop."""
    im = Image.open(os.path.join(ART, f"pokemon-{sheet}.png")).convert("RGB")
    mask = Image.new("L", im.size)
    mask.putdata([0 if backdrop(sheet, p) else 255 for p in im.getdata()])
    if sheet == "beads":  # drop the specks of the cloth's weave
        return im, mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    # White inside a dark outline (eyes, hat trim) is the character: only the white reaching the edge goes.
    padded = Image.new("L", (im.width + 2, im.height + 2))
    padded.paste(mask, (1, 1))
    ImageDraw.floodfill(padded, (0, 0), 128)
    return im, padded.crop((1, 1, im.width + 1, im.height + 1)).point(lambda v: 0 if v == 128 else 255)


def biggest_piece(mask):
    """Only the largest connected piece: not the snowflakes and neighbours caught in the box."""
    left = {(x, y) for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x, y))}
    best = set()
    while left:
        piece, todo = set(), [left.pop()]
        while todo:
            x, y = todo.pop()
            piece.add((x, y))
            for cell in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if cell in left:
                    left.remove(cell)
                    todo.append(cell)
        best = max(best, piece, key=len)
    out = Image.new("L", mask.size)
    for p in best:
        out.putpixel(p, 255)
    return out


def cutout(sheet, box):
    """The piece in box as RGBA, trimmed to itself. The box is rough: the piece may reach a little past it."""
    im, mask = sheet_mask(sheet)
    pad = 12 if sheet == "christmas" else 4
    box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
    out = im.crop(box).convert("RGBA")
    out.putalpha(biggest_piece(mask.crop(box)))
    return out.crop(out.getchannel("A").getbbox())


def sticker(piece, long_side, outline):
    """The piece scaled up, with the deck's white sticker edge."""
    zoom = long_side / max(piece.size)
    size = (round(piece.width * zoom), round(piece.height * zoom))
    art = piece.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60))
    out = Image.new("RGBA", (size[0] + 2 * outline, size[1] + 2 * outline))
    alpha = Image.new("L", out.size)
    alpha.paste(art.getchannel("A"), (outline, outline))
    edge = alpha.filter(ImageFilter.GaussianBlur(outline / 2)).point(lambda v: 255 if v > 8 else 0)
    white = Image.new("RGBA", out.size, "white")
    white.putalpha(ImageChops.lighter(edge, alpha))
    out.alpha_composite(white)
    out.alpha_composite(art, (outline, outline))
    return out


def _rows(sheet, *rows):
    return [(name, sheet, box) for row in rows for name, box in row]


_PIECES = _rows("beads", [
    ("Charmander", (41, 39, 102, 107)), ("Squirtle", (120, 39, 182, 107)), ("Bulbasaur", (190, 43, 265, 105)),
    ("Cyndaquil", (268, 29, 346, 103)), ("Chikorita", (340, 22, 409, 108)), ("Totodile", (415, 26, 480, 111)),
    ("Pikachu", (486, 45, 556, 116)), ("Meowth", (560, 50, 625, 118)), ("Jigglypuff", (628, 52, 694, 120)),
], [
    ("Treecko", (36, 123, 97, 204)), ("Torchic", (111, 128, 174, 208)), ("Mudkip", (180, 139, 261, 208)),
    ("Turtwig", (267, 135, 337, 210)), ("Chimchar", (344, 126, 416, 211)), ("Piplup", (420, 140, 477, 212)),
    ("Mimikyu", (479, 144, 545, 212)), ("Lucario", (552, 130, 626, 217)), ("Charizard", (626, 140, 713, 217)),
], [
    ("Oshawott", (35, 239, 95, 305)), ("Snivy", (99, 236, 175, 304)), ("Tepig", (176, 232, 244, 305)),
    ("Froakie", (258, 236, 334, 306)), ("Fennekin", (336, 238, 415, 305)), ("Chespin", (417, 229, 485, 317)),
    ("Diancie", (488, 238, 564, 322)), ("Eiscue", (656, 243, 708, 325)),
], [
    ("Litten", (26, 328, 101, 412)), ("Rowlet", (112, 347, 178, 414)), ("Popplio", (178, 347, 253, 414)),
    ("Grookey", (251, 328, 326, 409)), ("Scorbunny", (329, 321, 404, 426)), ("Sobble", (409, 331, 484, 420)),
    ("Cresselia", (503, 336, 580, 416)), ("Darkrai", (594, 341, 667, 416)),
], [
    ("Stufful", (43, 442, 114, 515)), ("Rockruff", (118, 446, 189, 513)), ("Meowstic", (190, 432, 262, 517)),
    ("Meowstic", (268, 437, 341, 519)), ("Fletchling", (345, 444, 421, 511)), ("Whimsicott", (422, 442, 500, 510)),
    ("Zacian", (509, 435, 597, 509)), ("Zamazenta", (602, 436, 687, 512)),
]) + _rows("christmas", [
    ("Pikachu", (0, 0, 154, 180)), ("Eevee", (150, 5, 305, 178)), ("Charmander", (305, 5, 455, 178)),
    ("Squirtle", (447, 5, 592, 180)), ("Bulbasaur", (585, 20, 736, 182)),
], [
    ("Jigglypuff", (0, 180, 172, 332)), ("Psyduck", (172, 172, 312, 332)), ("Gengar", (305, 180, 462, 338)),
    ("Mew", (455, 180, 600, 338)), ("Mimikyu", (592, 185, 736, 340)),
], [
    ("Lucario", (25, 325, 165, 468)), ("Piplup", (178, 335, 320, 470)), ("Rowlet", (312, 335, 455, 468)),
    ("Litten", (455, 335, 590, 468)), ("Popplio", (590, 340, 736, 478)),
], [
    ("Snorlax", (0, 462, 158, 625)), ("Sylveon", (155, 462, 312, 628)), ("Dragonite", (305, 462, 468, 628)),
    ("Gardevoir", (460, 488, 602, 630)), ("Togepi", (595, 488, 736, 630)),
], [
    ("Gyarados", (0, 628, 150, 800)), ("Chikorita", (150, 625, 318, 800)), ("Torchic", (315, 630, 460, 800)),
    ("Mudkip", (452, 625, 602, 800)), ("Chimchar", (595, 632, 736, 800)),
])
CUTOUTS = {}
for _name, _sheet, _box in _PIECES:
    CUTOUTS.setdefault(_name, []).append((_sheet, _box))
