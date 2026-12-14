#!/usr/bin/env python3
"""Generate PWA icons for 협력용 단가표 (blue gradient + price-list card + ₩)."""
from PIL import Image, ImageDraw, ImageFont

S = 1024          # supersampled master size
BLUE_TOP = (59, 130, 246)
BLUE_BOT = (29, 64, 175)
CARD = (255, 255, 255)
BAR = (37, 99, 235)
BAR_SOFT = (96, 165, 250)

FONT_BOLD = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.ttf"
FONT_REG = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"


def load_font(size):
    for p in (FONT_BOLD, FONT_REG):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def gradient(size):
    """Diagonal gradient background."""
    img = Image.new("RGB", (size, size), BLUE_BOT)
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / (size - 1)
        # ease so the light top keeps depth
        te = t ** 0.85
        r = int(BLUE_TOP[0] + (BLUE_BOT[0] - BLUE_TOP[0]) * te)
        g = int(BLUE_TOP[1] + (BLUE_BOT[1] - BLUE_TOP[1]) * te)
        b = int(BLUE_TOP[2] + (BLUE_BOT[2] - BLUE_TOP[2]) * te)
        d.line([(0, y), (size, y)], fill=(r, g, b))
    # soft highlight in the top-left
    glow = Image.new("L", (size, size), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-size * 0.35, -size * 0.45, size * 0.75, size * 0.55], fill=70)
    glow = glow.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(size * 0.12))
    white = Image.new("RGB", (size, size), (255, 255, 255))
    return Image.composite(white, img, glow.point(lambda v: int(v * 0.55))).convert("RGB")


def rounded(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def build_master():
    base = gradient(S).convert("RGBA")
    d = ImageDraw.Draw(base, "RGBA")

    # ---- card (price list) -------------------------------------------------
    cw, ch = int(S * 0.56), int(S * 0.60)
    cx, cy = S // 2, int(S * 0.51)
    left, top = cx - cw // 2, cy - ch // 2
    right, bottom = left + cw, top + ch
    radius = int(S * 0.075)

    # shadow
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([left + int(S * 0.012), top + int(S * 0.022), right + int(S * 0.012), bottom + int(S * 0.022)],
                         radius=radius, fill=(8, 20, 60, 110))
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(S * 0.022))
    base = Image.alpha_composite(base, sh)
    d = ImageDraw.Draw(base, "RGBA")

    rounded(d, [left, top, right, bottom], radius, CARD)

    # header strip inside the card
    pad = int(S * 0.055)
    hh = int(S * 0.105)
    rounded(d, [left + pad, top + pad, right - pad, top + pad + hh], int(hh * 0.32), BAR)

    # ₩ in the header
    font = load_font(int(hh * 0.92))
    txt = "₩"
    tb = d.textbbox((0, 0), txt, font=font, stroke_width=int(S * 0.004))
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text((left + pad + (right - left - 2 * pad) / 2 - tw / 2 - tb[0],
            top + pad + hh / 2 - th / 2 - tb[1]), txt, font=font, fill=(255, 255, 255, 255),
           stroke_width=int(S * 0.004), stroke_fill=(255, 255, 255, 255))

    # price rows
    row_h = int(S * 0.055)
    gap = int(S * 0.045)
    y = top + pad + hh + gap
    widths = (1.0, 0.80, 0.63, 0.45)
    dot_r = int(row_h * 0.5)
    for w in widths:
        if y + row_h > bottom - pad:
            break
        d.ellipse([left + pad, y, left + pad + dot_r * 2, y + dot_r * 2], fill=BAR_SOFT)
        bx = left + pad + dot_r * 2 + int(S * 0.03)
        bw = (right - pad - bx) * w
        rounded(d, [bx, y + int(row_h * 0.18), bx + bw, y + row_h - int(row_h * 0.18)],
                int(row_h * 0.3), BAR if w == 1.0 else BAR_SOFT)
        y += row_h + int(S * 0.030)

    return base


def main():
    master = build_master()
    for name, size in (("icon-512.png", 512), ("icon-192.png", 192), ("icon-180.png", 180), ("icon-1024.png", 1024)):
        master.resize((size, size), Image.LANCZOS).save(name, "PNG", optimize=True)
        print("wrote", name)


if __name__ == "__main__":
    main()
