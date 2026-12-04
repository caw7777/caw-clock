"""CAW Clock 'tick tock' edit: overlays CAW Clock UI, ticking knife clock,
burn alerts, crows and slashes onto the crow-with-knife meme video, beat-synced."""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = sys.argv[1]
OUT = sys.argv[2]
A = sys.argv[3]  # assets dir
LIMIT = float(sys.argv[4]) if len(sys.argv) > 4 else None
W, H, FPS = 720, 1280, 30
DUR = 35.0
EIGHTH = float(os.environ.get('CAW_EIGHTH', 0.2554))
BEAT = 2 * EIGHTH
BAR0 = float(os.environ.get('CAW_BAR0', 0.24 + 4 * EIGHTH))       # first strong downbeat
BAR = 4 * BEAT
MUSIC = float(os.environ.get('CAW_MUSIC', 0.98))

GREEN = (46, 230, 90)
RED = (255, 64, 64)
WHITE = (255, 255, 255)
GREY = (150, 150, 150)

def font(name, size):
    return ImageFont.truetype(f"{A}/fonts/{name}", size)
BANG = {s: font("Bangers-Regular.ttf", s) for s in (34, 44, 56, 64, 80, 96, 120, 150)}
def outfit(size, wght=600):
    f = font("Outfit-wght.ttf", size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f
OUT_F = {s: outfit(s) for s in (20, 24, 28, 32, 40, 54, 70)}
OUT_SUB = outfit(30)

def load_gif(path, size):
    g = Image.open(path)
    frames, durs = [], []
    for i in range(g.n_frames):
        g.seek(i)
        frames.append(g.convert("RGBA").resize(size, Image.LANCZOS))
        durs.append(max(20, g.info.get("duration", 100)) / 1000)
    return frames, durs

def gif_at(gif, t):
    frames, durs = gif
    total = sum(durs)
    t %= total
    for f, d in zip(frames, durs):
        if t < d:
            return f
        t -= d
    return frames[-1]

FIREKNIFE = load_gif(f"{A}/memes/16-fire-knife.gif", (118, 118))
FURNACE = load_gif(f"{A}/burn/great-furnace.gif", (560, 419))
CAWVERSE = load_gif(f"{A}/memes-sdc2/01-cawverse.gif", (300, 300))
FLAME = load_gif(f"{A}/memes/15-flame-crow.gif", (200, 200))

def icon(name, s):
    return Image.open(f"{A}/chain-icons/{name}.png").convert("RGBA").resize((s, s), Image.LANCZOS)
CHAINS = [("cronos", (0, 45, 116), "4929", "+0.0%", "+4.2%"),
          ("solana", (153, 69, 255), "4856", "+0.9%", "+2.9%"),
          ("base", (0, 82, 255), "4775", "+0.3%", "+5.3%"),
          ("robinhood", (204, 255, 0), "4656", "+0.0%", "-1.7%"),
          ("bsc", (240, 185, 11), "4812", "+1.1%", "+3.6%")]
ICON40 = {c[0]: icon(c[0], 40) for c in CHAINS}
ICON80 = {c[0]: icon(c[0], 80) for c in CHAINS}
CROW = Image.open(f"{A}/caw-clock-crow-source.png").convert("RGBA")

def ease_out(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def text_outline(d, xy, s, f, fill, stroke=4, sc=(0, 0, 0), anchor="la"):
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc, anchor=anchor)

def price_text(d, x, y, digits, big, color=WHITE, anchor_center=False):
    """$0.0₈4929 like the clock."""
    fb = OUT_F[big]; fs = outfit(int(big * 0.45))
    parts = [("$0.0", fb, 0), ("8", fs, int(big * 0.62)), (digits, fb, 0)]
    widths = [d.textlength(p, font=f) for p, f, _ in parts]
    total = sum(widths)
    if anchor_center:
        x -= total / 2
    for (p, f, dy), w in zip(parts, widths):
        d.text((x, y + dy), p, font=f, fill=color, stroke_width=3, stroke_fill=(0, 0, 0))
        x += w
    return total

# ---------- static random content ----------
rnd = random.Random(7)
EMBERS = [(rnd.random(), rnd.uniform(0.6, 1.6), rnd.uniform(4, 13), rnd.uniform(-40, 40), rnd.random())
          for _ in range(160)]
STARS = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1, 3)) for _ in range(120)]

BURNS = [  # (start, route_from, route_to, amount, total burned)
    (BAR0 + 5 * BAR, "bsc", "solana", "2,000,000,000", "1,436,912,580,411"),
    (BAR0 + 11 * BAR, "cronos", "base", "4,200,000,000", "1,436,933,580,411"),
]
BURN_LEN = BAR
PRICE_ALERT = (BAR0 + 8 * BAR, BAR0 + 9 * BAR)
TICKTOCK_BIG = [BAR0 + 2 * BAR, BAR0 + 14 * BAR]
OUTRO = 31.5
CROW_FLIGHTS = [(BAR0 + 3 * BAR, 1, 260), (BAR0 + 7 * BAR, -1, 700), (BAR0 + 10 * BAR, 1, 430),
                (BAR0 + 13 * BAR, -1, 330)]
CAWS = [(BAR0 + n * BAR + 3 * BEAT + EIGHTH, n) for n in range(0, 15) if n % 2 == 1]

def beat_info(t):
    b = (t - BAR0) / BEAT
    n = math.floor(b)
    return n, b - n  # beat number, phase in beat

# ---------- elements ----------
def draw_crow(d, cx, cy, s, flap, facing):
    """Procedural crow silhouette with a tiny knife."""
    up = math.sin(flap) * 0.9
    body = [(cx - 22 * s * facing, cy), (cx + 26 * s * facing, cy - 4 * s), (cx + 34 * s * facing, cy - 10 * s),
            (cx + 44 * s * facing, cy - 8 * s), (cx + 34 * s * facing, cy - 2 * s), (cx + 22 * s * facing, cy + 6 * s),
            (cx - 18 * s * facing, cy + 8 * s), (cx - 38 * s * facing, cy + 14 * s), (cx - 34 * s * facing, cy + 2 * s)]
    d.polygon(body, fill=(10, 10, 14))
    for side in (-1, 1):
        tip = (cx - 6 * s * facing, cy - side * 0 - 46 * s * up * (1 if side == 1 else 0.6))
        wing = [(cx - 8 * s * facing, cy - 2 * s), (cx + 14 * s * facing, cy - 2 * s),
                (tip[0] + 10 * s * facing, tip[1]), tip]
        d.polygon(wing, fill=(16, 16, 22) if side == 1 else (8, 8, 10))
    # knife in beak
    bx = cx + 44 * s * facing
    d.polygon([(bx - 6 * s * facing, cy - 10 * s), (bx + 40 * s * facing, cy - 14 * s), (bx - 6 * s * facing, cy - 5 * s)],
              fill=(225, 230, 240))
    d.rectangle([min(bx - 22 * s * facing, bx - 6 * s * facing), cy - 10 * s, max(bx - 22 * s * facing, bx - 6 * s * facing), cy - 5 * s],
                fill=(110, 60, 30))
    d.ellipse([cx + 30 * s * facing - 3 * s, cy - 10 * s, cx + 30 * s * facing + 3 * s, cy - 4 * s], fill=(255, 40, 40))

def knife_hand(d, cx, cy, ang, length, width, blade=(230, 235, 245), handle=(120, 66, 30)):
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = -sa, ca
    def p(a, b):
        return (cx + ca * a + px * b, cy + sa * a + py * b)
    hl = length * 0.3
    d.polygon([p(-hl * 0.3, -width * 0.6), p(hl, -width * 0.6), p(hl, width * 0.6), p(-hl * 0.3, width * 0.6)], fill=handle)
    d.polygon([p(hl, -width), p(length, 0), p(hl, width * 0.8)], fill=blade)
    d.line([p(hl, -width * 0.2), p(length * 0.92, -width * 0.05)], fill=(255, 255, 255), width=1)

def analog_clock(layer, cx, cy, r, t):
    d = ImageDraw.Draw(layer)
    n, ph = beat_info(t)
    # the "second" hand jumps once per beat (60 beats per lap) with a small overshoot
    snap = ease_out(ph * 5) + (0.08 * math.sin(min(1, ph * 5) * math.pi) if ph < 0.2 else 0)
    sec = (n + snap) if t >= BAR0 else (t / BEAT)
    pulse = 1 + 0.06 * max(0, 1 - ph * 4) if t >= MUSIC else 1
    rr = r * pulse
    d.ellipse([cx - rr - 5, cy - rr - 5, cx + rr + 5, cy + rr + 5], fill=(0, 0, 0, 220))
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(16, 16, 20, 255), outline=GREEN, width=4)
    for i in range(12):
        a = i / 12 * math.tau
        r1 = rr * (0.72 if i % 3 == 0 else 0.82)
        d.line([(cx + math.sin(a) * r1, cy - math.cos(a) * r1), (cx + math.sin(a) * rr * 0.92, cy - math.cos(a) * rr * 0.92)],
               fill=WHITE if i % 3 == 0 else GREY, width=4 if i % 3 == 0 else 2)
    d.text((cx, cy - rr * 0.42), "CAW", font=BANG[34] if r > 60 else ImageFont.truetype(f"{A}/fonts/Bangers-Regular.ttf", int(r * 0.4)),
           fill=(255, 64, 64), anchor="mm")
    hour_a = (t / DUR) * math.tau * 0.25 + math.radians(300) - math.pi / 2
    minute_a = (t / BAR) * math.tau / 8 - math.pi / 2
    knife_hand(d, cx, cy, hour_a, rr * 0.48, rr * 0.07, blade=(190, 190, 200))
    knife_hand(d, cx, cy, minute_a, rr * 0.7, rr * 0.06, blade=(210, 210, 220))
    sec_a = sec / 60 * math.tau - math.pi / 2
    knife_hand(d, cx, cy, sec_a, rr * 0.9, rr * 0.07, blade=(255, 255, 255), handle=(200, 40, 40))
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 64, 64))

def header(layer, t, chain_idx):
    d = ImageDraw.Draw(layer)
    # gradient black bar
    grad = Image.new("L", (1, 190))
    for y in range(190):
        grad.putpixel((0, y), int(255 if y < 140 else 255 * (190 - y) / 50))
    layer.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, 190)),) * 3 + (grad.resize((W, 190)),)), (0, 0))
    thumb = gif_at(FIREKNIFE, t)
    layer.alpha_composite(thumb, (16, 14))
    d.rounded_rectangle([14, 12, 136, 134], radius=8, outline=(60, 60, 60), width=2)
    x = 152
    text_outline(d, (x, 14), "CROW WITH ", BANG[56], WHITE, 0)
    w = d.textlength("CROW WITH ", font=BANG[56])
    text_outline(d, (x + w, 14), "KNIFE", BANG[56], RED, 0)
    name = CHAINS[chain_idx][0]
    layer.alpha_composite(ICON40[name], (x, 84))
    d.text((x + 52, 82), name, font=OUT_F[40], fill=WHITE)
    # the clock's own time (counts up as the song plays), with blinking colon
    secs = int(t)
    colon = ":" if (t % 1) < 0.5 else " "
    d.text((x + 352, 82), f"07{colon}{4 + secs // 60:02d}", font=OUT_F[40], fill=WHITE)
    d.text((x + 352 + 112, 90), f"{secs % 60:02d}", font=OUT_F[28], fill=GREY)
    d.line([(14, 146), (W - 14, 146)], fill=(70, 70, 70), width=2)

def bottom_panel(layer, t, chain_idx, alert):
    d = ImageDraw.Draw(layer)
    name, col, digits, h1, h24 = CHAINS[chain_idx]
    n, ph = beat_info(t)
    # last digits jitter on beats like a live feed
    live = int(digits) + ((n * 7) % 5 - 2 if t > BAR0 else 0)
    if alert:
        live += int((t - PRICE_ALERT[0]) / (PRICE_ALERT[1] - PRICE_ALERT[0]) * 380)
    top = 935
    panel = Image.new("RGBA", (W, H - top), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rectangle([0, 50, 490, H - top], fill=(0, 0, 0, 175))
    layer.alpha_composite(panel, (0, top))
    up = not h24.startswith("-")
    pc = GREEN if up else RED
    flash = alert and int(t * 6) % 2 == 0
    price_text(d, 18, top + 60, f"{live}", 70, color=(GREEN if flash else WHITE) if alert else WHITE)
    d.text((20, top + 160), "1H", font=OUT_F[28], fill=GREY)
    d.text((64, top + 160), "+12.4%" if alert else h1, font=OUT_F[28], fill=GREEN if (alert or not h1.startswith("-")) else RED)
    d.text((230, top + 160), "24H", font=OUT_F[28], fill=GREY)
    d.text((290, top + 160), h24, font=OUT_F[28], fill=pc)
    # sparkline that draws itself each bar
    x0, x1, y0, y1 = 18, 474, top + 210, top + 320
    prog = ((t - BAR0) % (2 * BAR)) / (2 * BAR) if t > BAR0 else 0
    pts = []
    rs = random.Random(chain_idx * 31)
    v = 0.5
    for i in range(60):
        v += rs.uniform(-0.06, 0.07) * (1 if up else -1) + (0.01 if up else -0.012)
        v = min(0.95, max(0.05, v))
        pts.append((x0 + (x1 - x0) * i / 59, y1 - (y1 - y0) * v))
    if alert:
        pts[-8:] = [(x, y - (i + 1) * 9) for i, (x, y) in enumerate(pts[-8:])]
    k = max(2, int(len(pts) * (0.35 + 0.65 * prog)))
    seg = pts[:k]
    fill = seg + [(seg[-1][0], y1), (seg[0][0], y1)]
    fl = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(fl).polygon(fill, fill=pc + (60,))
    layer.alpha_composite(fl)
    d.line(seg, fill=pc, width=4)
    ex, ey = seg[-1]
    pr = 6 + 4 * max(0, 1 - ph * 3)
    d.ellipse([ex - pr, ey - pr, ex + pr, ey + pr], fill=pc)

def ticker(layer, t, chain_idx):
    d = ImageDraw.Draw(layer)
    y = 890
    up = not CHAINS[chain_idx][4].startswith("-")
    ring = GREEN if up else RED
    d.rounded_rectangle([10, y, W - 10, y + 50], radius=24, fill=(0, 0, 0, 215), outline=ring, width=3)
    strip, period = ticker_strip()
    off = int(t * 140) % period
    view = Image.new("RGBA", (W - 70, 50), (0, 0, 0, 0))
    view.alpha_composite(strip.crop((off, 0, off + W - 70, 50)), (0, 0))
    d.polygon([(30, y + 15), (30, y + 35), (46, y + 25)], fill=WHITE)
    layer.alpha_composite(view, (56, y))

_STRIP = []
def ticker_strip():
    if _STRIP:
        return _STRIP[0]
    items = [(name, dg, h1, h24) for name, _, dg, h1, h24 in CHAINS]
    strip = Image.new("RGBA", (3000, 50), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    x = 0
    for name, dg, h1, h24 in items + [("BURNED", None, None, None)]:
        if dg is None:
            sd.text((x, 8), "burned 1.43T CAW  ·  tick tock  ·", font=OUT_F[28], fill=(255, 150, 40))
            x += sd.textlength("burned 1.43T CAW  ·  tick tock  ·", font=OUT_F[28]) + 40
            continue
        strip.alpha_composite(icon(name, 30), (int(x), 10))
        x += 40
        s = f"caw $0.0"
        sd.text((x, 8), s, font=OUT_F[28], fill=WHITE); x += sd.textlength(s, font=OUT_F[28])
        sd.text((x, 22), "8", font=OUT_F[20], fill=WHITE); x += sd.textlength("8", font=OUT_F[20])
        sd.text((x, 8), dg, font=OUT_F[28], fill=WHITE); x += sd.textlength(dg, font=OUT_F[28]) + 14
        sd.text((x, 8), h24, font=OUT_F[28], fill=RED if h24.startswith("-") else GREEN)
        x += sd.textlength(h24, font=OUT_F[28]) + 48
    period = int(x)
    full = Image.new("RGBA", (period * 2, 50), (0, 0, 0, 0))
    full.alpha_composite(strip.crop((0, 0, period, 50)), (0, 0))
    full.alpha_composite(strip.crop((0, 0, period, 50)), (period, 0))
    _STRIP.append((full, period))
    return _STRIP[0]

def tick_tock_pop(layer, t):
    if t < BAR0:
        return
    n, ph = beat_info(t)
    if ph > 0.55:
        return
    word = "TICK" if n % 2 == 0 else "TOCK"
    s = 1.35 - 0.35 * ease_out(ph * 4)
    a = int(255 * (1 - max(0, ph - 0.3) / 0.25))
    f = ImageFont.truetype(f"{A}/fonts/Bangers-Regular.ttf", int(62 * s))
    img = Image.new("RGBA", (300, 120), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((150, 60), word, font=f, fill=(255, 220, 60) if word == "TICK" else (255, 255, 255),
                             stroke_width=5, stroke_fill=(0, 0, 0), anchor="mm")
    img = img.rotate(8 if word == "TICK" else -8, resample=Image.BICUBIC)
    img.putalpha(Image.eval(img.getchannel("A"), lambda v: v * a // 255))
    layer.alpha_composite(img, (W - 300 - 8, 330))

def big_tick_tock(layer, t, start):
    lt = t - start
    if not (0 <= lt < BAR):
        return
    d = ImageDraw.Draw(layer)
    words = ["TICK", "TOCK", "TICK", "TOCK"]
    i = int(lt / BEAT)
    ph = (lt % BEAT) / BEAT
    s = 1.6 - 0.6 * ease_out(ph * 3)
    f = ImageFont.truetype(f"{A}/fonts/Bangers-Regular.ttf", int(170 * s))
    img = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((W // 2, 150), words[i] + ("!" if i == 3 else ""), font=f,
                             fill=(255, 64, 64) if i % 2 else (255, 220, 60), stroke_width=9, stroke_fill=(0, 0, 0), anchor="mm")
    img = img.rotate((-1) ** i * 6, resample=Image.BICUBIC)
    layer.alpha_composite(img, (0, 520))

def slash(layer, t):
    """Knife slash on every other bar's downbeat."""
    if t < BAR0:
        return
    k = math.floor((t - BAR0) / BAR)
    lt = t - (BAR0 + k * BAR)
    if k % 2 or lt > 0.28:
        return
    p = lt / 0.28
    rs = random.Random(k)
    y0 = rs.uniform(300, 700); y1 = y0 + rs.uniform(-260, 260)
    head = ease_out(p * 2.2)
    tail = ease_out(max(0, p - 0.25) * 1.6)
    xa, xb = -40 + (W + 80) * tail, -40 + (W + 80) * head
    ya, yb = y0 + (y1 - y0) * tail, y0 + (y1 - y0) * head
    sl = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sl)
    sd.line([(xa, ya), (xb, yb)], fill=(255, 255, 255, 255), width=14)
    sd.line([(xa, ya + 10), (xb, yb + 10)], fill=(255, 40, 40, 200), width=6)
    glow = sl.filter(ImageFilter.GaussianBlur(10))
    layer.alpha_composite(glow)
    layer.alpha_composite(sl)

def shake(t):
    if t < BAR0:
        return 0, 0, 1.0
    n, ph = beat_info(t)
    z = 1 + 0.035 * max(0, 1 - ph * 3)
    k = math.floor((t - BAR0) / BAR)
    lt = t - (BAR0 + k * BAR)
    if k % 2 == 0 and lt < 0.2:
        r = random.Random(int(t * 100))
        return r.randint(-10, 10), r.randint(-10, 10), z + 0.03
    return 0, 0, z

def embers(layer, t, strength, origin_y=H):
    d = ImageDraw.Draw(layer)
    for x0, sp, sz, drift, off in EMBERS:
        life = ((t * sp * 0.6) + off) % 1
        x = x0 * W + math.sin((t + off * 9) * 3) * drift
        y = origin_y - life * (H * 0.9)
        a = int(255 * strength * (1 - life))
        if a <= 0:
            continue
        c = (255, int(220 - 170 * life), int(60 - 60 * life))
        s = sz * (1 - life * 0.6)
        d.ellipse([x - s, y - s, x + s, y + s], fill=c + (a,))

def burn_alert(frame, layer, t, burn):
    start, frm, to, amount, total = burn
    lt = t - start
    if not (0 <= lt < BURN_LEN):
        return frame
    p_in = ease_out(lt / 0.25)
    p_out = 1 - max(0, (lt - BURN_LEN + 0.25) / 0.25)
    k = p_in * p_out
    tint = Image.new("RGBA", (W, H), (60, 0, 0, int(180 * k)))
    frame.alpha_composite(tint)
    embers(layer, t, k)
    fur = gif_at(FURNACE, t).copy()
    fur.putalpha(int(255 * k))
    layer.alpha_composite(fur, ((W - 560) // 2, 250 + int(40 * (1 - p_in))))
    d = ImageDraw.Draw(layer)
    sh = 1.2 - 0.2 * ease_out(lt / 0.3)
    f = ImageFont.truetype(f"{A}/fonts/Bangers-Regular.ttf", int(120 * sh))
    a = int(255 * k)
    blink = (255, 170, 30) if int(lt * 8) % 2 else (255, 64, 40)
    d.text((W // 2, 215), "BURN ALERT", font=f, fill=blink + (a,), stroke_width=8, stroke_fill=(0, 0, 0, a), anchor="mm")
    y = 700
    box = [40, y, W - 40, y + 190]
    d.rounded_rectangle(box, radius=20, fill=(0, 0, 0, int(220 * k)), outline=(255, 120, 30, a), width=4)
    layer.alpha_composite(_fade(ICON80[frm], k), (80, y + 20))
    layer.alpha_composite(_fade(ICON80[to], k), (W - 160, y + 20))
    # moving arrow
    ax = 190 + (W - 380) * ((lt * 1.5) % 1)
    d.text((W // 2, y + 55), f"{frm} to {to}", font=OUT_F[40], fill=(255, 255, 255, a), anchor="mm")
    d.polygon([(ax, y + 92), (ax + 30, y + 102), (ax, y + 112)], fill=(255, 150, 40, a))
    d.text((W // 2, y + 150), f"{amount} CAW bridged", font=OUT_F[32], fill=(220, 220, 220, a), anchor="mm")
    d.text((W // 2, y + 240), "0.5% BURNED", font=BANG[80], fill=(255, 200, 60, a), stroke_width=6, stroke_fill=(0, 0, 0, a), anchor="mm")
    d.text((W // 2, y + 310), f"total {total}", font=OUT_F[32], fill=(255, 170, 120, a), stroke_width=3, stroke_fill=(0, 0, 0, a), anchor="mm")
    return frame

def _fade(img, k):
    im = img.copy()
    im.putalpha(Image.eval(im.getchannel("A"), lambda v: int(v * k)))
    return im

def crows(layer, t):
    d = ImageDraw.Draw(layer)
    for start, facing, y in CROW_FLIGHTS:
        lt = t - start
        dur = 2.6
        if 0 <= lt < dur:
            p = lt / dur
            x = -120 + (W + 240) * p if facing == 1 else W + 120 - (W + 240) * p
            yy = y + math.sin(p * 6) * 30
            draw_crow(d, x, yy, 1.5, lt * 14, facing)
            draw_crow(d, x - 140 * facing, yy + 70, 1.0, lt * 14 + 1.3, facing)

def caw_bubble(layer, t):
    for start, n in CAWS:
        lt = t - start
        if 0 <= lt < 0.55:
            s = ease_out(lt / 0.12)
            a = int(255 * (1 - max(0, lt - 0.35) / 0.2))
            img = Image.new("RGBA", (260, 170), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.ellipse([10, 10, 250, 130], fill=(255, 255, 255), outline=(0, 0, 0), width=5)
            d.polygon([(60, 115), (40, 165), (110, 122)], fill=(255, 255, 255), outline=(0, 0, 0))
            d.line([(62, 118), (108, 120)], fill=(255, 255, 255), width=6)
            d.text((130, 70), "CAW!" if n % 4 == 1 else "CAW CAW", font=BANG[56] if n % 4 == 1 else BANG[44],
                   fill=(0, 0, 0), anchor="mm")
            sz = (max(1, int(260 * s)), max(1, int(170 * s)))
            img = img.resize(sz, Image.BICUBIC)
            img.putalpha(Image.eval(img.getchannel("A"), lambda v: v * a // 255))
            x = 40 if n % 4 == 1 else W - 300
            layer.alpha_composite(img, (x, 560 - sz[1] // 2))

def device_mock(t, lt):
    """A CAW Clock (240x240 screen at 2x) showing the price screen."""
    S = 480
    scr = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    d = ImageDraw.Draw(scr)
    name, col, dg, h1, h24 = CHAINS[int(lt / 0.9) % 5]
    th = gif_at(FIREKNIFE, t).resize((112, 112))
    scr.alpha_composite(th, (6, 6))
    d.text((128, 6), "CROW WITH", font=BANG[44], fill=WHITE)
    d.text((128 + d.textlength("CROW WITH ", font=BANG[44]), 6), "KNIFE", font=BANG[44], fill=RED)
    scr.alpha_composite(icon(name, 34), (128, 66))
    d.text((170, 64), name, font=OUT_F[32], fill=WHITE)
    d.text((S - 10, 64), "07:" + f"{4 + int(t)//60:02d}", font=OUT_F[32], fill=WHITE, anchor="ra")
    d.line([(6, 124), (S - 6, 124)], fill=(70, 70, 70), width=2)
    price_text(d, 10, 132, dg, 70)
    d.text((10, 230), "1H", font=OUT_F[24], fill=GREY); d.text((46, 230), h1, font=OUT_F[24], fill=GREEN)
    d.text((200, 230), "24H", font=OUT_F[24], fill=GREY)
    d.text((250, 230), h24, font=OUT_F[24], fill=RED if h24.startswith("-") else GREEN)
    up = not h24.startswith("-")
    pc = GREEN if up else RED
    rs = random.Random(hash(name) & 255); v = 0.5; pts = []
    for i in range(50):
        v = min(0.95, max(0.05, v + rs.uniform(-0.05, 0.06) * (1 if up else -1)))
        pts.append((6 + (S - 12) * i / 49, 340 - 70 * v))
    d.polygon(pts + [(S - 6, 340), (6, 340)], fill=pc + (50,))
    d.line(pts, fill=pc, width=3)
    for i, (lab, val) in enumerate([("liq", "$732K"), ("vol", "$8K"), ("mcap", "$3.8M")]):
        x = 6 + i * 158
        d.rounded_rectangle([x, 348, x + 150, 420], radius=12, outline=(200, 200, 200), width=2)
        d.text((x + 75, 366), lab, font=OUT_F[24], fill=GREY, anchor="mm")
        d.text((x + 75, 400), val, font=OUT_F[32], fill=WHITE, anchor="mm")
    d.rounded_rectangle([6, 428, S - 6, 472], radius=20, outline=pc, width=3)
    d.text((40, 434), f"caw $0.0", font=OUT_F[24], fill=WHITE)
    d.text((40 + d.textlength("caw $0.0", font=OUT_F[24]), 446), "8", font=OUT_F[20], fill=WHITE)
    d.text((40 + d.textlength("caw $0.08", font=OUT_F[24]), 434), dg, font=OUT_F[24], fill=WHITE)
    d.text((S - 20, 434), f"{h1} {h24}", font=OUT_F[24], fill=pc, anchor="ra")
    # bezel
    dev = Image.new("RGBA", (S + 80, S + 150), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dev)
    dd.rounded_rectangle([0, 0, S + 80, S + 150], radius=40, fill=(28, 28, 32), outline=(80, 80, 90), width=4)
    dd.rounded_rectangle([30, 30, S + 50, S + 50], radius=10, fill=(0, 0, 0))
    dev.alpha_composite(scr, (40, 40))
    dd.text(((S + 80) // 2, S + 95), "CAW CLOCK", font=BANG[44], fill=(220, 220, 220), anchor="mm")
    return dev

def outro(frame, layer, t):
    lt = t - OUTRO
    if lt < 0:
        return frame
    k = ease_out(lt / 0.5)
    frame.alpha_composite(Image.new("RGBA", (W, H), (5, 5, 12, int(215 * k))))
    ImageDraw.Draw(frame).rectangle([0, 0, W, 90], fill=(5, 5, 12, 255))
    d = ImageDraw.Draw(layer)
    for x, y, s in STARS:
        tw = 0.5 + 0.5 * math.sin(t * 5 + x)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(200, 190, 255, int(200 * k * tw)))
    cv = _fade(gif_at(CAWVERSE, t), 0.55 * k)
    layer.alpha_composite(cv.resize((560, 560)), (80, 120))
    dev = device_mock(t, lt)
    sc = 0.6 + 0.4 * ease_out(lt / 0.6)
    dev = dev.resize((int(dev.width * sc), int(dev.height * sc)), Image.LANCZOS)
    dev = _fade(dev, k)
    layer.alpha_composite(dev, ((W - dev.width) // 2, 330 + (630 - dev.height) // 2))
    a = int(255 * k)
    n, ph = beat_info(t)
    word = "TICK" if n % 2 == 0 else "TOCK"
    f = ImageFont.truetype(f"{A}/fonts/Bangers-Regular.ttf", int(130 * (1.15 - 0.15 * ease_out(ph * 4))))
    d.text((W // 2, 170), word, font=f, fill=((255, 220, 60) if word == "TICK" else (255, 64, 64)) + (a,),
           stroke_width=8, stroke_fill=(0, 0, 0, a), anchor="mm")
    d.text((W // 2, 1060), "the crow always knows the time", font=OUT_F[32], fill=(230, 230, 230, a), anchor="mm")
    d.text((W // 2, 1110), "live $CAW on your desk  ·  5 chains  ·  burn alerts", font=OUT_F[24], fill=(170, 170, 170, a), anchor="mm")
    d.text((W // 2, 1180), "github.com/caw7777/caw-clock", font=OUT_F[28], fill=(46, 230, 90, a), anchor="mm")
    return frame

def intro(frame, layer, t):
    """Before the beat drops: black, knife clock winds up, then slash reveal."""
    if t >= MUSIC + 0.3:
        return frame
    k = 1 if t < MUSIC else 1 - (t - MUSIC) / 0.3
    frame.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * k))))
    if t < MUSIC:
        analog_clock(layer, W // 2, 560, 200, t * 12)
        d = ImageDraw.Draw(layer)
        d.text((W // 2, 870), "CAW O'CLOCK", font=BANG[96], fill=(255, 64, 64), stroke_width=6, stroke_fill=(0, 0, 0), anchor="mm")
    return frame

def compose(src, t):
    frame = src.convert("RGBA")
    dx, dy, z = shake(t)
    if z != 1 or dx or dy:
        zw, zh = int(W * z), int(H * z)
        big = frame.resize((zw, zh), Image.BILINEAR)
        ox, oy = (zw - W) // 2 - dx, (zh - H) // 2 - dy
        frame = big.crop((ox, oy, ox + W, oy + H))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bar_i = max(0, math.floor((t - BAR0) / BAR))
    chain_idx = (bar_i // 1) % 5
    alert = PRICE_ALERT[0] <= t < PRICE_ALERT[1]
    if alert:
        chain_idx = 1
        g = int(70 * (0.5 + 0.5 * math.sin(t * 20)))
        frame.alpha_composite(Image.new("RGBA", (W, H), (0, 255, 80, g // 2)))
    in_burn = any(b[0] <= t < b[0] + BURN_LEN for b in BURNS)
    if t < OUTRO:
        crows(layer, t)
        header(layer, t, chain_idx)
        if t >= MUSIC:
            analog_clock(layer, W - 78, 250, 62, t)
        if not in_burn and t >= MUSIC:
            ticker(layer, t, chain_idx)
            bottom_panel(layer, t, chain_idx, alert)
            tick_tock_pop(layer, t)
            caw_bubble(layer, t)
            for s in TICKTOCK_BIG:
                big_tick_tock(layer, t, s)
            if alert:
                d = ImageDraw.Draw(layer)
                d.text((W // 2, 260), "PRICE ALERT", font=BANG[96], fill=GREEN if int(t * 6) % 2 else WHITE,
                       stroke_width=7, stroke_fill=(0, 0, 0), anchor="mm")
                d.text((W // 2, 330), "solana  +12.4% in 1H", font=OUT_F[40], fill=WHITE, stroke_width=3,
                       stroke_fill=(0, 0, 0), anchor="mm")
        for b in BURNS:
            frame = burn_alert(frame, layer, t, b)
        slash(layer, t)
    frame = intro(frame, layer, t)
    frame = outro(frame, layer, t)
    frame.alpha_composite(layer)
    # vignette-ish flash on downbeats
    return frame.convert("RGB")

def main():
    dur = LIMIT or DUR
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-t", str(dur), "-vf",
                            f"fps={FPS},scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", SRC, "-t", str(dur), "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", OUT],
                           stdin=subprocess.PIPE)
    n = 0
    size = W * H * 3
    while True:
        buf = dec.stdout.read(size)
        if len(buf) < size:
            break
        t = n / FPS
        img = Image.frombuffer("RGB", (W, H), buf)
        enc.stdin.write(compose(img, t).tobytes())
        n += 1
        if n % 60 == 0:
            print(f"{t:.1f}s", flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    print("frames", n)

if __name__ == "__main__":
    main()
