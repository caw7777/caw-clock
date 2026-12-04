"""Marc (the real crow-with-knife photo cutouts) animated to the song, CAW Clock edition."""
import sys, math, random, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
T_START = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
T_END = float(sys.argv[3]) if len(sys.argv) > 3 else 35.0
SRC = "/root/.claude/uploads/5398c5d6-c8dd-5fca-a66b-a20d5f8f110a/2f9838a0-crow_with_knife_meme_edit_35sec.mp4"
D = "/tmp/claude-0/s/871359474950/scratchpad"
sys.argv = ["x", "/dev/null", "/dev/null", f"{D}/src/caw-working/assets"]
sys.path.insert(0, D)
import render as R

W, H, FPS = 720, 1280, 30
BAR0, BAR, BEAT, EIGHTH, MUSIC = R.BAR0, R.BAR, R.BEAT, R.EIGHTH, R.MUSIC
MEMES = f"{D}/src/caw-working/assets/memes"
OUTFITS = {
    "plain": ("cut_birefnet-general.png", "01-sunset-beach.jpg"),
    "horns": ("cut_horns.png", "02-horns.jpg"),
    "tophat": ("cut_tophat.png", "14-top-hat.jpg"),
    "farmer": ("cut_farmer.png", "10-farmer.jpg"),
    "bavarian": ("cut_bavarian.png", "12-bavarian.jpg"),
    "dutch": ("cut_dutch.png", "13-dutch.jpg"),
    "guinness": ("cut_guinness.png", "06-guinness.jpg"),
}
BODY_W = 350          # Marc's body width on screen
FEET_Y = 1075         # ground line
CX = W // 2

def smoothstep(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

class Puppet:
    """A cutout normalised so the body is BODY_W wide, centred at CX, feet on FEET_Y."""
    def __init__(self, cut):
        im = Image.open(f"{D}/marc/{cut}").convert("RGBA")
        a = np.asarray(im)
        alpha = a[..., 3] > 128
        lum = a[..., :3].mean(axis=2)
        dark = alpha & (lum < 70)
        widths = dark.sum(axis=1)
        # widest dark row = body; its extent gives the scale
        body_row = int(np.argmax(np.convolve(widths, np.ones(9) / 9, "same")))
        cols = np.where(dark[body_row])[0]
        bw = cols[-1] - cols[0]
        bcx = (cols[0] + cols[-1]) / 2
        rows = np.where(dark.any(axis=1))[0]
        feet = rows[-1]
        s = BODY_W / bw
        # leg split: first row under the body where the dark part is narrow
        split = feet
        for y in range(body_row, feet):
            if widths[y] < 0.33 * widths[body_row]:
                split = y; break
        top = np.where(alpha.any(axis=1))[0][0]
        # place on a fixed canvas
        self.size = (W, H)
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sm = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        ox = int(CX - bcx * s); oy = int(FEET_Y - feet * s)
        canvas.alpha_composite(sm, (ox, oy)) if ox >= 0 and oy >= 0 else canvas.paste(sm, (ox, oy), sm)
        self.rgba = np.asarray(canvas).astype(np.float32)
        self.split = oy + split * s
        self.top = oy + top * s
        self.body_c = oy + body_row * s
        self.neck = self.top + (self.body_c - self.top) * 0.95
        # knife mask: bright, low-saturation, opaque pixels in the knife band
        c = np.asarray(canvas).astype(np.int16)
        mx, mn = c[..., :3].max(2), c[..., :3].min(2)
        kn = (c[..., 3] > 200) & (mx > 150) & (mx - mn < 40)
        band = np.zeros_like(kn); y0 = int(self.body_c - 120); band[max(0, y0):int(self.body_c + 120)] = True
        self.knife = (kn & band).astype(np.float32)
        self.shadow_w = BODY_W * 0.8

PUP = {k: Puppet(v[0]) for k, v in OUTFITS.items()}

def bg_for(name):
    im = Image.open(f"{MEMES}/{OUTFITS[name][1]}").convert("RGB")
    s = max(W / im.width, H / im.height) * 1.15
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(22))
    arr = np.asarray(im).astype(np.float32) * 0.62
    # darker top/bottom for the UI
    g = np.linspace(0, 1, H)[:, None, None]
    arr *= 0.55 + 0.45 * np.clip(np.minimum(g / 0.25, (1 - g) / 0.2), 0, 1)
    return arr
BG = {k: bg_for(k) for k in OUTFITS}

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def warp(p, zs, lean, nod, wob_t, shake=(0, 0)):
    """Inverse-map the puppet: squash about the leg split, lean about the feet, nod about the neck."""
    xs = 1 / math.sqrt(zs)
    split = p.split
    body_h = split - p.top
    split_o = split + (1 - zs) * body_h * 0.35
    X = xx - shake[0]; Y = yy - shake[1]
    # lean: rotate about the leg split, weighted toward the top
    w1 = smoothstep((split_o - Y) / (split_o - p.top))
    a1 = -lean * w1
    dx, dy = X - CX, Y - split_o
    X1 = CX + dx * np.cos(a1) - dy * np.sin(a1)
    Y1 = split_o + dx * np.sin(a1) + dy * np.cos(a1)
    # nod: rotate about the neck, head only
    neck_o = split_o - (split - p.neck) * zs
    w2 = smoothstep((neck_o - Y1) / max(1, neck_o - p.top) * 1.6)
    a2 = -nod * w2
    dx, dy = X1 - CX, Y1 - neck_o
    X2 = CX + dx * np.cos(a2) - dy * np.sin(a2)
    Y2 = neck_o + dx * np.sin(a2) + dy * np.cos(a2)
    # feather ruffle
    X2 = X2 + 1.4 * np.sin(Y2 * 0.05 + wob_t * 7) * w1
    # undo squash for body, stretch legs
    body = Y2 < split_o
    sy = np.where(body, split - (split_o - Y2) / zs,
                  split + (Y2 - split_o) * (FEET_Y - split) / max(1, FEET_Y - split_o))
    sx = np.where(body, CX + (X2 - CX) / xs, X2)
    out = cv2.remap(p.rgba, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR,
                    borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    km = cv2.remap(p.knife, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR)
    return out, km

def outfit_at(t):
    k = math.floor((t - BAR0) / BAR) if t >= BAR0 else -1
    seq = {-1: "plain", 0: "plain", 1: "plain", 2: "horns", 3: "horns", 4: "tophat", 5: "tophat", 6: "farmer",
           7: "bavarian", 8: "dutch", 9: "dutch", 10: "guinness", 11: "guinness", 12: "plain", 13: "horns", 14: "tophat"}
    return seq.get(k, "plain"), k

def comp_rgba(base, rgba, dx=0, dy=0):
    a = rgba[..., 3:4] / 255.0
    if dx or dy:
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        rgba = cv2.warpAffine(rgba, M, (W, H)); a = rgba[..., 3:4] / 255.0
    return base * (1 - a) + rgba[..., :3] * a

def compose(t):
    name, k = outfit_at(t)
    p = PUP[name]
    n, ph = R.beat_info(t)
    on = t >= MUSIC
    burn = next((b for b in R.BURNS if b[0] <= t < b[0] + R.BURN_LEN), None)
    price = R.PRICE_ALERT[0] <= t < R.PRICE_ALERT[1]
    outro = t >= R.OUTRO
    # ---- background
    if burn:
        fr = R.gif_at(R.FURNACE, t).convert("RGB")
        s = max(W / fr.width, H / fr.height)
        fr = fr.resize((int(fr.width * s), int(fr.height * s)), Image.LANCZOS)
        l = (fr.width - W) // 2
        bg = np.asarray(fr.crop((l, 0, l + W, H))).astype(np.float32) * 0.8
    elif outro:
        cv = R.gif_at(R.CAWVERSE, t).convert("RGB").resize((H, H), Image.LANCZOS)
        l = (H - W) // 2
        bg = np.asarray(cv.crop((l, 0, l + W, H))).astype(np.float32) * 0.8
    else:
        bg = BG[name].copy()
    if price:
        bg = bg * 0.8 + np.array([0, 70, 25], np.float32) * (0.5 + 0.5 * math.sin(t * 20))
    # ---- motion
    if on:
        sq = 0.07 * math.exp(-ph * 7) - 0.03 * math.sin(math.pi * ph)
        hop = 26 * math.sin(math.pi * ph) ** 2
        if price: hop = 110 * abs(math.sin(math.pi * ph))
        lean = 0.07 * math.sin(math.pi * (t - BAR0) / BEAT)
        nod = 0.16 * math.exp(-ph * 5) - 0.05
    else:
        sq, hop, lean, nod = 0, 0, 0, 0
    shake = (0, 0)
    if burn:
        r = random.Random(int(t * 60)); shake = (r.uniform(-5, 5), r.uniform(-3, 3))
        lean -= 0.0
    float_y = 0
    if outro:
        float_y = -60 - 25 * math.sin(t * 2.2)
        lean = 0.12 * math.sin(t * 1.5)
        sq = 0
    zs = 1 - sq
    # pop when the outfit changes
    k_t = (t - (BAR0 + k * BAR)) if k >= 0 else 9
    pop = 1 + 0.12 * math.exp(-k_t * 12) if k in (2, 4, 6, 7, 8, 10, 12, 13, 14) else 1
    zs *= pop
    out, km = warp(p, zs, lean, nod, t, shake)
    lift = -hop + float_y
    # ---- shadow
    frame = bg
    sh = Image.new("L", (W, H), 0)
    sw = p.shadow_w * (1 - min(0.5, -lift / 300))
    ImageDraw.Draw(sh).ellipse([CX - sw / 2, FEET_Y - 22, CX + sw / 2, FEET_Y + 22], fill=int(150 * (1 - min(0.7, -lift / 250))))
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(14))).astype(np.float32)[..., None] / 255
    if not outro:
        frame = frame * (1 - sh * 0.8)
    # ---- rim light from the scene
    a = out[..., 3] / 255.0
    edge = np.clip(a - cv2.GaussianBlur(a, (0, 0), 6), 0, 1)[..., None]
    rim = np.array([255, 140, 50] if burn else [80, 255, 120] if price else [150, 180, 255] if outro else [255, 210, 170], np.float32)
    out[..., :3] = out[..., :3] + edge * rim * 0.7
    # knife glint sweeping along the blade every beat
    gx = (ph * 1.4 - 0.2) * W
    band = np.exp(-((xx - gx - (yy - 600) * 0.3) / 40) ** 2)
    out[..., :3] = out[..., :3] + (km * band * 255 * 0.9)[..., None] * (1.0 if on else 0.3)
    frame = comp_rgba(frame, np.clip(out, 0, 255), 0, lift)
    # outfit-change flash
    if k_t < 0.12 and k in (2, 4, 6, 7, 8, 10, 12, 13, 14):
        frame = frame + 255 * (1 - k_t / 0.12) * 0.6
    img = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)).convert("RGBA")
    # ---- UI
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    chain_idx = max(0, k) % 5
    if price: chain_idx = 1
    d = ImageDraw.Draw(layer)
    if not outro:
        R.header(layer, t, chain_idx)
        if on:
            R.analog_clock(layer, W - 78, 250, 62, t)
        nm, col, dg, h1, h24 = R.CHAINS[chain_idx]
        if not burn and on:
            live = int(dg) + ((n * 7) % 5 - 2)
            if price: live += int((t - R.PRICE_ALERT[0]) / BAR * 380)
            R.price_text(d, 22, 168, str(live), 70, color=R.GREEN if price and int(t * 6) % 2 == 0 else R.WHITE)
            d.text((24, 262), "24H", font=R.OUT_F[28], fill=R.GREY)
            d.text((80, 262), "+12.4%" if price else h24, font=R.OUT_F[28], fill=R.RED if h24.startswith("-") and not price else R.GREEN)
            tk = Image.new("RGBA", (W, H), (0, 0, 0, 0)); R.ticker(tk, t, chain_idx)
            layer.alpha_composite(tk.crop((0, 880, W, 950)), (0, 1195))
            layer.alpha_composite(Image.new("RGBA", (1, 1)), (0, 0))
            R.tick_tock_pop(layer, t)
            for s in R.TICKTOCK_BIG:
                R.big_tick_tock(layer, t, s)
            R.caw_bubble(layer, t)
        if price:
            d.text((W // 2, 420), "PRICE ALERT", font=R.BANG[96], fill=R.GREEN if int(t * 6) % 2 else R.WHITE,
                   stroke_width=7, stroke_fill=(0, 0, 0), anchor="mm")
        if burn:
            lt = t - burn[0]
            R.embers(layer, t, 1.0)
            c = (255, 170, 30) if int(lt * 8) % 2 else (255, 64, 40)
            d.text((W // 2, 230), "BURN ALERT", font=R.BANG[120], fill=c, stroke_width=8, stroke_fill=(0, 0, 0), anchor="mm")
            d.rounded_rectangle([40, 1110, W - 40, 1260], radius=20, fill=(0, 0, 0, 210), outline=(255, 120, 30), width=4)
            layer.alpha_composite(R.ICON80[burn[1]], (70, 1145)); layer.alpha_composite(R.ICON80[burn[2]], (W - 150, 1145))
            d.text((W // 2, 1150), f"{burn[1]} to {burn[2]}", font=R.OUT_F[40], fill=R.WHITE, anchor="mm")
            d.text((W // 2, 1215), "0.5% BURNED", font=R.BANG[64], fill=(255, 200, 60), anchor="mm")
        R.slash(layer, t)
    if t < MUSIC:
        k0 = 1 - t / MUSIC
        d.text((W // 2, 420), "CAW O'CLOCK", font=R.BANG[120], fill=(255, 64, 64), stroke_width=7, stroke_fill=(0, 0, 0), anchor="mm")
    if outro:
        lt = t - R.OUTRO
        a = int(255 * R.ease_out(lt / 0.5))
        word = "TICK" if n % 2 == 0 else "TOCK"
        f = ImageFont.truetype(f"{D}/src/caw-working/assets/fonts/Bangers-Regular.ttf", int(130 * (1.15 - 0.15 * R.ease_out(ph * 4))))
        d.text((W // 2, 180), word, font=f, fill=((255, 220, 60) if word == "TICK" else (255, 64, 64)) + (a,),
               stroke_width=8, stroke_fill=(0, 0, 0, a), anchor="mm")
        d.text((W // 2, 1140), "CAW CLOCK", font=R.BANG[96], fill=(255, 255, 255, a), stroke_width=6, stroke_fill=(0, 0, 0, a), anchor="mm")
        d.text((W // 2, 1210), "the crow always knows the time", font=R.OUT_F[32], fill=(230, 230, 230, a), anchor="mm")
        d.text((W // 2, 1252), "github.com/caw7777/caw-clock", font=R.OUT_F[24], fill=(46, 230, 90, a), anchor="mm")
    img.alpha_composite(layer)
    return img.convert("RGB")

def main():
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-ss", str(T_START), "-t", str(T_END - T_START), "-i", SRC, "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
                            "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
    f = int(T_START * FPS)
    while f / FPS < T_END:
        enc.stdin.write(compose(f / FPS).tobytes())
        f += 1
        if f % 90 == 0: print(f"{f / FPS:.1f}s", flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == "__main__":
    if OUT.endswith(".png"):
        ts = [0.5, 3.0, 6.0, 9.6, 12.0, 18.0, 20.5, 33.0]
        tiles = [compose(t).resize((270, 480)) for t in ts]
        sheet = Image.new("RGB", (270 * 4, 480 * 2))
        for i, im in enumerate(tiles): sheet.paste(im, ((i % 4) * 270, (i // 4) * 480))
        sheet.save(OUT)
    else:
        main()
