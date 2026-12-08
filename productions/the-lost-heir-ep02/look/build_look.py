"""Build THE LOST HEIR Ep.2 look frames (1920x1080) from owner-supplied references.

Usage: python3 look/build_look.py   (run from the production folder)
"""
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps, ImageChops

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "assets" / "reference"
OUT = ROOT / "look"
W, H = 1920, 1080
BAR = 138  # 2.39:1 letterbox inside 16:9

# Palette
OBSIDIAN = (7, 8, 10)
GOLD = (212, 166, 74)
GOLD_HI = (243, 213, 138)
CRIMSON = (255, 46, 77)
CYAN = (34, 211, 238)
IVORY = (245, 241, 232)

CINZEL = str(ROOT / "assets" / "fonts" / "Cinzel.ttf")
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INTER_B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight is not None:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def cover(img, w, h, focus_y=0.4, focus_x=0.5):
    """Scale to cover w x h, cropping around a focus point."""
    s = max(w / img.width, h / img.height)
    im = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = int((im.width - w) * focus_x)
    y = int((im.height - h) * focus_y)
    return im.crop((x, y, x + w, y + h))


def grade(img, tint, sat=0.75, contrast=1.15, bright=0.85, amount=0.22):
    img = ImageEnhance.Color(img).enhance(sat)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Brightness(img).enhance(bright)
    # tint shadows: blend toward tint weighted by darkness
    lum = ImageOps.grayscale(img)
    mask = ImageOps.invert(lum).point(lambda v: int(v * amount))
    return Image.composite(Image.new("RGB", img.size, tint), img, mask)


def vignette(img, strength=0.65):
    m = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(m)
    d.ellipse((-img.width * 0.15, -img.height * 0.25, img.width * 1.15, img.height * 1.25), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(220))
    dark = Image.new("RGB", img.size, OBSIDIAN)
    return Image.composite(img, Image.blend(img, dark, strength), m)


def grain(img, amt=10, seed=7):
    random.seed(seed)
    n = Image.effect_noise(img.size, amt).convert("RGB")
    return ImageChops.add(img, ImageChops.subtract(n, Image.new("RGB", img.size, (128,) * 3)), 1, 0)


def letterbox(img):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, BAR), fill=OBSIDIAN)
    d.rectangle((0, H - BAR, W, H), fill=OBSIDIAN)
    return img


def glow_text(base, xy, text, fnt, fill, glow, radius=14, anchor="la", spacing=0):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=fnt, fill=glow + (255,), anchor=anchor, spacing=spacing)
    layer = layer.filter(ImageFilter.GaussianBlur(radius))
    base.paste(layer, (0, 0), layer)
    ImageDraw.Draw(base).text(xy, text, font=fnt, fill=fill, anchor=anchor, spacing=spacing)


def neon_line(base, xy, color, width=3, radius=10):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).line(xy, fill=color + (255,), width=width * 4)
    layer = layer.filter(ImageFilter.GaussianBlur(radius))
    base.paste(layer, (0, 0), layer)
    ImageDraw.Draw(base).line(xy, fill=color, width=width)


def caption(base, text, color=IVORY):
    """Subtitle in the lower letterbox bar."""
    f = font(INTER_SB, 40)
    ImageDraw.Draw(base).text((W // 2, H - BAR // 2), text, font=f, fill=color, anchor="mm")


def tag(base, name, role, color):
    f1 = font(CINZEL, 34, 700)
    f2 = font(INTER_SB, 20)
    d = ImageDraw.Draw(base)
    d.rectangle((96, BAR + 60, 102, BAR + 140), fill=color)
    d.text((124, BAR + 62), name, font=f1, fill=IVORY)
    d.text((126, BAR + 112), role.upper(), font=f2, fill=GOLD_HI)


def rim(img, color, side="left", width=380, alpha=120):
    g = Image.new("L", (width, img.height))
    for x in range(width):
        v = int(alpha * (1 - x / width) ** 2)
        ImageDraw.Draw(g).line((x, 0, x, img.height), fill=v)
    if side == "right":
        g = ImageOps.mirror(g)
    m = Image.new("L", img.size, 0)
    m.paste(g, (0 if side == "left" else img.width - width, 0))
    return Image.composite(Image.new("RGB", img.size, color), img, m)


def finish(img):
    return grain(letterbox(vignette(img)))


# ---------- F1 HOOK ----------
def f1():
    im = cover(Image.open(REF / "03_robert_homeless.png").convert("RGB"), W, H, focus_y=0.12)
    im = grade(im, (10, 40, 60), sat=0.55, bright=0.62, amount=0.35)
    im = rim(im, CYAN, "right", 420, 70)
    im = finish(im)
    f = font(CINZEL, 64, 600)
    glow_text(im, (110, 420), "FOR YEARS HE SLEPT\nON THESE STREETS.", f, IVORY, (0, 0, 0), 18, spacing=14)
    glow_text(im, (110, 640), "HE WAS WORTH\n$500 BILLION.", font(CINZEL, 64, 800), GOLD_HI, GOLD, 22, spacing=14)
    caption(im, "“For years he slept on these streets. He was worth five hundred billion dollars.”")
    return im


# ---------- F2 TITLE ----------
def f2():
    bg = Image.open(REF / "07_world_collage.png").convert("RGB").crop((1330, 595, 1650, 700))
    bg = cover(bg, W, H, 0.5).filter(ImageFilter.GaussianBlur(14))
    bg = ImageEnhance.Brightness(bg).enhance(0.16)
    im = vignette(bg, 0.85)
    d = ImageDraw.Draw(im)
    glow_text(im, (W // 2, 470), "THE LOST HEIR", font(CINZEL, 150, 800), GOLD_HI, GOLD, 26, anchor="mm")
    neon_line(im, (560, 580, 1360, 580), GOLD, 2, 8)
    d.text((W // 2, 640), "EPISODE 2  ·  THE HOMECOMING", font=font(INTER_SB, 34), fill=IVORY, anchor="mm")
    d.text((W // 2, 930), "A DIVINEXAI ORIGINAL SERIES", font=font(INTER_SB, 22), fill=GOLD, anchor="mm")
    return grain(im)


# ---------- F3 SIMON ----------
def f3():
    im = cover(Image.open(REF / "01_simon_portrait.png").convert("RGB"), W, H, focus_y=0.10)
    im = grade(im, (40, 6, 12), sat=0.85, bright=0.72, amount=0.28)
    im = rim(im, CRIMSON, "left", 520, 110)
    im = finish(im)
    tag(im, "UNCLE SIMON LEE", "The Antagonist", CRIMSON)
    glow_text(im, (110, 640), "NOT EVERYONE IS HAPPY\nHE'S ALIVE.", font(CINZEL, 56, 700), IVORY, CRIMSON, 20, spacing=12)
    caption(im, "“Welcome home, Robert.”")
    return im


# ---------- F4 TAKEAWAY SPLIT ----------
def f4():
    half = W // 2
    rob = Image.open(REF / "08_series_poster.png").convert("RGB").crop((455, 60, 800, 448))
    rob = grade(cover(rob, half, H, 0.3), (8, 30, 40), sat=0.9, bright=0.8, amount=0.2)
    rob = rim(rob, CYAN, "left", 300, 90)
    sim = cover(Image.open(REF / "01_simon_portrait.png").convert("RGB"), half, H, 0.12, 0.45)
    sim = grade(sim, (40, 6, 12), sat=0.85, bright=0.75, amount=0.28)
    sim = rim(sim, CRIMSON, "right", 300, 110)
    im = Image.new("RGB", (W, H))
    im.paste(rob, (0, 0))
    im.paste(sim, (half, 0))
    im = finish(im)
    shade = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shade).ellipse((half - 520, H // 2 - 200, half + 520, H // 2 + 230), fill=170)
    shade = shade.filter(ImageFilter.GaussianBlur(70))
    im = Image.composite(Image.new("RGB", (W, H), OBSIDIAN), im, shade)
    neon_line(im, (half, BAR, half, H - BAR), GOLD, 3, 12)
    glow_text(im, (half, H // 2 - 40), "ACCIDENT…", font(CINZEL, 88, 800), IVORY, CYAN, 22, anchor="mm")
    glow_text(im, (half, H // 2 + 70), "OR BETRAYAL?", font(CINZEL, 88, 800), IVORY, CRIMSON, 22, anchor="mm")
    caption(im, "“Sometimes the one who welcomes you home is the one who sent you away.”")
    return im


# ---------- F5 END CARD ----------
def f5():
    bg = cover(Image.open(REF / "13_chauffeur_arrival.png").convert("RGB"), W, H, 0.2)
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(18))).enhance(0.3)
    im = vignette(bg, 0.8)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 300), "WHO DO YOU TRUST?", font=font(INTER_SB, 30), fill=GOLD, anchor="mm")
    glow_text(im, (W // 2, 440), "COMMENT “SIMON”", font(CINZEL, 120, 800), IVORY, CRIMSON, 28, anchor="mm")
    neon_line(im, (660, 545, 1260, 545), GOLD, 2, 8)
    d.text((W // 2, 610), "EPISODE 3  ·  COMING SOON", font=font(INTER_SB, 40), fill=GOLD_HI, anchor="mm")
    d.text((W // 2, 930), "THE LOST HEIR  ·  A DIVINEXAI ORIGINAL SERIES  ·  MADE WITH DIVINEXAI",
           font=font(INTER_SB, 22), fill=(170, 165, 155), anchor="mm")
    return grain(im)


# ---------- LOOK BOARD ----------
def board(frames):
    B = Image.new("RGB", (W, H), OBSIDIAN)
    d = ImageDraw.Draw(B)
    d.text((60, 50), "THE LOST HEIR · EP. 2 · LOOK v1", font=font(CINZEL, 40, 700), fill=GOLD_HI)
    d.text((60, 105), "Black & Gold luxury base  +  two neon story accents  ·  2.39:1 letterbox in 16:9  ·  Cinzel / Inter",
           font=font(INTER_SB, 22), fill=IVORY)
    tw, th = 600, 338
    pos = [(60, 160), (660 + 0, 160), (1260, 160), (60, 540), (660, 540)]
    labels = ["0:00 HOOK — street / cyan", "0:05 TITLE — gold", "0:15 SIMON — crimson",
              "1:15 TAKEAWAY — split", "1:25 END CARD — CTA"]
    for (x, y), fr, lb in zip(pos, frames, labels):
        B.paste(fr.resize((tw - 20, th - 12)), (x, y))
        d.text((x, y + th - 4), lb, font=font(INTER_SB, 20), fill=(190, 185, 175))
    sw = [("OBSIDIAN", OBSIDIAN, "#07080A"), ("LEE GOLD", GOLD, "#D4A64A"), ("GOLD HI", GOLD_HI, "#F3D58A"),
          ("BETRAYAL CRIMSON", CRIMSON, "#FF2E4D"), ("STREET CYAN", CYAN, "#22D3EE"), ("IVORY", IVORY, "#F5F1E8")]
    for i, (n, c, hx) in enumerate(sw):
        x, y = 1270 + (i % 2) * 300, 560 + (i // 2) * 110
        d.rectangle((x, y, x + 70, y + 70), fill=c, outline=(60, 60, 60))
        d.text((x + 86, y + 10), n, font=font(INTER_SB, 20), fill=IVORY)
        d.text((x + 86, y + 40), hx, font=font(INTER_SB, 18), fill=(160, 155, 145))
    d.text((60, 1020), "References: owner-supplied AI-generated stills. Fonts: Cinzel (OFL), Inter (OFL).",
           font=font(INTER_SB, 18), fill=(120, 115, 110))
    return B


if __name__ == "__main__":
    frames = [f1(), f2(), f3(), f4(), f5()]
    names = ["F1_hook", "F2_title", "F3_simon", "F4_takeaway", "F5_endcard"]
    for n, fr in zip(names, frames):
        fr.save(OUT / f"{n}.png")
    board(frames).save(OUT / "lookboard.png")
    print("ok")
