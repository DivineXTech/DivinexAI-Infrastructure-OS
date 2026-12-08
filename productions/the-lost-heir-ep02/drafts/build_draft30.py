"""THE LOST HEIR Ep.2: 30-second draft (0:00-0:30 of the beat table).

Renders 1920x1080 @ 24 fps with PIL, pipes raw frames to ffmpeg, then mixes the
scratch VO and a synthesized score bed. Run from the production folder:
    python3 drafts/build_draft30.py
"""
import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "look"))
import build_look as L  # noqa: E402  (shared palette, fonts, grade helpers)

W, H, FPS, DUR = L.W, L.H, 24, 30.0
REF = L.REF
VO = ROOT / "audio" / "scratch"
OUT = ROOT / "drafts"
OVER = 1.12  # oversize factor for push-ins


def src(name, box=None):
    im = Image.open(REF / name).convert("RGB")
    return im.crop(box) if box else im


def plate(im, focus_y=0.4, focus_x=0.5, tint=(0, 0, 0), sat=0.8, bright=0.8, amount=0.2,
          rim=None, sharpen=False):
    bw, bh = int(W * OVER), int(H * OVER)
    p = L.cover(im, bw, bh, focus_y, focus_x)
    if sharpen:
        p = p.filter(ImageFilter.UnsharpMask(3, 120, 2))
    p = L.grade(p, tint, sat=sat, bright=bright, amount=amount)
    if rim:
        p = L.rim(p, rim[0], rim[1], int(rim[2] * OVER), rim[3])
    return L.vignette(p, 0.6)


CYAN_T, CRIM_T, WARM_T = (10, 40, 60), (40, 6, 12), (30, 18, 4)

# ---- shots: (start, end, plate, zoom_from, zoom_to, letterbox) ----
print("building plates...")
SHOTS = [
    (0.0, 3.6, plate(src("03_robert_homeless.png"), 0.12, tint=CYAN_T, sat=0.55, bright=0.62, amount=0.35,
                     rim=(L.CYAN, "right", 420, 70)), 1.00, 1.06, True),
    (3.6, 5.0, plate(src("13_chauffeur_arrival.png", (430, 980, 941, 1267)), 0.5, tint=CYAN_T, sat=0.6,
                     bright=0.7, amount=0.3), 1.04, 1.12, True),
    (5.0, 8.0, plate(src("16_victoria_car.png", (60, 500, 900, 973)), 0.4, tint=WARM_T, sat=0.9,
                     bright=0.85, amount=0.15, rim=(L.GOLD, "left", 300, 60)), 1.00, 1.05, True),
    (8.0, 11.0, plate(src("07_world_collage.png", (1335, 588, 1645, 703)), 0.5, tint=WARM_T, sat=1.0,
                      bright=0.9, amount=0.1, sharpen=True), 1.00, 1.10, True),
    (11.0, 15.0, None, 1.0, 1.0, False),  # title card
    (15.0, 19.0, plate(src("13_chauffeur_arrival.png", (0, 0, 941, 529)), 0.5, tint=WARM_T, sat=0.9,
                       bright=0.8, amount=0.15), 1.08, 1.00, True),
    (19.0, 22.5, plate(src("05_family_group.png", (960, 280, 1300, 471)), 0.4, tint=WARM_T, sat=0.9,
                       bright=0.85, amount=0.15, sharpen=True), 1.00, 1.05, True),
    (22.5, 26.5, plate(src("01_simon_portrait.png"), 0.10, tint=WARM_T, sat=0.9, bright=0.8, amount=0.18,
                       rim=(L.GOLD, "left", 400, 60)), 1.00, 1.05, True),
    (26.5, 30.0, plate(src("01_simon_portrait.png", (150, 130, 850, 524)), 0.4, tint=CRIM_T,
                       sat=0.85, bright=0.72, amount=0.3, rim=(L.CRIMSON, "left", 520, 120)), 1.00, 1.08, True),
]
TITLE = L.f2()


# ---- text overlays: (start, end, RGBA layer) ----
def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def txt_layer(draw_fn):
    lay = layer()
    draw_fn(lay)
    return lay


def glow_on(lay, xy, text, fnt, fill, glow, radius=18, anchor="la", spacing=12):
    g = layer()
    ImageDraw.Draw(g).text(xy, text, font=fnt, fill=glow + (200,), anchor=anchor, spacing=spacing)
    g = g.filter(ImageFilter.GaussianBlur(radius))
    lay.alpha_composite(g)
    ImageDraw.Draw(lay).text(xy, text, font=fnt, fill=fill + (255,), anchor=anchor, spacing=spacing)


def tag_on(lay, name, role, color):
    d = ImageDraw.Draw(lay)
    d.rectangle((96, L.BAR + 60, 102, L.BAR + 140), fill=color + (255,))
    d.text((124, L.BAR + 62), name, font=L.font(L.CINZEL, 34, 700), fill=L.IVORY + (255,))
    d.text((126, L.BAR + 112), role.upper(), font=L.font(L.INTER_SB, 20), fill=L.GOLD_HI + (255,))


def cap(text):
    def fn(lay):
        ImageDraw.Draw(lay).text((W // 2, H - L.BAR // 2), text, font=L.font(L.INTER_SB, 40),
                                 fill=L.IVORY + (255,), anchor="mm")
    return txt_layer(fn)


SHADE_L = Image.new("RGBA", (W, H), L.OBSIDIAN + (0,))
_m = Image.linear_gradient("L").rotate(-90, expand=True).resize((W, H)).point(lambda v: int(v * 0.85))
SHADE_L.putalpha(_m)
C, B = L.font(L.CINZEL, 64, 600), L.font(L.CINZEL, 64, 800)
OVERLAYS = [
    (0.3, 3.6, txt_layer(lambda l: glow_on(l, (110, 420), "FOR YEARS HE SLEPT\nON THESE STREETS.", C, L.IVORY, (0, 0, 0)))),
    (3.95, 5.0, txt_layer(lambda l: (l.alpha_composite(SHADE_L), glow_on(l, (110, 470), "HE WAS WORTH\n$500 BILLION.", B, L.GOLD_HI, L.GOLD, 24)))),
    (5.4, 8.0, txt_layer(lambda l: tag_on(l, "VICTORIA JAMES PARKS", "The Guardian Angel", L.GOLD))),
    (22.8, 26.5, txt_layer(lambda l: tag_on(l, "UNCLE SIMON LEE", "The Antagonist", L.CRIMSON))),
    (27.0, 30.0, txt_layer(lambda l: glow_on(l, (110, 600), "NOT EVERYONE IS HAPPY\nHE'S ALIVE.",
                                             L.font(L.CINZEL, 56, 700), L.IVORY, L.CRIMSON, 20))),
    # subtitles (lower letterbox bar) synced to scratch VO
    (0.15, 2.7, cap("“For years, he slept on these streets.”")),
    (2.72, 5.0, cap("“He was worth five hundred billion dollars.”")),
    (5.6, 6.9, cap("“Robert Lee.”")),
    (8.3, 10.0, cap("“Missing heir to the Lee empire.”")),
    (10.2, 11.0, cap("“Found.”")),
    (23.2, 25.8, cap("SIMON: “Welcome home, Robert.”")),
]
VO_CUES = [(1, 0.15), (2, 2.72), (3, 5.6), (4, 8.3), (5, 10.2), (6, 23.2)]

# ---- rain + grain ----
random.seed(3)
RAIN = Image.new("RGBA", (W, H * 2), (0, 0, 0, 0))
rd = ImageDraw.Draw(RAIN)
for _ in range(1400):
    x, y = random.randint(0, W), random.randint(0, H * 2)
    ln = random.randint(30, 80)
    rd.line((x, y, x - ln * 0.18, y + ln), fill=(200, 230, 255, random.randint(40, 110)), width=1)
RAIN = RAIN.filter(ImageFilter.GaussianBlur(0.6))
GRAIN = [Image.effect_noise((W, H), 6).convert("RGB") for _ in range(6)]
GRAY = Image.new("RGB", (W, H), (128, 128, 128))


def ease(x):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, x)))


def frame_at(t):
    shot = next(s for s in SHOTS if s[0] <= t < s[1])
    s0, s1, pl, z0, z1, lb = shot
    k = (t - s0) / (s1 - s0)
    if pl is None:  # title card: slow scale + fades
        z = 1.0 + 0.03 * k
        bw, bh = W / z, H / z
        fr = TITLE.resize((W, H), Image.BILINEAR, box=((W - bw) / 2, (H - bh) / 2, (W + bw) / 2, (H + bh) / 2))
        a = min(1.0, (t - s0) / 0.5, (s1 - t) / 0.4)
        fr = Image.blend(Image.new("RGB", (W, H), L.OBSIDIAN), fr, max(0.0, a))
        return fr.convert("RGBA")
    z = z0 + (z1 - z0) * ease(k)
    pw, ph = pl.size
    cw, ch = pw / z, ph / z
    x0, y0 = (pw - cw) / 2, (ph - ch) / 2
    fr = pl.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    fr = fr.convert("RGBA")
    if s0 == 0.0:  # rain on the hook
        off = int((t * 1400) % H)
        fr.alpha_composite(RAIN.crop((0, H - off, W, 2 * H - off)))
    if s0 == 3.6:  # headlight bloom
        bloom = layer()
        r = 300 + 500 * ease(k)
        ImageDraw.Draw(bloom).ellipse((1350 - r, 560 - r * 0.6, 1350 + r, 560 + r * 0.6),
                                      fill=(255, 250, 235, int(120 + 100 * k)))
        fr.alpha_composite(bloom.filter(ImageFilter.GaussianBlur(120)))
    if lb:
        d = ImageDraw.Draw(fr)
        d.rectangle((0, 0, W, L.BAR), fill=L.OBSIDIAN)
        d.rectangle((0, H - L.BAR, W, H), fill=L.OBSIDIAN)
    return fr


def render():
    raw = OUT / "draft30_video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "20", "-pix_fmt", "yuv420p", str(raw)], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        fr = frame_at(t)
        for a, b, lay in OVERLAYS:
            if a <= t < b:
                al = min(1.0, (t - a) / 0.25, (b - t) / 0.2)
                if al < 1.0:
                    lay = lay.copy()
                    lay.putalpha(lay.getchannel("A").point(lambda v, al=al: int(v * al)))
                fr.alpha_composite(lay)
        fr = fr.convert("RGB")
        if 26.5 <= t < 26.8:  # crimson flash on the turn
            fr = Image.blend(fr, Image.new("RGB", (W, H), L.CRIMSON), 0.55 * (1 - (t - 26.5) / 0.3))
        if t < 0.25:  # open from black
            fr = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), fr, t / 0.25)
        g = GRAIN[i % len(GRAIN)]
        fr = L.ImageChops.add(fr, L.ImageChops.subtract(g, GRAY), 1, 0)
        ff.stdin.write(fr.tobytes())
        if i % 72 == 0:
            print(f"  {t:4.1f}s", flush=True)
    ff.stdin.close()
    ff.wait()
    return raw


def score_and_mix(video):
    # Synthesized bed: rain (0-5.2s), sub hits, pulsing drone from 5s that swells and cuts to silence at 26.5s.
    drone = ("if(between(t,5,26.5),"
             "(0.07+0.13*max(0,(t-15)/11.5))*(sin(2*PI*55*t)+0.6*sin(2*PI*82.41*t)+0.3*sin(2*PI*110*t))"
             "*(0.55+0.45*pow(sin(2*PI*1*t),2))*min(1,(t-5)/1.5),0)")
    hit = "+0.9*gte(t,{s})*sin(2*PI*42*(t-{s}))*exp(-2.8*(t-{s}))"
    hits = "".join(hit.format(s=s) for s in (4.1, 11.0, 26.5))
    tail = "+0.03*gte(t,26.8)*sin(2*PI*880*t)*min(1,(t-26.8)/1.5)"
    expr = drone + hits + tail
    inputs = ["-i", str(video),
              "-f", "lavfi", "-t", str(DUR), "-i", f"aevalsrc='{expr}|{expr}':s=48000",
              "-f", "lavfi", "-t", "5.6", "-i", "anoisesrc=color=pink:amplitude=0.35:r=48000"]
    for n, _ in VO_CUES:
        inputs += ["-i", str(VO / f"line{n}.wav")]
    fc = ["[1:a]volume=0.55,alimiter=limit=0.9[score]",
          "[2:a]highpass=f=700,lowpass=f=7000,afade=t=out:st=4.6:d=1,aformat=channel_layouts=stereo,volume=0.35[rain]"]
    labels = []
    for j, (n, s) in enumerate(VO_CUES):
        ms = int(s * 1000)
        fc.append(f"[{3 + j}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},volume=1.6[v{j}]")
        labels.append(f"[v{j}]")
    fc.append(f"[score][rain]{''.join(labels)}amix=inputs={2 + len(labels)}:normalize=0:duration=longest,"
              f"atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")
    out = OUT / "THE_LOST_HEIR_EP02_draft30_v1.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
                    "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", str(DUR), "-movflags", "+faststart", str(out)], check=True)
    return out


if __name__ == "__main__":
    v = render()
    print("mixing...")
    print(score_and_mix(v))
