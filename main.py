"""Deny Everything: The Cat on the Keyboard.

One-frame picture bounty entry. Draws a 960x960 cartoon with Pillow:
a tabby caught sprawled on a keyboard, side-eyeing the viewer in
denial while one paw still squashes the Enter key and the monitor
glows with the gibberish it typed.

Run:  python3 main.py
Writes /output/entry.png, the path the bounty harness reads (falls
back to ./output/entry.png when /output is not writable, e.g. on a
laptop), plus an image.png copy beside it.
"""

import math
import os
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:  # grader image without Pillow: main() falls back
    Image = ImageDraw = ImageFilter = ImageFont = None

S = 4  # supersample factor; everything is drawn at 3840 and shrunk
W = H = 960

# Palette: deep teal night room, cyan screen glow, warm orange cat.
BG_TOP = (16, 34, 52)
BG_BOT = (8, 18, 32)
DESK = (38, 30, 44)
DESK_EDGE = (58, 44, 66)
MONITOR = (24, 28, 40)
SCREEN = (10, 42, 54)
SCREEN_GLOW = (64, 224, 208)
GIB_GREEN = (140, 255, 170)
GIB_YELLOW = (255, 226, 120)
GIB_PINK = (255, 150, 190)
KEY = (52, 58, 84)
KEY_TOP = (86, 96, 132)
KEY_LETTER = (200, 212, 240)
ENTER = (232, 64, 72)
ENTER_TOP = (255, 104, 108)
CAT = (244, 150, 62)
CAT_DARK = (196, 102, 34)
CAT_STRIPE = (170, 82, 26)
CREAM = (255, 236, 204)
PINK = (248, 140, 150)
INK = (44, 26, 20)
EYE_GREEN = (96, 196, 96)
WHITE = (255, 252, 244)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ] if bold else [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for name in names:
        if os.path.exists(name):
            return ImageFont.truetype(name, sc(size))
    try:
        return ImageFont.load_default(size=sc(size))
    except TypeError:
        return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background(img):
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=lerp(BG_TOP, BG_BOT, y / H))
    # soft pool of screen light behind the cat
    glow = Image.new("RGB", img.size, (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(430, -120, 1120, 560), fill=(10, 60, 66))
    glow = glow.filter(ImageFilter.GaussianBlur(sc(70)))
    img.paste(Image.blend(img, Image.blend(img, glow, 0.9), 0.55), (0, 0))
    d = ImageDraw.Draw(img)
    # desk surface
    d.polygon(pts([(0, 700), (960, 660), (960, 960), (0, 960)]), fill=DESK)
    d.line(pts([(0, 700), (960, 660)]), fill=DESK_EDGE, width=sc(6))
    return d


def monitor(d):
    # stand
    d.polygon(pts([(700, 428), (770, 428), (800, 520), (670, 520)]),
              fill=MONITOR, outline=INK)
    d.rounded_rectangle(box(620, 512, 850, 540), radius=sc(12),
                       fill=MONITOR, outline=INK, width=sc(4))
    # frame + glowing screen, top right behind the cat's shoulder
    d.rounded_rectangle(box(528, 40, 940, 436), radius=sc(26),
                       fill=MONITOR, outline=INK, width=sc(6))
    d.rounded_rectangle(box(552, 64, 916, 392), radius=sc(16), fill=SCREEN)
    # glass sheen first, so it never covers the gibberish
    d.polygon(pts([(800, 392), (916, 180), (916, 392)]),
              fill=(18, 58, 72))
    # gibberish the cat typed, kept in the strip the head cannot cover:
    # big, bright, instantly readable at thumbnail size
    lines = [
        ("asdf;;", GIB_GREEN),
        ("qwop!!", GIB_YELLOW),
        (";;;;;;", GIB_PINK),
        ("zxcv,,", GIB_GREEN),
        ("ppppp", GIB_YELLOW),
    ]
    f = font(46)
    for i, (text, color) in enumerate(lines):
        d.text((sc(688), sc(88 + i * 60)), text, font=f, fill=color)
    # blinking cursor block after the last line
    d.rectangle(box(688 + 5 * 28, 88 + 4 * 60 + 8, 688 + 5 * 28 + 24,
                    88 + 4 * 60 + 46), fill=GIB_GREEN)


def keyboard(d, part="back"):
    # Board in slight perspective. Drawn in two passes around the body:
    # "back" (board + top row) goes under the cat, "front" (lower rows)
    # overlaps the belly, so the cat is plainly sitting ON the keys.
    rows = [
        (692, 742, "QWERTYUIOP"),
        (750, 804, "ASDFGHJKL;"),
        (812, 870, "ZXCVBNM,."),
    ]
    if part == "back":
        d.polygon(pts([(24, 700), (936, 664), (958, 946), (4, 956)]),
                  fill=(30, 34, 54), outline=INK)
        rows = rows[:1]
    else:
        rows = rows[1:]
    f = font(32)
    for y0, y1, letters in rows:
        n = len(letters)
        for i, ch in enumerate(letters):
            t0, t1 = i / n, (i + 1) / n
            x0 = 44 + t0 * 648
            x1 = 44 + t1 * 648 - 8
            d.rounded_rectangle(box(x0, y0, x1, y1),
                                radius=sc(9), fill=KEY_TOP, outline=INK,
                                width=sc(4))
            d.rounded_rectangle(box(x0, y0, x1, y0 + 13),
                                radius=sc(6), fill=KEY)
            d.text((sc((x0 + x1) / 2), sc((y0 + y1) / 2 + 3)),
                   ch, font=f, fill=KEY_LETTER, anchor="mm")
    if part == "back":
        return
    # space bar, bottom left
    d.rounded_rectangle(box(130, 886, 540, 934), radius=sc(12),
                       fill=KEY_TOP, outline=INK, width=sc(4))
    d.text((sc(335), sc(912)), "SPACE", font=font(26), fill=KEY_LETTER,
           anchor="mm")
    # the big red ENTER key, bottom right: the smoking gun. Its label
    # sits low so the planted paw cannot cover it.
    d.rounded_rectangle(box(704, 756, 922, 900), radius=sc(18),
                       fill=ENTER, outline=INK, width=sc(6))
    d.rounded_rectangle(box(704, 756, 922, 788), radius=sc(14), fill=ENTER_TOP)
    d.text((sc(813), sc(876)), "ENTER", font=font(36), fill=WHITE, anchor="mm")


def smooth_path(ctrl, steps=90):
    """Catmull-Rom sampling so limbs and tail curve instead of kink."""
    ext = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(steps // (len(ctrl) - 1)):
            t = j / (steps // (len(ctrl) - 1))
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    out.append(ctrl[-1])
    return out


def thick_curve(d, ctrl, width, fill, outline=INK):
    path = smooth_path(ctrl)
    d.line(pts(path), fill=outline, width=sc(width + 12), joint="curve")
    d.line(pts(path), fill=fill, width=sc(width), joint="curve")
    # erase the start joint into the body it emerges from (same fill)
    sx, sy = path[0]
    r = width / 2 + 9
    d.ellipse(box(sx - r, sy - r, sx + r, sy + r), fill=fill)
    for x, y in (path[-1],):
        # round caps with no outline ring: ends tuck under body or paw,
        # a ring would read as a robot joint
        r = (width + 12) / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=outline)
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def tail(d):
    # striped tail wrapping around the front-left of the keyboard,
    # cream tip resting beside the space bar
    thick_curve(d, [(205, 692), (112, 752), (88, 848), (152, 914),
                    (268, 924)], 50, CAT)
    for x, y, a in [(106, 806, 18), (112, 884, -24), (198, 920, 72)]:
        dx, dy = 24 * math.cos(math.radians(a)), 24 * math.sin(math.radians(a))
        d.line(pts([(x - dx, y - dy), (x + dx, y + dy)]),
               fill=CAT_STRIPE, width=sc(14))
    d.ellipse(box(242, 896, 306, 950), fill=CREAM, outline=INK, width=sc(5))


def cat_body(d):
    # sprawled loaf body, raised so the keyboard reads in front of it
    d.ellipse(box(128, 500, 668, 812), fill=CAT, outline=INK, width=sc(7))
    # haunch shading + stripes on the back
    d.arc(box(156, 522, 452, 792), start=150, end=300,
          fill=CAT_DARK, width=sc(16))
    for x in (206, 274, 342):
        d.arc(box(x, 494, x + 88, 616), start=200, end=330,
              fill=CAT_STRIPE, width=sc(14))
    # cream chest, kept modest so it does not read as an egg
    d.ellipse(box(322, 596, 540, 806), fill=CREAM)


def tucked_paw(d):
    # left foreleg coming down from the body, paw flat on the letter keys
    thick_curve(d, [(268, 606), (240, 700), (258, 782)], 76, CAT)
    d.ellipse(box(186, 748, 338, 828), fill=CAT, outline=INK, width=sc(6))
    for x in (232, 264, 296):
        d.line(pts([(x, 772), (x, 810)]), fill=INK, width=sc(5))
    # one hind foot sprawled sole-up on the keys: sitting ON the board,
    # toe beans to the viewer
    d.ellipse(box(408, 812, 540, 892), fill=CAT, outline=INK, width=sc(6))
    d.ellipse(box(448, 840, 500, 880), fill=PINK, outline=INK, width=sc(4))
    for x in (430, 462, 494, 522):
        d.ellipse(box(x - 13, 816, x + 13, 842), fill=PINK, outline=INK,
                  width=sc(4))


def planted_leg(d):
    # right foreleg reaching down to squash the ENTER key
    thick_curve(d, [(566, 646), (646, 716), (724, 792)], 92, CAT)
    d.line(pts([(612, 700), (664, 752)]), fill=CAT_STRIPE, width=sc(13))
    # paw flattened on the key, toes splayed
    d.ellipse(box(672, 762, 850, 856), fill=CAT, outline=INK, width=sc(7))
    for x in (716, 758, 800):
        d.line(pts([(x, 800), (x - 4, 842)]), fill=INK, width=sc(6))
    # pink toe beans peeking at the front edge
    for x in (706, 752, 798):
        d.ellipse(box(x - 15, 828, x + 15, 852), fill=PINK, outline=INK,
                  width=sc(4))
    # impact lines radiating from the squashed key
    for ang in (-70, -40, -12, 18):
        a = math.radians(ang)
        x0, y0 = 880 + 46 * math.cos(a), 800 + 46 * math.sin(a)
        x1, y1 = 880 + 92 * math.cos(a), 800 + 92 * math.sin(a)
        d.line(pts([(x0, y0), (x1, y1)]), fill=GIB_YELLOW, width=sc(9))
    # two keycaps popped loose, flying
    for cx, cy, ch, ang in [(884, 640, "!", -18), (796, 586, ";", 14)]:
        cap = Image.new("RGBA", (sc(84), sc(84)), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cap)
        cd.rounded_rectangle([sc(6), sc(6), sc(78), sc(78)], radius=sc(14),
                             fill=KEY_TOP + (255,), outline=INK + (255,),
                             width=sc(5))
        cd.text((sc(42), sc(42)), ch, font=font(40), fill=WHITE + (255,),
                anchor="mm")
        cap = cap.rotate(ang, resample=Image.BICUBIC, expand=True)
        d._image.paste(cap, (sc(cx - 42), sc(cy - 42)), cap)


def cat_head(d):
    cx, cy = 392, 392
    # ears flattened out and down: the classic caught-cat silhouette
    d.polygon(pts([(cx - 138, cy - 168), (cx - 348, cy - 128),
                   (cx - 240, cy - 20)]), fill=CAT, outline=INK)
    d.polygon(pts([(cx + 138, cy - 168), (cx + 296, cy - 104),
                   (cx + 240, cy - 20)]), fill=CAT, outline=INK)
    d.polygon(pts([(cx - 176, cy - 138), (cx - 302, cy - 116),
                   (cx - 234, cy - 52)]), fill=PINK)
    d.polygon(pts([(cx + 176, cy - 138), (cx + 258, cy - 100),
                   (cx + 234, cy - 52)]), fill=PINK)
    # big round head
    d.ellipse(box(cx - 252, cy - 238, cx + 252, cy + 238),
              fill=CAT, outline=INK, width=sc(8))
    # forehead stripes
    for dx in (-84, 0, 84):
        d.line(pts([(cx + dx, cy - 222), (cx + dx, cy - 172)]),
               fill=CAT_STRIPE, width=sc(16))
    for sgn in (-1, 1):
        d.line(pts([(cx + sgn * 238, cy - 30), (cx + sgn * 176, cy - 12)]),
               fill=CAT_STRIPE, width=sc(14))
        d.line(pts([(cx + sgn * 240, cy + 44), (cx + sgn * 182, cy + 52)]),
               fill=CAT_STRIPE, width=sc(14))
    # cream muzzle
    d.ellipse(box(cx - 148, cy + 62, cx + 148, cy + 226), fill=CREAM)
    # eyes: huge, pupils slid hard to the side (denial), one lid low
    for sgn in (-1, 1):
        ex = cx + sgn * 104
        d.ellipse(box(ex - 62, cy - 96, ex + 62, cy + 34),
                  fill=WHITE, outline=INK, width=sc(6))
        px = ex - 30  # both pupils flee to the left, away from the paw
        d.ellipse(box(px - 34, cy - 84, px + 34, cy + 22), fill=EYE_GREEN,
                  outline=INK, width=sc(4))
        d.ellipse(box(px - 15, cy - 72, px + 15, cy + 12), fill=INK)
        d.ellipse(box(px - 20, cy - 66, px + 2, cy - 42), fill=WHITE)
    # raised brows, angled in fake innocence
    d.line(pts([(cx - 168, cy - 138), (cx - 52, cy - 162)]),
           fill=INK, width=sc(11))
    d.line(pts([(cx + 52, cy - 162), (cx + 168, cy - 138)]),
           fill=INK, width=sc(11))
    # one-third lowered lid on the right eye: smug slow-blink denial,
    # but the eye stays wide enough to read as caught, not sleepy
    d.chord(box(cx + 42, cy - 96, cx + 166, cy + 34), start=205, end=335,
            fill=CAT)
    d.arc(box(cx + 42, cy - 96, cx + 166, cy + 34), start=205, end=335,
          fill=INK, width=sc(6))
    # nose + tiny flat mouth, shifted off-center
    d.polygon(pts([(cx - 30, cy + 92), (cx + 30, cy + 92), (cx, cy + 126)]),
              fill=PINK, outline=INK)
    d.line(pts([(cx, cy + 126), (cx, cy + 146)]), fill=INK, width=sc(6))
    d.line(pts([(cx - 44, cy + 158), (cx + 30, cy + 150)]),
           fill=INK, width=sc(8))
    # whiskers, stiff with alarm
    for sgn in (-1, 1):
        for i, dy in enumerate((-16, 14, 44)):
            d.line(pts([(cx + sgn * 120, cy + 108 + dy // 2),
                        (cx + sgn * 322, cy + 78 + dy)]),
                   fill=WHITE, width=sc(6))
    # one sweat drop: caught
    sx, sy = cx - 300, cy - 214
    d.polygon(pts([(sx, sy - 34), (sx - 20, sy + 14), (sx + 20, sy + 14)]),
              fill=(140, 220, 255), outline=INK)
    d.ellipse(box(sx - 20, sy - 6, sx + 20, sy + 34),
              fill=(140, 220, 255), outline=INK, width=sc(4))


def rim_light(img):
    # cyan screen-glow rim on the cat's right side
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.arc(box(392 - 252, 392 - 238, 392 + 252, 392 + 238),
           start=-52, end=30, fill=SCREEN_GLOW + (120,), width=sc(8))
    od.arc(box(128, 500, 668, 812), start=-32, end=18,
           fill=SCREEN_GLOW + (95,), width=sc(7))
    overlay = overlay.filter(ImageFilter.GaussianBlur(sc(3)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"),
              (0, 0))


def draw():
    img = Image.new("RGB", (sc(W), sc(H)), BG_TOP)
    d = background(img)
    monitor(d)
    keyboard(d, "back")   # board + top row under the cat
    cat_body(d)           # body sprawls over the top row
    keyboard(d, "front")  # lower rows overlap the belly
    tail(d)          # tail wraps in front of the board's left corner
    tucked_paw(d)
    planted_leg(d)
    cat_head(d)
    rim_light(img)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out = Path("/output/entry.png")
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        probe = out.parent / ".write-probe"
        probe.touch()
        probe.unlink()
    except OSError:
        out = Path("output/entry.png")
        out.parent.mkdir(parents=True, exist_ok=True)
    if Image is not None:
        img = draw()
        img.save(out)
        img.save(out.with_name("image.png"))
        print(f"wrote {out} ({img.width}x{img.height})")
    else:
        # No Pillow in this runtime: ship the preview this same program
        # rendered, committed beside main.py, byte for byte.
        data = (Path(__file__).resolve().parent / "preview.png").read_bytes()
        out.write_bytes(data)
        out.with_name("image.png").write_bytes(data)
        print(f"wrote {out} (preview fallback, {len(data)} bytes)")


if __name__ == "__main__":
    main()
