"""Zeichnet die Szene "Dit nennt man Dynamik" Frame für Frame (1080x1920, 25 fps)."""
import math, random, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 1080, 1920, 25, 7.6
OUT = "frames"
os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)

def envelope(path, offset):
    with wave.open(path) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    hop = sr // FPS
    env = [np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a), hop)]
    env = np.array(env) / (max(env) + 1e-9)
    full = np.zeros(int(DUR * FPS) + 2)
    s = int(offset * FPS)
    full[s:s + len(env)] = env[: len(full) - s]
    return full

ENV_A = envelope("lehrling.wav", 0.4)
ENV_C = envelope("chef.wav", 3.0)

# ---------- statischer Hintergrund (Berliner Altbau-Baustelle) ----------
def background():
    rnd = random.Random(3)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(1400):  # Wand mit Verlauf
        c = int(208 - y * 0.03)
        d.line([(0, y), (W, y)], fill=(c, c - 8, c - 24))
    for _ in range(9000):  # Putzflecken
        x, y = rnd.randint(0, W), rnd.randint(0, 1400)
        v = rnd.randint(-18, 10)
        d.point((x, y), fill=(190 + v, 182 + v, 165 + v))
    d.rectangle([0, 0, W, 120], fill=(232, 228, 216))  # Stuckleiste
    for x in range(0, W, 60):
        d.ellipse([x + 10, 70, x + 50, 110], outline=(200, 195, 180), width=4)
    d.rectangle([0, 120, W, 140], fill=(214, 208, 194))
    # Hohes Fenster mit Licht
    d.rectangle([700, 260, 1040, 1100], fill=(236, 240, 245), outline=(240, 238, 230), width=22)
    d.line([(870, 260), (870, 1100)], fill=(240, 238, 230), width=14)
    d.line([(700, 600), (1040, 600)], fill=(240, 238, 230), width=14)
    # abgeplatzter Putz, Ziegel sichtbar
    d.polygon([(80, 900), (230, 870), (260, 990), (120, 1040)], fill=(160, 82, 60))
    for yy in range(880, 1040, 22):
        d.line([(80, yy), (260, yy)], fill=(190, 180, 165), width=3)
    # Dielenboden
    for y in range(1400, H):
        t = (y - 1400) / 520
        d.line([(0, y), (W, y)], fill=(int(150 - 30 * t), int(105 - 25 * t), int(65 - 20 * t)))
    for x in range(-600, W + 600, 110):
        d.line([(W / 2 + (x - W / 2) * 0.35, 1400), (x, H)], fill=(95, 65, 40), width=3)
    d.rectangle([0, 1390, W, 1412], fill=(120, 90, 60))  # Fußleiste
    # Abdeckplane, Farbeimer, Leiter
    d.polygon([(0, 1700), (420, 1640), (560, 1920), (0, 1920)], fill=(225, 225, 215))
    for bx, col in [(860, (230, 230, 228)), (960, (200, 60, 40))]:
        d.rectangle([bx, 1560, bx + 90, 1680], fill=col, outline=(80, 80, 80), width=3)
        d.ellipse([bx, 1545, bx + 90, 1575], fill=(170, 170, 170), outline=(80, 80, 80), width=3)
    d.line([(60, 1500), (170, 760)], fill=(150, 150, 155), width=16)
    d.line([(200, 1500), (250, 760)], fill=(150, 150, 155), width=16)
    for k in range(8):
        y = 1450 - k * 90
        x1 = 60 + (1500 - y) * 110 / 740
        x2 = 200 + (1500 - y) * 50 / 740
        d.line([(x1, y), (x2, y)], fill=(150, 150, 155), width=10)
    # DAS schiefe Regal
    shelf = Image.new("RGBA", (520, 60), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shelf)
    sd.rectangle([0, 10, 520, 50], fill=(140, 95, 55), outline=(90, 55, 30), width=4)
    for gx in range(20, 520, 70):
        sd.line([(gx, 14), (gx + 40, 18)], fill=(115, 75, 40), width=2)
    shelf = shelf.rotate(-17, expand=True, resample=Image.BICUBIC)
    img.paste(shelf, (300, 380), shelf)
    d.rectangle([340, 430, 356, 500], fill=(70, 70, 70))      # Winkel
    d.rectangle([730, 540, 746, 640], fill=(70, 70, 70))
    # Krempel auf dem Regal, verrutscht
    d.rectangle([700, 470, 760, 555], fill=(60, 110, 160))
    d.ellipse([420, 400, 470, 450], fill=(200, 170, 60))
    return img

BG = background()

# ---------- Figuren ----------
def apprentice(d, t, mouth):
    cx, base = 330, 1760
    shake = math.sin(t * 40) * 4 if 0.4 < t < 2.3 else 0
    cx += shake
    d.rectangle([cx - 70, base - 520, cx - 10, base], fill=(55, 60, 80))   # Beine
    d.rectangle([cx + 10, base - 520, cx + 70, base], fill=(55, 60, 80))
    d.ellipse([cx - 90, base - 20, cx - 5, base + 20], fill=(40, 30, 25))
    d.ellipse([cx + 5, base - 20, cx + 90, base + 20], fill=(40, 30, 25))
    d.rounded_rectangle([cx - 120, base - 950, cx + 120, base - 480], 40, fill=(240, 110, 20))  # orange Jacke
    d.rectangle([cx - 120, base - 640, cx + 120, base - 610], fill=(220, 220, 210))  # Reflexstreifen
    d.line([(cx, base - 950), (cx, base - 480)], fill=(190, 80, 10), width=6)
    # Arm zeigt hoch zum Regal
    raise_ = min(1, max(0, (t - 0.3) / 0.25))
    hx, hy = cx + 90 + 150 * raise_, base - 900 - 420 * raise_
    d.line([(cx + 90, base - 900), (hx, hy)], fill=(240, 110, 20), width=58)
    d.ellipse([hx - 30, hy - 30, hx + 30, hy + 30], fill=(235, 190, 160))
    d.line([(hx, hy), (hx + 25, hy - 45)], fill=(235, 190, 160), width=18)
    d.line([(cx - 100, base - 900), (cx - 140, base - 560)], fill=(240, 110, 20), width=58)
    # Kopf
    hx0, hy0 = cx, base - 1080
    d.rectangle([hx0 - 30, hy0 + 90, hx0 + 30, hy0 + 140], fill=(225, 180, 150))
    d.ellipse([hx0 - 105, hy0 - 120, hx0 + 105, hy0 + 130], fill=(238, 196, 165))
    d.chord([hx0 - 110, hy0 - 135, hx0 + 110, hy0 + 20], 180, 360, fill=(100, 65, 35))  # kurze braune Haare
    # schockierte Augen + Brauen
    for ex in (-45, 45):
        d.ellipse([hx0 + ex - 26, hy0 - 30, hx0 + ex + 26, hy0 + 22], fill="white", outline=(60, 40, 30), width=3)
        d.ellipse([hx0 + ex - 9, hy0 - 12, hx0 + ex + 9, hy0 + 6], fill=(40, 30, 20))
        d.line([(hx0 + ex - 28, hy0 - 55), (hx0 + ex + 26, hy0 - 62)], fill=(80, 50, 30), width=8)
    d.line([(hx0, hy0 + 10), (hx0 - 8, hy0 + 45)], fill=(200, 150, 120), width=4)
    mo = 8 + 55 * mouth
    d.ellipse([hx0 - 28, hy0 + 60, hx0 + 28, hy0 + 60 + mo], fill=(110, 30, 35), outline=(80, 20, 20), width=3)

def boss(d, t, mouth, smoke_pts):
    cx, base = 790, 1790
    d.rectangle([cx - 90, base - 540, cx - 10, base], fill=(40, 70, 130))   # Latzhose
    d.rectangle([cx + 10, base - 540, cx + 90, base], fill=(40, 70, 130))
    d.ellipse([cx - 110, base - 20, cx, base + 22], fill=(35, 25, 20))
    d.ellipse([cx, base - 20, cx + 110, base + 22], fill=(35, 25, 20))
    d.rounded_rectangle([cx - 150, base - 980, cx + 150, base - 480], 60, fill=(120, 120, 115))  # Hemd
    d.rounded_rectangle([cx - 130, base - 820, cx + 130, base - 480], 30, fill=(45, 75, 135))  # Latz
    d.rectangle([cx - 60, base - 780, cx + 60, base - 700], fill=(35, 62, 115))
    for sx in (-110, 110):
        d.line([(cx + sx, base - 980), (cx + sx * 0.8, base - 800)], fill=(45, 75, 135), width=26)
        d.ellipse([cx + sx * 0.8 - 12, base - 812, cx + sx * 0.8 + 12, base - 788], fill=(200, 190, 90))
    d.line([(cx + 140, base - 930), (cx + 170, base - 560)], fill=(120, 120, 115), width=62)   # rechter Arm hängt
    # linker Arm: Zigarette zum Mund zwischen den Sätzen
    lift = 0.0
    if 2.35 < t < 3.0:
        lift = math.sin((t - 2.35) / 0.65 * math.pi)
    ex, ey = cx - 150, base - 930
    hx, hy = cx - 200 + 140 * lift, base - 700 - 380 * lift
    d.line([(ex, ey), (cx - 210, base - 720), (hx, hy)], fill=(120, 120, 115), width=60, joint="curve")
    d.ellipse([hx - 32, hy - 32, hx + 32, hy + 32], fill=(225, 180, 150))
    tipx, tipy = hx - 55, hy - 18
    d.line([(hx - 5, hy - 10), (tipx, tipy)], fill=(245, 245, 240), width=10)
    glow = 255 if lift > 0.6 else 200
    d.ellipse([tipx - 7, tipy - 7, tipx + 5, tipy + 5], fill=(glow, 90, 30))
    smoke_pts.append((tipx, tipy))
    # Kopf
    hx0, hy0 = cx, base - 1120
    d.rectangle([hx0 - 40, hy0 + 100, hx0 + 40, hy0 + 150], fill=(210, 160, 130))
    d.ellipse([hx0 - 115, hy0 - 120, hx0 + 115, hy0 + 145], fill=(222, 170, 140))
    d.ellipse([hx0 - 130, hy0 - 20, hx0 - 100, hy0 + 40], fill=(210, 160, 130))
    d.ellipse([hx0 + 100, hy0 - 20, hx0 + 130, hy0 + 40], fill=(210, 160, 130))
    # Schiebermütze
    d.chord([hx0 - 125, hy0 - 175, hx0 + 125, hy0 + 10], 180, 360, fill=(85, 75, 65))
    d.ellipse([hx0 - 150, hy0 - 90, hx0 + 60, hy0 - 40], fill=(75, 65, 55))
    for k in range(-100, 120, 22):
        d.line([(hx0 + k, hy0 - 160 + abs(k) * 0.4), (hx0 + k + 10, hy0 - 70)], fill=(95, 85, 72), width=3)
    # müde, entspannte Augen (halb geschlossen)
    blink = 1 if int(t * 10) % 37 == 0 else 0
    for ex2 in (-45, 45):
        d.ellipse([hx0 + ex2 - 20, hy0 - 10, hx0 + ex2 + 20, hy0 + 14], fill="white")
        d.ellipse([hx0 + ex2 - 8, hy0 - 4, hx0 + ex2 + 8, hy0 + 12], fill=(50, 40, 30))
        d.rectangle([hx0 + ex2 - 24, hy0 - 16, hx0 + ex2 + 24, hy0 + (14 if blink else 2)], fill=(222, 170, 140))
        d.line([(hx0 + ex2 - 26, hy0 - 22), (hx0 + ex2 + 24, hy0 - 22)], fill=(150, 150, 145), width=9)
    d.polygon([(hx0, hy0 + 5), (hx0 - 18, hy0 + 55), (hx0 + 14, hy0 + 55)], fill=(205, 150, 120))
    mo = 6 + 40 * mouth
    d.ellipse([hx0 - 30, hy0 + 80, hx0 + 30, hy0 + 80 + mo], fill=(90, 30, 30))
    # grauer Schnurrbart
    d.chord([hx0 - 75, hy0 + 45, hx0 + 75, hy0 + 105], 180, 360, fill=(175, 175, 170))
    d.polygon([(hx0 - 75, hy0 + 75), (hx0 - 90, hy0 + 100), (hx0 - 50, hy0 + 80)], fill=(175, 175, 170))
    d.polygon([(hx0 + 75, hy0 + 75), (hx0 + 90, hy0 + 100), (hx0 + 50, hy0 + 80)], fill=(175, 175, 170))

def subtitle(d, text, y=150):
    tw = d.textlength(text, font=FONT)
    x = (W - tw) / 2
    d.rounded_rectangle([x - 30, y - 18, x + tw + 30, y + 78], 22, fill=(0, 0, 0))
    d.text((x, y), text, font=FONT, fill=(255, 230, 80) if "Dynamik" in text else "white")

smoke = []  # (x, y, alter)
rnd = random.Random(1)
for i in range(int(DUR * FPS)):
    t = i / FPS
    img = BG.copy()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tips = []
    apprentice(d, t, ENV_A[i])
    boss(d, t, ENV_C[i], tips)
    # Rauch: von der Zigarette + großer Ausatem-Puff nach "Nee."
    if i % 2 == 0:
        smoke.append([tips[0][0], tips[0][1], 0, rnd.uniform(-0.6, 0.6)])
    if 4.05 < t < 4.5:
        smoke.append([790 + rnd.uniform(-20, 20), 680, 0, rnd.uniform(-2.5, 2.5)])
    ld = ImageDraw.Draw(layer)
    for p in smoke:
        p[2] += 1
        p[0] += p[3] + math.sin(p[2] / 6) * 0.8
        p[1] -= 2.2
        r = 10 + p[2] * 1.2
        a = max(0, 110 - p[2] * 2)
        ld.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(235, 235, 235, a))
    smoke = [p for p in smoke if p[2] < 55]
    img.paste(layer.filter(ImageFilter.GaussianBlur(8)), (0, 0), layer.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    if 0.4 <= t < 2.6:
        subtitle(d, "„Chef, dit Regal is total schief!“")
    elif 3.0 <= t < 4.2:
        subtitle(d, "„Schief? … Nee.“")
    elif t >= 4.2:
        subtitle(d, "„Dit nennt man Dynamik.“")
    img.save(f"{OUT}/{i:04d}.png")
print("ok", i + 1)
