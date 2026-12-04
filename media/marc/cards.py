"""Supply, wallet and clock-sync cards plus buzzword stamps for the Marc video."""
import math
from PIL import Image, ImageDraw, ImageFont
import render as R

W = 720
CHAIN_COL = {"cronos": (90, 205, 245), "base": (50, 85, 240), "solana": (225, 60, 230), "robinhood": (205, 240, 0),
             "arbitrum": (40, 150, 230), "bsc": (245, 170, 30), "polygon": (135, 70, 225)}
SUPPLY = [("cronos", 91.8, "12,667"), ("base", 3.2, "7,745"), ("solana", 2.4, "3,357"), ("robinhood", 1.2, "126"),
          ("arbitrum", 0.8, "--"), ("bsc", 0.5, "4,828"), ("polygon", 0.1, "1,237")]
WALLET = [("cronos", 2.00, "2.00B", 8600), ("base", 1.00, "1.00B", 4300), ("solana", 0.35, "350.00M", 1505),
          ("arbitrum", 0.10, "100.00M", 430)]
TOP, CH = 150, 445

def eo(x): return R.ease_out(x)

def ring(parts, prog, size, pulse, title=("CAW", "by chain")):
    """parts: [(colour, fraction)]; drawn at 3x and shrunk for smooth edges."""
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad = 12; wdt = int(S * 0.15 * pulse)
    a = -90.0
    total = 360 * prog
    for col, frac in parts:
        sweep = min(360 * frac, max(0, total - (a + 90)))
        if sweep > 0.05:
            d.arc([pad, pad, S - pad, S - pad], a, a + sweep, fill=col, width=wdt)
        a += 360 * frac
    im = im.resize((size, size), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.text((size // 2, size // 2 - 18), title[0], font=R.OUT_F[54], fill=(255, 255, 255), anchor="mm")
    d.text((size // 2, size // 2 + 30), title[1], font=R.OUT_F[28], fill=(200, 200, 200), anchor="mm")
    return im

def card_box(layer, lt, dur):
    k_in = eo(lt / 0.3); k_out = eo((dur - lt) / 0.25)
    off = int(-(1 - min(k_in, k_out)) * (CH + 200))
    box = Image.new("RGBA", (W, CH), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle([12, 0, W - 12, CH - 1], radius=26, fill=(0, 0, 0, 225), outline=(60, 60, 70), width=2)
    return box, off

def counter(v, prog):
    return v * eo(prog)

def supply_card(layer, t, lt, dur):
    box, off = card_box(layer, lt, dur)
    d = ImageDraw.Draw(box)
    n, ph = R.beat_info(t)
    pulse = 1 + 0.06 * math.exp(-ph * 6)
    rg = ring([(CHAIN_COL[c], p / 100) for c, p, _ in SUPPLY], eo((lt - 0.2) / 0.9), 250, pulse)
    box.alpha_composite(rg, (28, 16))
    p = (lt - 0.3) / 1.0
    d.text((310, 22), "CIRCULATING", font=R.OUT_F[28], fill=(170, 170, 170))
    d.text((310, 52), f"{counter(766.25, p):.2f}T", font=R.OUT_F[40], fill=(255, 255, 255))
    d.text((310, 104), "BURNED", font=R.OUT_F[28], fill=(170, 170, 170))
    d.text((310, 134), f"{counter(11.52, p):.2f}T", font=R.OUT_F[40], fill=(255, 150, 40))
    d.text((310, 186), "HOLDERS", font=R.OUT_F[28], fill=(170, 170, 170))
    d.text((310, 216), f"{int(counter(29960, p)):,}", font=R.OUT_F[40], fill=(255, 255, 255))
    for i, (c, pct, hold) in enumerate(SUPPLY):
        appear = eo((lt - 0.5 - i * R.EIGHTH) / 0.2)
        if appear <= 0: continue
        y = 284 + i * 22 if False else 280 + i * 23
        x = 40 - int(40 * (1 - appear))
        a = int(255 * appear)
        d.ellipse([x, y + 6, x + 14, y + 20], fill=CHAIN_COL[c] + (a,))
        d.text((x + 26, y), c, font=R.OUT_F[24], fill=(255, 255, 255, a))
        d.text((x + 330, y), f"{pct:.1f}%", font=R.OUT_F[24], fill=(255, 255, 255, a), anchor="ra")
        d.text((x + 620, y), hold, font=R.OUT_F[24], fill=(150, 150, 150, a), anchor="ra")
    d.text((W - 40, 22), "SUPPLY", font=R.BANG[44], fill=(255, 64, 64), anchor="ra")
    layer.alpha_composite(box, (0, TOP + off))

def wallet_card(layer, t, lt, dur):
    box, off = card_box(layer, lt, dur)
    d = ImageDraw.Draw(box)
    n, ph = R.beat_info(t)
    pulse = 1 + 0.06 * math.exp(-ph * 6)
    tot = sum(w[1] for w in WALLET)
    rg = ring([(CHAIN_COL[c], v / tot) for c, v, _, _ in WALLET], eo((lt - 0.2) / 0.9), 250, pulse)
    box.alpha_composite(rg, (28, 16))
    p = (lt - 0.3) / 1.0
    d.text((310, 40), "MY CAW", font=R.OUT_F[28], fill=(170, 170, 170))
    d.text((310, 72), f"{counter(3.45, p):.2f}B", font=R.OUT_F[54], fill=(255, 255, 255))
    d.text((310, 150), "VALUE", font=R.OUT_F[28], fill=(170, 170, 170))
    d.text((310, 182), f"${int(counter(14820, p)):,}", font=R.OUT_F[54], fill=(46, 230, 90))
    for i, (c, _, amt, usd) in enumerate(WALLET):
        appear = eo((lt - 0.5 - i * R.EIGHTH) / 0.2)
        if appear <= 0: continue
        y = 290 + i * 34
        x = 40 - int(40 * (1 - appear)); a = int(255 * appear)
        d.ellipse([x, y + 8, x + 16, y + 24], fill=CHAIN_COL[c] + (a,))
        d.text((x + 28, y), c, font=R.OUT_F[28], fill=(255, 255, 255, a))
        d.text((x + 420, y), amt, font=R.OUT_F[28], fill=(255, 255, 255, a), anchor="ra")
        d.text((x + 620, y), f"${usd:,}", font=R.OUT_F[28], fill=(150, 150, 150, a), anchor="ra")
    d.text((W - 40, 22), "WALLET", font=R.BANG[44], fill=(255, 64, 64), anchor="ra")
    d.text((W - 40, 72), "made-up holdings", font=R.OUT_F[20], fill=(110, 110, 110), anchor="ra")
    layer.alpha_composite(box, (0, TOP + off))

def _mini_screen(kind, t, size):
    """Tiny CAW Clock screens for the sync card."""
    if kind == "price":
        scr = R.device_mock(t, 0.01).crop((40, 40, 520, 520))
    else:
        scr = Image.new("RGBA", (480, 480), (0, 0, 0, 255))
        b = Image.new("RGBA", (W, CH)); bl = Image.new("RGBA", (W, 2000))
        tmp = Image.new("RGBA", (W, 1000), (0, 0, 0, 0))
        (supply_card if kind == "supply" else wallet_card)(tmp, t, 3.0, 99)
        scr.alpha_composite(tmp.crop((12, TOP, 12 + 480, TOP + 445)).resize((480, 445)), (0, 17))
    return scr.resize((size, size), Image.LANCZOS)

def sync_card(layer, t, lt, dur):
    box, off = card_box(layer, lt, dur)
    d = ImageDraw.Draw(box)
    n, ph = R.beat_info(t)
    kinds = ["price", "supply", "wallet"]
    step = int(max(0, lt - 0.4) / (2 * R.BEAT))  # the clocks rotate together every 2 beats
    for i in range(3):
        kind = kinds[(i + step) % 3]
        x = 30 + i * 226; y = 70
        dev = Image.new("RGBA", (210, 250), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dev)
        dd.rounded_rectangle([0, 0, 209, 249], radius=22, fill=(32, 32, 36), outline=(90, 90, 100), width=3)
        dev.alpha_composite(_mini_screen(kind, t, 180), (15, 15))
        dd.text((105, 224), f"CLOCK {i + 1}", font=R.BANG[34], fill=(200, 200, 200), anchor="mm")
        appear = eo((lt - 0.1 - i * R.EIGHTH) / 0.25)
        if appear <= 0: continue
        bounce = int(-14 * math.exp(-ph * 6))
        box.alpha_composite(dev, (x, y + bounce + int(60 * (1 - appear))))
        # sync pulse links
        if i < 2:
            k = math.exp(-ph * 4)
            dd2 = ImageDraw.Draw(box)
            dd2.line([(x + 212, y + 125), (x + 224, y + 125)], fill=(46, 230, 90, int(255 * (0.3 + 0.7 * k))), width=5)
    d.text((W // 2, 30), "CLOCK SYNC", font=R.BANG[56], fill=(46, 230, 90), anchor="mm")
    d.text((W // 2, 360), "same Wi-Fi · rotate together", font=R.OUT_F[28], fill=(230, 230, 230), anchor="mm")
    d.text((W // 2, 400), "never the same screen twice", font=R.OUT_F[28], fill=(160, 160, 160), anchor="mm")
    layer.alpha_composite(box, (0, TOP + off))

BUZZ = ["CLOCK SYNC", "BURN ALERTS", "5 CHAINS", "LIVE PRICE", "WALLET TRACKER", "PRICE ALERTS",
        "NO APP · NO SERVER", "OTA UPDATES", "ON-CHAIN DATA", "YOUR MEMES", "ESP32-C2", "TICK TOCK"]
BUZZ_COL = [(46, 230, 90), (255, 140, 40), (90, 205, 245), (255, 255, 255), (225, 60, 230), (46, 230, 90),
            (255, 220, 60), (90, 205, 245), (255, 140, 40), (255, 255, 255), (225, 60, 230), (255, 64, 64)]

def buzzword(layer, t, idx, lt, side):
    """A stamped word: slams in, holds two beats, fades."""
    dur = 2 * R.BEAT
    if not 0 <= lt < dur: return
    s = 1.6 - 0.6 * eo(lt / 0.12)
    a = int(255 * (1 - max(0, lt - dur + 0.15) / 0.15))
    word = BUZZ[idx % len(BUZZ)]; col = BUZZ_COL[idx % len(BUZZ_COL)]
    f = ImageFont.truetype(R.A + "/fonts/Bangers-Regular.ttf", int(64 * s))
    tmp = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    tw = td.textlength(word, font=f)
    td.rounded_rectangle([W / 2 - tw / 2 - 18, 100 - 44 * s, W / 2 + tw / 2 + 18, 100 + 40 * s], radius=10,
                         fill=(0, 0, 0, 200), outline=col, width=4)
    td.text((W / 2, 100), word, font=f, fill=col, anchor="mm")
    tmp = tmp.rotate(7 if side else -7, resample=Image.BICUBIC)
    tmp.putalpha(Image.eval(tmp.getchannel("A"), lambda v: v * a // 255))
    layer.alpha_composite(tmp, (0, 390))

BUZZ_BY_BAR = {0: "LIVE PRICE", 1: "5 CHAINS", 2: "ON-CHAIN DATA", 3: "29,960 HOLDERS", 4: "BURN ALERTS",
               6: "PRICE ALERTS", 7: "NO APP · NO SERVER", 9: "WALLET TRACKER", 10: "YOUR OWN MEMES",
               12: "CLOCK SYNC", 13: "ONE-TAP UPDATES"}

def buzz_for(k):
    w = BUZZ_BY_BAR.get(k)
    if w is None: return None
    return w, BUZZ_COL[k % len(BUZZ_COL)]

def buzzword2(layer, t, k, lt, side, y):
    item = buzz_for(k)
    if not item: return
    dur = 2 * R.BEAT
    if not 0 <= lt < dur: return
    word, col = item
    s = 1.6 - 0.6 * eo(lt / 0.12)
    a = int(255 * (1 - max(0, lt - dur + 0.15) / 0.15))
    f = ImageFont.truetype(R.A + "/fonts/Bangers-Regular.ttf", int(64 * s))
    tmp = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    tw = td.textlength(word, font=f)
    td.rounded_rectangle([W / 2 - tw / 2 - 18, 100 - 44 * s, W / 2 + tw / 2 + 18, 100 + 40 * s], radius=10,
                         fill=(0, 0, 0, 200), outline=col, width=4)
    td.text((W / 2, 100), word, font=f, fill=col, anchor="mm")
    tmp = tmp.rotate(7 if side else -7, resample=Image.BICUBIC)
    tmp.putalpha(Image.eval(tmp.getchannel("A"), lambda v: v * a // 255))
    layer.alpha_composite(tmp, (0, y))

def _lp_tile(t, size):
    im = Image.new("RGBA", (size, size), (10, 14, 24, 255))
    d = ImageDraw.Draw(im)
    c = size // 2
    sw = math.sin(t * 2.5) * 10
    # two tokens swirling into a pool
    d.ellipse([c - 95 + sw, c - 70, c + 5 + sw, c + 30], fill=(20, 20, 24), outline=(230, 230, 230), width=4)
    d.text((c - 45 + sw, c - 20), "CAW", font=R.BANG[34] if False else ImageFont.truetype(R.A + "/fonts/Bangers-Regular.ttf", 28), fill=(255, 64, 64), anchor="mm")
    d.ellipse([c - 5 - sw, c - 70, c + 95 - sw, c + 30], fill=(30, 110, 230), outline=(230, 230, 230), width=4)
    d.text((c + 45 - sw, c - 20), "$", font=R.BANG[56], fill=(255, 255, 255), anchor="mm")
    d.text((c, c + 70), "LP", font=R.BANG[80], fill=(46, 230, 90), stroke_width=4, stroke_fill=(0, 0, 0), anchor="mm")
    return im

def soon_card(layer, t, lt, dur):
    box, off = card_box(layer, lt, dur)
    d = ImageDraw.Draw(box)
    n, ph = R.beat_info(t)
    d.text((W // 2, 34), "COMING SOON", font=R.BANG[64], fill=(255, 220, 60), anchor="mm")
    tiles = [(R.gif_at(R.CAWVERSE, t).resize((250, 250), Image.LANCZOS), "CAW-verse", "the animated CAW universe"),
             (_lp_tile(t, 250), "LP tracker", "your pool, fees and share")]
    for i, (img, title, sub) in enumerate(tiles):
        appear = eo((lt - 0.15 - i * R.BEAT) / 0.3)
        if appear <= 0: continue
        x = 45 + i * 330; y = 75 + int(50 * (1 - appear))
        tile = Image.new("RGBA", (300, 340), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.rounded_rectangle([0, 0, 299, 339], radius=22, fill=(22, 22, 30, 255), outline=(255, 220, 60), width=3)
        tile.alpha_composite(img, (25, 14))
        td.text((150, 285), title, font=R.BANG[44], fill=(255, 255, 255), anchor="mm")
        td.text((150, 320), sub, font=R.OUT_F[20], fill=(170, 170, 170), anchor="mm")
        # SOON stamp pulsing on the beat
        st = Image.new("RGBA", (200, 70), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([4, 4, 196, 66], radius=8, outline=(255, 64, 64), width=5)
        sd.text((100, 36), "SOON", font=R.BANG[56], fill=(255, 64, 64), anchor="mm")
        sc = 1 + 0.08 * math.exp(-ph * 6)
        st = st.resize((int(200 * sc), int(70 * sc))).rotate(-14, expand=True, resample=Image.BICUBIC)
        tile.alpha_composite(st, (300 - st.width + 10, -6))
        tile.putalpha(Image.eval(tile.getchannel("A"), lambda v: int(v * appear)))
        box.alpha_composite(tile, (x, y))
    layer.alpha_composite(box, (0, TOP + off))

CANDLES = [(60, 0.55, 0.50), (130, 0.50, 0.58), (200, 0.58, 0.47), (270, 0.47, 0.52), (450, 0.52, 0.44),
           (520, 0.44, 0.49), (590, 0.49, 0.40), (660, 0.40, 0.46)]  # x, open, close (fraction of a 300 px band)

def candle_top(lt):
    g = eo((lt - 0.35) / 1.1)
    return 1150 - g * 450, g

def candles(t, lt, H=1280):
    """Small chart candles, then one monster green candle. Returns (RGBA image, top y)."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    band0 = 820
    for i, (x, o, c) in enumerate(CANDLES):
        ap = eo((lt - i * 0.04) / 0.2)
        if ap <= 0: continue
        y_o, y_c = band0 + o * 300, band0 + c * 300
        green = c < o
        col = (46, 230, 90, int(230 * ap)) if green else (255, 64, 64, int(230 * ap))
        top, bot = min(y_o, y_c), max(y_o, y_c)
        d.line([(x, top - 22), (x, bot + 22)], fill=col, width=4)
        d.rectangle([x - 16, top, x + 16, bot], fill=col)
    top, g = candle_top(lt)
    if g > 0:
        n, ph = R.beat_info(t)
        cx, wd, bot = W // 2, 115, 1150
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.rectangle([cx - wd - 30, top - 30, cx + wd + 30, bot + 30], fill=(46, 255, 110, 150))
        from PIL import ImageFilter
        glow = glow.filter(ImageFilter.GaussianBlur(40))
        im.alpha_composite(glow)
        d = ImageDraw.Draw(im)
        d.line([(cx, top - 90), (cx, bot + 50)], fill=(60, 255, 120, 255), width=10)
        # body with a vertical shine
        body = Image.new("RGBA", (2 * wd, int(bot - top)), (30, 200, 80, 255))
        bd = ImageDraw.Draw(body)
        for xx in range(2 * wd):
            k = 1 - abs(xx - wd * 0.6) / (wd * 1.4)
            bd.line([(xx, 0), (xx, body.height)], fill=(int(30 + 60 * k), int(180 + 75 * k), int(70 + 50 * k), 255))
        bd.rectangle([0, 0, 2 * wd - 1, body.height - 1], outline=(200, 255, 210, 255), width=4)
        im.alpha_composite(body, (cx - wd, int(top)))
    return im, top

_FK = R.load_gif(R.A + "/memes/16-fire-knife.gif", (230, 230))
def _furnace_thumb(t):
    fr = R.gif_at(R.FURNACE, t)            # 560 x 419
    s = fr.crop((70, 0, 490, 419)).resize((230, 230), Image.LANCZOS)
    return s

BURN_SCREENS = [  # thumb, amount, line, footer, route icons
    ("knife", "67.11M", "bsc to solana", "bridged 13.42B  ·  total 11.521T", ("bsc", "solana")),
    ("furnace", "119.04M", "The Great Furnace", "on cronos  ·  total 11.524T", None),
]

def burn_card(layer, t, lt, dur, which):
    """The clock's own burn screen: picture, amount, CAW BURNED, route or burner, totals."""
    thumb, amount, line, footer, route = BURN_SCREENS[which]
    k_in = eo(lt / 0.25); k_out = eo((dur - lt) / 0.25)
    off = int(-(1 - min(k_in, k_out)) * 760)
    ch = 560
    box = Image.new("RGBA", (W, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    d.rounded_rectangle([12, 0, W - 12, ch - 1], radius=26, fill=(0, 0, 0, 240), outline=(90, 40, 20), width=2)
    img = R.gif_at(_FK, t) if thumb == "knife" else _furnace_thumb(t)
    box.alpha_composite(img.convert("RGBA"), ((W - 230) // 2, 18))
    big = R.outfit(104, 700)
    d.text((W // 2, 312), amount, font=big, fill=(255, 145, 25), anchor="mm")
    d.text((W // 2, 398), "CAW BURNED", font=R.outfit(54, 600), fill=(255, 72, 72), anchor="mm")
    lf = R.outfit(40, 500)
    if route:
        a, b = route
        wa = d.textlength(a, font=lf); wt = d.textlength(" to ", font=lf); wb = d.textlength(b, font=lf)
        total = 44 + wa + wt + 44 + wb
        x = (W - total) / 2
        box.alpha_composite(R.icon(a, 38), (int(x), 448)); x += 44
        d.text((x, 467), a, font=lf, fill=(255, 255, 255), anchor="lm"); x += wa
        d.text((x, 467), " to ", font=lf, fill=(255, 255, 255), anchor="lm"); x += wt
        box.alpha_composite(R.icon(b, 38), (int(x), 448)); x += 44
        d.text((x, 467), b, font=lf, fill=(255, 255, 255), anchor="lm")
    else:
        d.text((W // 2, 467), line, font=lf, fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 522), footer, font=R.outfit(30, 500), fill=(150, 150, 150), anchor="mm")
    sc = 0.78
    box = box.resize((int(W * sc), int(ch * sc)), Image.LANCZOS)
    layer.alpha_composite(box, ((W - box.width) // 2, 150 + off))
