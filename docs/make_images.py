"""Build the README images in docs/images/ from the reel renders and paper figures.
Run from the repository root with a Python that has Pillow, after the reel and paper builds."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "docs" / "images"; OUT.mkdir(parents=True, exist_ok=True)
R = ROOT / "reel"
MONT = "/usr/share/fonts/opentype/montserrat/Montserrat-{}.otf"


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


# banner: wide planet render + title
im = Image.open(R / "frames/stills/hero_0060.png").convert("RGB")
d = ImageDraw.Draw(im); W, H = im.size
d.text((110, 215), "planet-hunt", font=ImageFont.truetype(MONT.format("ExtraBold"), 128), fill="white")
d.text((116, 385), "25 uncatalogued transiting-planet candidates", font=ImageFont.truetype(MONT.format("SemiBold"), 40), fill="#ffb36b")
d.text((116, 442), "from 42,661 stars observed by NASA's TESS", font=ImageFont.truetype(MONT.format("Medium"), 35), fill="#c8c8c8")
d.text((W - 40, H - 34), "Artist's impression of the candidate companion of TIC 141423461",
       font=ImageFont.truetype(MONT.format("Regular"), 22), fill="#8a8a8a", anchor="rd")
im.resize((W // 2 * 2 // 2, H // 2), Image.LANCZOS).save(OUT / "banner.jpg", quality=90)

# gallery stills (vertical) and the transit animation
ff("-i", R / "frames/tess/f_0105.png", "-vf", "scale=540:-1", OUT / "tess.jpg")
ff("-i", R / "frames/planet/f_0120.png", "-vf", "scale=540:-1", OUT / "planet.jpg")
ff("-i", R / "out/clean/2_transit_with_curve.mp4", "-vf",
   "fps=10,scale=300:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
   OUT / "transit.gif")
ff("-sseof", "-0.3", "-i", R / "media/videos/clean/1920p30/LabelledDips.mp4", "-frames:v", "1",
   "-vf", "crop=1080:1580:0:90,scale=600:-1", OUT / "tic141423461_transits.png")

# paper figures as PNG
for name in ("folds", "radius_period", "injection"):
    subprocess.run(["pdftoppm", "-png", "-r", "170", "-singlefile", ROOT / f"paper/figures/{name}.pdf", OUT / name], check=True)
print("images written to", OUT)
