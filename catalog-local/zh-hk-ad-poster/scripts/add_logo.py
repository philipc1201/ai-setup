"""Place a brand logo (original colours) on a poster.

Usage: python -I add_logo.py <in.png> <out.jpg> <pos: tl|tc|tr> <height_ratio> <top_ratio> <logo.png>
The logo path is required; keep each brand's path in brands/<brand>.md.
"""
import sys
from PIL import Image

if len(sys.argv) < 7:
    sys.exit(__doc__)
LOGO_SRC = sys.argv[6]


def main(src, out, pos, hr, tr):
    bg = Image.open(src).convert("RGBA")
    W, H = bg.size
    logo = Image.open(LOGO_SRC).convert("RGBA")
    logo = logo.crop(logo.getbbox())
    lh = int(H * float(hr))
    logo = logo.resize((int(logo.width * lh / logo.height), lh), Image.LANCZOS)
    m = int(W * 0.055)
    x = {"tl": m, "tc": (W - logo.width) // 2, "tr": W - m - logo.width}[pos]
    bg.alpha_composite(logo, (x, int(H * float(tr))))
    bg.convert("RGB").save(out, quality=95)


if __name__ == "__main__":
    main(*sys.argv[1:6])
