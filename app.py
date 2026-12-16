"""OOTD Poster Studio
Type today's outfit and turn it into a fashion-magazine style poster:
fabric swatches, generative textile shapes and bold typography.
Made with Pillow - no API key or outside service needed.
Arts and Advanced Big Data | Generative Poster Web App
"""
import datetime as dt
import io
import math
import os
import random

import streamlit as st
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 900, 1200          # final poster size
S = 2                     # draw at 2x, then shrink -> smooth edges

PALETTES = {
    "Latte":      {"paper": "#F4EDE3", "ink": "#3B2A20", "colors": ["#D9C2A7", "#B88B65", "#7A5236", "#EFE0CC", "#A67B5B"]},
    "Pastel":     {"paper": "#FAF7F5", "ink": "#3A3346", "colors": ["#C9A7E8", "#A8E6CF", "#F3C9DD", "#A9C8F0", "#F9E0A3"]},
    "Monochrome": {"paper": "#F2F2F0", "ink": "#151515", "colors": ["#1E1E1E", "#6B6B6B", "#BDBDBD", "#E3E3E0", "#434343"]},
    "Denim":      {"paper": "#EEF2F6", "ink": "#16243A", "colors": ["#2F4B7C", "#5C7FB0", "#A9C1DE", "#D8E2EE", "#1D3156"]},
    "Cherry":     {"paper": "#FBF3EE", "ink": "#3A1016", "colors": ["#B3202F", "#E86A7A", "#F6C6CC", "#7E1421", "#F2E1D6"]},
}
ENERGY = {   # shapes, wobble, rotation (degrees)
    "Calm":    (5, 0.06, 4),
    "Playful": (9, 0.16, 18),
    "Bold":    (14, 0.26, 35),
}
LAYOUTS = ["Magazine cover", "Swatch card", "Textile pattern"]

FONT_FILES = {
    True: ["/usr/share/fonts/truetype/nanum/NanumGothicExtraBold.ttf",
           "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
           "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"],
    False: ["/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"],
}


@st.cache_resource
def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Korean-capable font if installed (see packages.txt), otherwise matplotlib's DejaVu."""
    for path in FONT_FILES[bold]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    try:
        import matplotlib
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        return ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts", "ttf", name), size)
    except Exception:
        return ImageFont.load_default(size)


def rgba(hex_color: str, alpha: int = 255):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def soft_shape(cx, cy, w, h, wobble, angle, rng, points=120):
    """A rounded, slightly wavy rectangle - like a piece of fabric."""
    phase = [rng.uniform(0, 2 * math.pi) for _ in range(3)]
    out = []
    for i in range(points):
        t = 2 * math.pi * i / points
        # superellipse = rectangle with soft corners
        x = math.copysign(abs(math.cos(t)) ** 0.45, math.cos(t)) * w / 2
        y = math.copysign(abs(math.sin(t)) ** 0.45, math.sin(t)) * h / 2
        k = 1 + wobble * (0.6 * math.sin(2 * t + phase[0]) + 0.3 * math.sin(3 * t + phase[1])
                          + 0.1 * math.sin(5 * t + phase[2]))
        x, y = x * k, y * k
        a = math.radians(angle)
        out.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return out


def add_layer(base: Image.Image, draw_fn) -> Image.Image:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    return Image.alpha_composite(base, layer)


def wrap(draw, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=fnt) <= max_width or not line:
            line = test
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def fit_font(draw, text, max_width, start, bold=True, smallest=40):
    size = start
    while size > smallest and draw.textlength(text, font=font(size, bold)) > max_width:
        size -= 4
    return font(size, bold)


# ---------------- Poster ----------------
def make_poster(title, name, items, phrase, palette_name, energy_name, layout, seed):
    rng = random.Random(seed)
    pal = PALETTES[palette_name]
    count, wobble, spin = ENERGY[energy_name]
    colors = pal["colors"]
    item_colors = [colors[i % len(colors)] for i in range(len(items))]
    img = Image.new("RGBA", (W * S, H * S), rgba(pal["paper"]))

    # paper grain: tiny random dots
    def grain(d):
        for _ in range(9000):
            x, y = rng.randrange(W * S), rng.randrange(H * S)
            d.point((x, y), fill=rgba(pal["ink"], rng.randint(6, 18)))
    img = add_layer(img, grain)

    if layout == "Magazine cover":
        # overlapping fabric pieces in the lower 2/3, soft shadow under each
        for i in range(count):
            color = colors[i % len(colors)]
            cx, cy = rng.uniform(0.08, 0.92) * W * S, rng.uniform(0.66, 0.96) * H * S
            w, h = rng.uniform(0.25, 0.55) * W * S, rng.uniform(0.16, 0.30) * H * S
            shape = soft_shape(cx, cy, w, h, wobble, rng.uniform(-spin, spin), rng)
            shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(shadow).polygon([(x + 14, y + 22) for x, y in shape], fill=rgba(pal["ink"], 40))
            img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(22)))
            img = add_layer(img, lambda d: d.polygon(shape, fill=rgba(color, 215)))
            # stitching line around the edge
            inner = shape_scale(shape, cx, cy, 0.9)
            img = add_layer(img, lambda d: draw_dashes(d, inner, rgba(pal["paper"], 150), 4 * S, 14 * S))

    elif layout == "Swatch card":
        # one fabric swatch per outfit item, stacked like a color card
        n = max(len(items), 3)
        top, bottom = 0.36 * H * S, 0.93 * H * S
        step = (bottom - top) / n
        for i in range(n):
            color = item_colors[i] if i < len(items) else colors[(i + 2) % len(colors)]
            y = top + i * step
            jitter = rng.uniform(-spin, spin) * 0.25
            shape = soft_shape(W * S * 0.5, y + step / 2, W * S * 0.84, step * 0.84, wobble * 0.5, jitter, rng)
            img = add_layer(img, lambda d: d.polygon(shape, fill=rgba(color, 245)))
            # pinked (zig-zag) right edge, like cut fabric
            def zigzag(d, y=y):
                x0 = W * S * 0.88
                pts = [(x0, y + step * 0.12)]
                for k in range(12):
                    yy = y + step * 0.12 + (k + 1) * step * 0.76 / 12
                    pts.append((x0 + (12 * S if k % 2 == 0 else 0), yy))
                pts.append((W * S, y + step * 0.88))
                pts.append((W * S, y + step * 0.12))
                d.polygon(pts, fill=rgba(pal["paper"], 255))
            img = add_layer(img, zigzag)

    else:  # Textile pattern
        motif = rng.choice(["stripes", "gingham", "dots"])
        band_top = 0.36 * H * S
        def pattern(d):
            gap = int((70 - count * 3) * S)
            if motif == "stripes":
                for k, x in enumerate(range(-H * S, W * S + H * S, gap)):
                    d.line([(x, band_top), (x + (H * S - band_top) * math.tan(math.radians(spin)), H * S)],
                           fill=rgba(colors[k % len(colors)], 200), width=gap // 2)
            elif motif == "gingham":
                for k, x in enumerate(range(0, W * S, gap)):
                    d.rectangle([x, band_top, x + gap // 2, H * S], fill=rgba(colors[0], 110))
                for k, y in enumerate(range(int(band_top), H * S, gap)):
                    d.rectangle([0, y, W * S, y + gap // 2], fill=rgba(colors[1], 110))
            else:
                for k, y in enumerate(range(int(band_top) + gap // 2, H * S, gap)):
                    for j, x in enumerate(range(gap // 2 + (gap // 2 if k % 2 else 0), W * S, gap)):
                        r = gap * rng.uniform(0.18, 0.18 + wobble)
                        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(colors[(j + k) % len(colors)], 220))
        img = add_layer(img, pattern)
        # a big fabric label sitting on top of the pattern
        label = soft_shape(W * S * 0.5, H * S * 0.66, W * S * 0.7, H * S * 0.34, wobble * 0.4,
                           rng.uniform(-spin, spin) * 0.3, rng)
        shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).polygon([(x + 12, y + 18) for x, y in label], fill=rgba(pal["ink"], 60))
        img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(20)))
        img = add_layer(img, lambda d: d.polygon(label, fill=rgba(pal["paper"], 245)))

    # ---------- typography ----------
    d = ImageDraw.Draw(img)
    margin = 60 * S
    ink = rgba(pal["ink"])
    d.text((margin, 50 * S), "OOTD  ·  " + dt.date.today().strftime("%Y.%m.%d"),
           font=font(22 * S, True), fill=ink)
    d.text((W * S - margin, 50 * S), f"No.{seed:04d}", font=font(22 * S, True), fill=ink, anchor="ra")
    d.line([(margin, 88 * S), (W * S - margin, 88 * S)], fill=ink, width=2 * S)
    title_font = fit_font(d, title.upper() if title.isascii() else title, W * S - 2 * margin, 150 * S)
    d.text((margin - 6 * S, 100 * S), title.upper() if title.isascii() else title, font=title_font, fill=ink)
    y = 100 * S + title_font.size * 1.22
    for line in wrap(d, phrase, font(30 * S), W * S - 2 * margin)[:2]:
        d.text((margin, y), line, font=font(30 * S), fill=ink)
        y += 42 * S

    # item list with a color chip per item
    if layout == "Swatch card":
        n = max(len(items), 3)
        top, step = 0.36 * H * S, (0.93 - 0.36) * H * S / n
        for i, item in enumerate(items):
            cy = top + i * step + step / 2
            text_color = rgba(pal["paper"]) if is_dark(item_colors[i]) else ink
            d.text((margin + 20 * S, cy), item, font=font(40 * S, True), fill=text_color, anchor="lm")
            d.text((W * S * 0.84, cy), item_colors[i].upper(), font=font(20 * S), fill=text_color, anchor="rm")
    else:
        box_top = H * S * (0.56 if layout == "Textile pattern" else 0.30)
        x0 = W * S * (0.24 if layout == "Textile pattern" else 0.0) + margin
        yy = box_top
        for i, item in enumerate(items):
            d.rounded_rectangle([x0, yy + 6 * S, x0 + 30 * S, yy + 36 * S], radius=6 * S, fill=rgba(item_colors[i]),
                                outline=ink, width=S)
            d.text((x0 + 46 * S, yy + 21 * S), item, font=font(32 * S, True), fill=ink, anchor="lm")
            yy += 52 * S

    band = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([0, H * S - 78 * S, W * S, H * S], fill=rgba(pal["paper"]))
    img = Image.alpha_composite(img, band)
    d = ImageDraw.Draw(img)
    d.line([(margin, H * S - 78 * S), (W * S - margin, H * S - 78 * S)], fill=ink, width=S)
    d.text((margin, H * S - 40 * S), f"styled by {name}" if name else "styled by me",
           font=font(22 * S), fill=ink, anchor="ls")
    d.text((W * S - margin, H * S - 40 * S), f"{palette_name} · {energy_name}",
           font=font(22 * S), fill=ink, anchor="rs")

    return img.resize((W, H), Image.LANCZOS).convert("RGB")


def shape_scale(shape, cx, cy, k):
    return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in shape]


def draw_dashes(d, pts, fill, width, dash):
    pts = pts + pts[:1]
    on, left = True, dash
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        pos = 0
        while pos < seg:
            step = min(left, seg - pos)
            if on:
                a, b = pos / seg, (pos + step) / seg
                d.line([(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a), (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)],
                       fill=fill, width=width)
            pos += step
            left -= step
            if left <= 0:
                on, left = not on, dash


def is_dark(hex_color):
    r, g, b, _ = rgba(hex_color)
    return 0.299 * r + 0.587 * g + 0.114 * b < 140


# ---------------- Web page ----------------
st.set_page_config(page_title="OOTD Poster Studio", page_icon="👗", layout="wide")
st.title("👗 OOTD Poster Studio")
st.caption("Arts and Advanced Big Data · Generative Poster Web App · made with Pillow, no API key needed")
st.write("Type what you're wearing today and turn it into a fashion-magazine style poster.")

left, right = st.columns([1, 1.3])
with left:
    title = st.text_input("Poster title", "Monday Fit", max_chars=22)
    name = st.text_input("Your name or handle", "jia", max_chars=24)
    items_text = st.text_area("Today's outfit (one item per line, up to 6)",
                              "Cream knit\nWide denim\nCamel coat\nWhite sneakers", height=130)
    phrase = st.text_input("A line for today", "Soft layers for a cold, bright morning", max_chars=60)
    c1, c2 = st.columns(2)
    palette_name = c1.selectbox("Palette", list(PALETTES))
    energy_name = c2.selectbox("Energy", list(ENERGY), index=1)
    layout = st.radio("Layout", LAYOUTS, horizontal=True)
    seed = st.number_input("Variation seed", 0, 9999, 7, 1,
                           help="Change the number to redraw the shapes. The same seed gives the same poster.")
    if st.button("🎲 New variation"):
        seed = random.randint(0, 9999)

items = [line.strip() for line in items_text.splitlines() if line.strip()][:6] or ["My favorite outfit"]

with right:
    with st.spinner("Designing your poster..."):
        poster = make_poster(title.strip() or "OOTD", name.strip(), items, phrase.strip(),
                             palette_name, energy_name, layout, int(seed))
    st.image(poster, caption=f"{layout} · {palette_name} · {energy_name} · seed {seed}", width="stretch")
    buffer = io.BytesIO()
    poster.save(buffer, format="PNG")
    st.download_button("⬇️ Download PNG (900 × 1200)", buffer.getvalue(),
                       file_name=f"ootd_poster_{seed}.png", mime="image/png", type="primary")

st.caption("Everything is drawn in this Streamlit session with Pillow. Your text is not stored anywhere.")
