import sys, math, subprocess
sys.argv = ["x", "/dev/null", "/dev/null", "src/caw-working/assets"]
import render as R
from PIL import Image, ImageDraw, ImageFont
S = 168
# 1) ticking knife clock, 30 ticks per lap
frames = []
for i in range(30):
    im = Image.new("RGBA", (504, 504), (0, 0, 0, 255))
    t = R.BAR0 + i * 2 * R.BEAT + 0.3 * R.BEAT   # hand two "seconds" per frame, settled
    R.analog_clock(im, 252, 252, 220, t)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("src/caw-working/assets/fonts/Bangers-Regular.ttf", 110)
    w = "TICK" if i % 2 == 0 else "TOCK"
    d.text((252, 400), w, font=f, fill=(255, 220, 60) if i % 2 == 0 else (255, 64, 64), stroke_width=7, stroke_fill=(0,0,0), anchor="mm")
    frames.append(im.convert("RGB").resize((S, S), Image.LANCZOS))
frames[0].save("caw-knife-clock-meme.gif", save_all=True, append_images=frames[1:], duration=500, loop=0)
# 2) loop from the edit: 2 bars, 30 frames
start = R.BAR0 + 1 * R.BAR
fr = []
for i in range(30):
    t = start + i * (2 * R.BAR) / 30
    raw = subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i","caw-tick-tock.mp4","-frames:v","1","-vf","crop=720:720:0:150,scale=%d:%d:flags=lanczos"%(S,S),"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    fr.append(Image.frombuffer("RGB",(S,S),raw))
fr[0].save("caw-tick-tock-meme.gif", save_all=True, append_images=fr[1:], duration=round(2*R.BAR/30*1000), loop=0)
# preview at clock size
sheet = Image.new("RGB", (56*4*2+30, 56*4), (30,30,30))
sheet.paste(frames[3].resize((224,224), Image.LANCZOS), (0,0)); sheet.paste(fr[7].resize((224,224), Image.LANCZOS), (254,0))
sheet.save("meme-preview.png")
small = Image.new("RGB",(56*2+10,56),(30,30,30)); small.paste(frames[3].resize((56,56),Image.LANCZOS),(0,0)); small.paste(fr[7].resize((56,56),Image.LANCZOS),(66,0)); small.resize((122*3,56*3),Image.NEAREST).save("meme-56.png")
