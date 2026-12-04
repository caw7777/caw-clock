import sys
from rembg import remove, new_session
from PIL import Image
src, name = sys.argv[1], sys.argv[2]
im = Image.open(f"src/caw-working/assets/memes/{src}").convert("RGB")
im.thumbnail((1100, 1100))
remove(im, session=new_session("birefnet-general")).save(f"marc/cut_{name}.png"); print(name, flush=True)
