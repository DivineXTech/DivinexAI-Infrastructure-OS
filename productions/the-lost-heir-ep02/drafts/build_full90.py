"""THE LOST HEIR Ep.2: full 90-second cut (beat table v1.1), scratch VO.

0:00-0:30 is the approved 30-second draft, unchanged. 0:30-1:30 adds Turn 1's tail,
Turn 2 (the file), Turn 3 (the secret), the takeaway and the end card.
Run from the production folder:  python3 drafts/build_full90.py
"""
import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "look"))
import build_look as L  # noqa: E402  (shared palette, fonts, grade helpers, look frames)

W, H, FPS, DUR = L.W, L.H, 24, 90.0
REF = L.REF
VO = ROOT / "audio" / "scratch"
OUT = ROOT / "drafts"
OVER = 1.12
MONO = "/usr/share/fonts/truetype/freefont/FreeMono.ttf"
MONO_B = "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf"
SIG = "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf"

CYAN_T, CRIM_T, WARM_T = (10, 40, 60), (40, 6, 12), (30, 18, 4)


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


def report_plate():
    """Fictional Lee Global Holdings incident report on the study's marble desk.
    Returns (plate, signature focus, ACCIDENT-box focus), focus points normalized."""
    bw, bh = int(W * OVER), int(H * OVER)
    desk = L.cover(src("12_william_reserve_card.png", (0, 1380, 941, 1672)), bw, bh, 0.5)
    desk = L.grade(desk.filter(ImageFilter.GaussianBlur(4)), WARM_T, sat=0.8, bright=0.45, amount=0.2)
    pw, ph = 1000, 1240
    paper = Image.new("RGBA", (pw, ph), (236, 230, 216, 255))
    d = ImageDraw.Draw(paper)
    f = lambda p, s: ImageFont.truetype(p, s)
    d.text((70, 60), "LEE GLOBAL HOLDINGS", font=L.font(L.CINZEL, 44, 800), fill=(60, 45, 20))
    d.text((72, 118), "PRIVATE SECURITY DIVISION  ·  CONFIDENTIAL", font=f(MONO_B, 24), fill=(90, 70, 40))
    d.line((70, 165, pw - 70, 165), fill=(120, 95, 50), width=3)
    d.text((70, 200), "INCIDENT REPORT", font=f(MONO_B, 46), fill=(30, 30, 30))
    rows = [("CASE NO.", "LGH-0417"), ("SUBJECT", "ROBERT LEE"), ("NATURE", "VEHICLE INCIDENT, PCH"),
            ("FINDING", "ACCIDENT"), ("SUBJECT STATUS", "MISSING, PRESUMED LOST"), ("FURTHER ACTION", "NONE"),
            ("CASE STATUS", "CLOSED")]
    y = 300
    for k, v in rows:
        d.text((70, y), f"{k}:", font=f(MONO_B, 30), fill=(50, 50, 50))
        d.text((420, y), v, font=f(MONO, 30), fill=(25, 25, 25))
        y += 62
    d.rectangle((410, 300 + 62 * 3 - 6, 640, 300 + 62 * 3 + 40), outline=(150, 30, 30), width=3)  # ACCIDENT box
    d.line((70, 870, pw - 70, 870), fill=(160, 150, 130), width=2)
    d.text((70, 900), "AUTHORIZED BY:", font=f(MONO_B, 28), fill=(50, 50, 50))
    d.text((420, 870), "S. Lee", font=f(SIG, 96), fill=(25, 35, 90))
    d.line((410, 1000, 880, 1000), fill=(60, 60, 60), width=2)
    d.text((420, 1012), "SIMON LEE, DIRECTOR", font=f(MONO, 24), fill=(70, 70, 70))
    sc, ang = 0.74, -3.0
    paper = paper.resize((int(pw * sc), int(ph * sc)), Image.LANCZOS)
    rot = paper.rotate(ang, expand=True, resample=Image.BICUBIC)
    shadow = Image.new("RGBA", rot.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 170), (0, 0), rot.getchannel("A"))
    shadow = shadow.filter(ImageFilter.GaussianBlur(30))
    ox, oy = (bw - rot.width) // 2, (bh - rot.height) // 2
    base = desk.convert("RGBA")
    base.alpha_composite(shadow, (ox + 25, oy + 35))
    base.alpha_composite(rot, (ox, oy))
    base = L.vignette(base.convert("RGB"), 0.55)

    def at(px, py):  # paper point -> normalized plate point (PIL rotate is CCW, y down)
        dx, dy = (px - pw / 2) * sc, (py - ph / 2) * sc
        a = math.radians(ang)
        rx = dx * math.cos(a) + dy * math.sin(a)
        ry = -dx * math.sin(a) + dy * math.cos(a)
        return ((bw / 2 + rx) / bw, (bh / 2 + ry) / bh)

    return base, at(560, 935), at(525, 503)


print("building plates...")
REPORT, SIGXY, ACCXY = report_plate()
TITLE, TAKEAWAY, ENDCARD = L.f2(), L.f4(), L.f5()

# Shot: start, end, plate|still, zoom_from, zoom_to, letterbox, fx, focus(x,y)
S = lambda *a, fx=None, focus=(0.5, 0.5): (*a, fx, focus)
SHOTS = [
    # ---- 0:00-0:30 approved draft ----
    S(0.0, 3.6, plate(src("03_robert_homeless.png"), 0.12, tint=CYAN_T, sat=0.55, bright=0.62, amount=0.35,
                      rim=(L.CYAN, "right", 420, 70)), 1.00, 1.06, True, fx="rain"),
    S(3.6, 5.0, plate(src("13_chauffeur_arrival.png", (430, 980, 941, 1267)), 0.5, tint=CYAN_T, sat=0.6,
                      bright=0.7, amount=0.3), 1.04, 1.12, True, fx="bloom"),
    S(5.0, 8.0, plate(src("16_victoria_car.png", (60, 500, 900, 973)), 0.4, tint=WARM_T, sat=0.9,
                      bright=0.85, amount=0.15, rim=(L.GOLD, "left", 300, 60)), 1.00, 1.05, True),
    S(8.0, 11.0, plate(src("07_world_collage.png", (1335, 588, 1645, 703)), 0.5, tint=WARM_T, sat=1.0,
                       bright=0.9, amount=0.1, sharpen=True), 1.00, 1.10, True),
    S(11.0, 15.0, TITLE, 1.0, 1.03, False, fx="still"),
    S(15.0, 19.0, plate(src("13_chauffeur_arrival.png", (0, 0, 941, 529)), 0.5, tint=WARM_T, sat=0.9,
                        bright=0.8, amount=0.15), 1.08, 1.00, True),
    S(19.0, 22.5, plate(src("05_family_group.png", (960, 280, 1300, 471)), 0.4, tint=WARM_T, sat=0.9,
                        bright=0.85, amount=0.15, sharpen=True), 1.00, 1.05, True),
    S(22.5, 26.5, plate(src("01_simon_portrait.png"), 0.10, tint=WARM_T, sat=0.9, bright=0.8, amount=0.18,
                        rim=(L.GOLD, "left", 400, 60)), 1.00, 1.05, True),
    S(26.5, 30.0, plate(src("01_simon_portrait.png", (150, 130, 850, 524)), 0.4, tint=CRIM_T,
                        sat=0.85, bright=0.72, amount=0.3, rim=(L.CRIMSON, "left", 520, 120)), 1.00, 1.08, True),
    # ---- 0:30-0:35 Turn 1 tail: Robert takes in the estate ----
    S(30.0, 35.0, plate(src("08_series_poster.png", (400, 95, 830, 337)), 0.4, tint=WARM_T, sat=0.9,
                        bright=0.8, amount=0.15, rim=(L.CYAN, "right", 300, 50)), 1.00, 1.06, True),
    # ---- 0:35-0:55 Turn 2: the file ----
    S(35.0, 40.0, plate(src("15_william_chauffeur.png", (330, 0, 941, 344)), 0.5, tint=WARM_T, sat=0.85,
                        bright=0.6, amount=0.2), 1.00, 1.07, True),
    S(40.0, 47.0, REPORT, 1.00, 1.45, True, focus=ACCXY),
    S(47.0, 51.0, REPORT, 2.0, 2.6, True, fx="sig", focus=SIGXY),
    S(51.0, 55.0, plate(src("08_series_poster.png", (455, 60, 800, 448)), 0.3, tint=CYAN_T, sat=0.8,
                        bright=0.7, amount=0.25, rim=(L.CRIMSON, "right", 380, 90)), 1.00, 1.08, True),
    # ---- 0:55-1:15 Turn 3: the secret ----
    S(55.0, 59.0, plate(src("02_william_window_mustache.png", (600, 280, 941, 472)), 0.5, tint=CYAN_T, sat=0.8,
                        bright=0.75, amount=0.3, sharpen=True), 1.10, 1.00, True),
    S(59.0, 67.5, plate(src("01_simon_portrait.png", (0, 60, 1086, 671)), 0.4, tint=CRIM_T, sat=0.7,
                        bright=0.5, amount=0.4, rim=(L.CRIMSON, "left", 600, 130)), 1.00, 1.10, True),
    S(67.5, 70.0, plate(src("08_series_poster.png", (330, 95, 880, 404)), 0.4, tint=CYAN_T, sat=0.6,
                        bright=0.5, amount=0.4), 1.02, 1.08, True),
    S(70.0, 73.0, plate(src("01_simon_portrait.png", (150, 130, 850, 524)), 0.4, tint=CRIM_T, sat=0.85,
                        bright=0.7, amount=0.3, rim=(L.CRIMSON, "left", 520, 140)), 1.00, 1.25, True),
    S(73.0, 75.0, None, 1.0, 1.0, True, fx="black"),
    # ---- 1:15-1:30 Takeaway + end card ----
    S(75.0, 85.0, TAKEAWAY, 1.0, 1.04, False, fx="still"),
    S(85.0, 90.0, ENDCARD, 1.0, 1.02, False, fx="still"),
]


# ---- text overlays ----
def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def txt_layer(draw_fn):
    lay = layer()
    draw_fn(lay)
    return lay


def glow_on(lay, xy, text, fnt, fill, glow, radius=18, anchor="la", spacing=12):
    g = layer()
    ImageDraw.Draw(g).text(xy, text, font=fnt, fill=glow + (200,), anchor=anchor, spacing=spacing)
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(radius)))
    ImageDraw.Draw(lay).text(xy, text, font=fnt, fill=fill + (255,), anchor=anchor, spacing=spacing)


def tag_on(lay, name, role, color):
    d = ImageDraw.Draw(lay)
    d.rectangle((96, L.BAR + 60, 102, L.BAR + 140), fill=color + (255,))
    d.text((124, L.BAR + 62), name, font=L.font(L.CINZEL, 34, 700), fill=L.IVORY + (255,))
    d.text((126, L.BAR + 112), role.upper(), font=L.font(L.INTER_SB, 20), fill=L.GOLD_HI + (255,))


def cap(text, color=L.IVORY):
    return txt_layer(lambda lay: ImageDraw.Draw(lay).text(
        (W // 2, H - L.BAR // 2), text, font=L.font(L.INTER_SB, 40), fill=color + (255,), anchor="mm"))


def slug(text):  # small location card, top-left inside the frame
    return txt_layer(lambda lay: glow_on(lay, (110, L.BAR + 50), text, L.font(L.CINZEL, 40, 700),
                                         L.GOLD_HI, (0, 0, 0), 12))


SHADE_L = Image.new("RGBA", (W, H), L.OBSIDIAN + (0,))
SHADE_L.putalpha(Image.linear_gradient("L").rotate(-90, expand=True).resize((W, H)).point(lambda v: int(v * 0.85)))
C, B = L.font(L.CINZEL, 64, 600), L.font(L.CINZEL, 64, 800)
OVERLAYS = [
    # 0:00-0:30 (approved draft)
    (0.3, 3.6, txt_layer(lambda l: glow_on(l, (110, 420), "FOR YEARS HE SLEPT\nON THESE STREETS.", C, L.IVORY, (0, 0, 0)))),
    (3.95, 5.0, txt_layer(lambda l: (l.alpha_composite(SHADE_L),
                                     glow_on(l, (110, 470), "HE WAS WORTH\n$500 BILLION.", B, L.GOLD_HI, L.GOLD, 24)))),
    (5.4, 8.0, txt_layer(lambda l: tag_on(l, "VICTORIA JAMES PARKS", "The Guardian Angel", L.GOLD))),
    (22.8, 26.5, txt_layer(lambda l: tag_on(l, "UNCLE SIMON LEE", "The Antagonist", L.CRIMSON))),
    (27.0, 30.0, txt_layer(lambda l: glow_on(l, (110, 600), "NOT EVERYONE IS HAPPY\nHE'S ALIVE.",
                                             L.font(L.CINZEL, 56, 700), L.IVORY, L.CRIMSON, 20))),
    (0.15, 2.7, cap("“For years, he slept on these streets.”")),
    (2.72, 5.0, cap("“He was worth five hundred billion dollars.”")),
    (5.6, 6.9, cap("“Robert Lee.”")),
    (8.3, 10.0, cap("“Missing heir to the Lee empire.”")),
    (10.2, 11.0, cap("“Found.”")),
    (23.2, 25.8, cap("SIMON: “Welcome home, Robert.”")),
    # 0:30-1:15
    (30.5, 34.6, txt_layer(lambda l: tag_on(l, "ROBERT LEE", "The Lost Heir", L.CYAN))),
    (35.4, 39.8, slug("HIS FATHER'S STUDY")),
    (40.5, 43.5, cap("ROBERT: “The night I disappeared was called an accident.”")),
    (47.3, 50.0, cap("ROBERT: “So why did my uncle sign the report?”")),
    (55.4, 58.8, slug("THAT NIGHT")),
    (59.5, 62.4, cap("SIMON: “He wasn't supposed to come back.”", L.GOLD_HI)),
    (62.8, 67.2, cap("SIMON: “If he finds out what I did, the whole family falls.”", L.GOLD_HI)),
    (68.0, 69.8, cap("[ phone buzzes ]", (170, 165, 155))),
]
# (line number, start seconds)
VO_CUES = [(1, 0.15), (2, 2.72), (3, 5.6), (4, 8.3), (5, 10.2), (6, 23.2),
           (7, 40.5), (8, 47.3), (9, 59.5), (10, 62.8), (11, 76.0)]
FLASHES = [26.5, 70.0]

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
BLACK = Image.new("RGB", (W, H), L.OBSIDIAN)


def ease(x):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, x)))


def frame_at(t):
    s0, s1, pl, z0, z1, lb, fx, (fx_x, fx_y) = next(s for s in SHOTS if s[0] <= t < s[1])
    k = (t - s0) / (s1 - s0)
    if fx == "black":
        return BLACK.convert("RGBA")
    z = z0 + (z1 - z0) * ease(k)
    pw, ph = pl.size
    cw, ch = pw / z, ph / z
    x0 = min(max(pw * fx_x - cw / 2, 0), pw - cw)
    y0 = min(max(ph * fx_y - ch / 2, 0), ph - ch)
    fr = pl.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    if fx == "still":
        a = min(1.0, (t - s0) / 0.4, (s1 - t) / 0.4 if s1 != DUR else (s1 - t) / 0.8)
        return Image.blend(BLACK, fr, max(0.0, a)).convert("RGBA")
    fr = fr.convert("RGBA")
    if fx == "rain":
        off = int((t * 1400) % H)
        fr.alpha_composite(RAIN.crop((0, H - off, W, 2 * H - off)))
    elif fx == "bloom":
        bloom = layer()
        r = 300 + 500 * ease(k)
        ImageDraw.Draw(bloom).ellipse((1350 - r, 560 - r * 0.6, 1350 + r, 560 + r * 0.6),
                                      fill=(255, 250, 235, int(120 + 100 * k)))
        fr.alpha_composite(bloom.filter(ImageFilter.GaussianBlur(120)))
    elif fx == "sig":  # crimson glow pulses over the signature
        g = layer()
        a = int(90 * (0.5 + 0.5 * math.sin(2 * math.pi * 1.2 * (t - s0))))
        ImageDraw.Draw(g).ellipse((W / 2 - 520, H / 2 - 220, W / 2 + 520, H / 2 + 220), fill=L.CRIMSON + (a,))
        fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(140)))
    if lb:
        d = ImageDraw.Draw(fr)
        d.rectangle((0, 0, W, L.BAR), fill=L.OBSIDIAN)
        d.rectangle((0, H - L.BAR, W, H), fill=L.OBSIDIAN)
    return fr


def render(raw):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "20", "-pix_fmt", "yuv420p", str(raw)], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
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
        for f0 in FLASHES:
            if f0 <= t < f0 + 0.3:
                fr = Image.blend(fr, Image.new("RGB", (W, H), L.CRIMSON), 0.55 * (1 - (t - f0) / 0.3))
        if t < 0.25:
            fr = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), fr, t / 0.25)
        fr = L.ImageChops.add(fr, L.ImageChops.subtract(GRAIN[i % len(GRAIN)], GRAY), 1, 0)
        ff.stdin.write(fr.tobytes())
        if i % 240 == 0:
            print(f"  {t:4.1f}s", flush=True)
    ff.stdin.close()
    ff.wait()


def score_expr():
    amp = ("(between(t,5,26.5)*(0.07+0.13*max(0,(t-15)/11.5))*min(1,(t-5)/1.5)"
           "+between(t,30.5,55)*(0.06+0.10*max(0,(t-35)/20))*min(1,(t-30.5)/1.5)"
           "+between(t,55,73)*(0.16+0.08*(t-55)/18))")
    drone = (f"{amp}*(sin(2*PI*55*t)+0.6*sin(2*PI*82.41*t)+0.3*sin(2*PI*110*t))"
             "*(0.55+0.45*pow(sin(2*PI*1*t),2))")
    hits = "".join(f"+0.9*gte(t,{s})*sin(2*PI*42*(t-{s}))*exp(-2.8*(t-{s}))" for s in (4.1, 11.0, 26.5, 47.0, 70.0, 85.0))
    tick = "+between(t,40,55)*0.25*exp(-120*mod(t,1))*sin(2*PI*1800*t)"
    buzz = "+between(t,68,69.3)*0.22*lt(mod(t-68,0.6),0.35)*sin(2*PI*170*t)"
    high = "+between(t,26.8,30)*0.03*sin(2*PI*880*t)*min(1,(t-26.8)/1.5)"
    held = "+between(t,75,85)*0.06*(sin(2*PI*220*t)+0.5*sin(2*PI*330*t))*min(1,(t-75)/2)*min(1,(85-t)/0.5)"
    sting = "+gte(t,85)*0.09*(sin(2*PI*110*t)+sin(2*PI*164.81*t)+0.7*sin(2*PI*220*t))*exp(-0.7*(t-85))"
    return drone + hits + tick + buzz + high + held + sting


def mix(video, out):
    e = score_expr()
    inputs = ["-i", str(video),
              "-f", "lavfi", "-t", str(DUR), "-i", f"aevalsrc='{e}|{e}':s=48000",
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
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
                    "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", str(DUR), "-movflags", "+faststart", str(out)], check=True)


if __name__ == "__main__":
    raw = OUT / "full90_video.mp4"
    render(raw)
    print("mixing...")
    out = OUT / "THE_LOST_HEIR_EP02_full90_v1.mp4"
    mix(raw, out)
    raw.unlink()
    print(out)
