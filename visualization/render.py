"""Make the README animation from exact integer tests. Requires Pillow and DejaVu fonts."""

from pathlib import Path
from math import cos, sin
from PIL import Image, ImageDraw, ImageFont
from window import window

labels = [
    "Numerators",
    "Rational halves of (0, 0)",
    "Full 4-torsion",
    "Full 3-torsion",
    "Line filters",
    "Testing point",
    "Certified count",
]
out = Path(__file__).resolve().parent


def font(size, face="Sans"):
    return ImageFont.truetype("DejaVu" + face + ".ttf", size * 2)


def draw_frame(data, frame):
    f = frame / 13
    step = int(f)
    t = f - step
    transition = max(0, min(1, 1.6 * t))
    theta = 0.54 + 0.008 * frame
    phi = 0.32 + 0.09 * sin(0.05 * frame)
    paper = "#f9f8f3"
    navy = "#102b42"
    teal = "#006e68"
    amber = "#d2511b"
    grey = "#526575"
    im = Image.new("RGB", (1600, 800), paper)
    draw = ImageDraw.Draw(im)

    def text(x, y, label, sz, color, face="Sans", anchor="la"):
        draw.text((x * 2, y * 2), label, fill=color, font=font(sz, face), anchor=anchor)

    text(32, 24, "ELLIPTIC CURVES    /    FIELD 01", 11, teal, "Sans-Bold")
    text(30, 49, "The torsion sieve", 27, navy, "Serif")
    draw.line((64, 193, 719, 193), fill="#c6d2ce", width=2)
    for h, l in enumerate(labels):
        y = 113 + h * 31
        active = h == step
        color = (
            (amber if h == 6 else teal) if active else (navy if h < step else "#859399")
        )
        if active:
            draw.rounded_rectangle(
                (47, 2 * y - 9, 720, 2 * y + 46),
                radius=8,
                fill="#f9e7d9" if h == 6 else "#dceee8",
            )
        text(33, y + 2, str(h + 1).zfill(2), 11, color, "SansMono")
        text(62, y, l, 14, color, "Sans-Bold" if active else "Sans")
        text(
            349,
            y,
            "{:,}".format(sum(x >= h for x in data)) if h <= step else "–",
            14,
            color,
            "SansMono-Bold" if active else "SansMono",
            "ra",
        )
    text(32, 347, "One dot per numerator,  i / 28,008,291", 12, grey)
    text(32, 367, "Window centered on the recorded hit", 12, grey)

    def project(x, y, z):
        a = x * cos(theta) + z * sin(theta)
        b = z * cos(theta) - x * sin(theta)
        d = b * cos(phi) - y * sin(phi)
        return 1160 + 28.3 * a, 363 + 28.3 * (y * cos(phi) + b * sin(phi)), d

    for j in range(8):
        a = [(j >> s & 1) * 16 - 8 for s in range(3)]
        for k in range(3):
            if (j >> k) & 1:
                continue
            b = a[:]
            b[k] = 8
            draw.line((project(*a)[:2], project(*b)[:2]), fill="#c6d2ce", width=2)
    dots = []
    for i, h in enumerate(data):
        if h < step - 1:
            continue
        x, y, z = project((i & 15) - 7.5, ((i >> 4) & 15) - 7.5, (i >> 8) - 7.5)
        dots.append((z, x, y, h))
    for z, x, y, h in sorted(dots):
        if h < step and transition >= 1:
            continue
        r = (3.6 if step < 2 else 5 if step < 4 else 8 if step < 6 else 11) * (
            1 + 0.018 * z
        )
        color = (
            ("#13615e" if z > 0 else "#58a19c")
            if step
            else ("#254966" if z > 0 else "#7893a3")
        )
        if h < step:
            r *= 1 - transition
            color = "#aebec1"
        if step == 6 and h == 6:
            color = amber
            draw.ellipse((x - 25, y - 25, x + 25, y + 25), outline=amber, width=3)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color)
    text(
        583,
        365,
        "i = 2,229,249   ·   order 2⁵⁹" if step == 6 else "16 × 16 × 16",
        13,
        amber if step == 6 else grey,
        "Sans-Bold",
        "ma",
    )
    return im.resize((800, 400), Image.Resampling.LANCZOS).quantize(
        colors=112, method=Image.Quantize.FASTOCTREE
    )


if __name__ == "__main__":
    data = list(map(int, window()))
    frames = [draw_frame(data, i) for i in range(91)]
    frames[0].save(
        out / "sieve.gif",
        save_all=True,
        append_images=frames[1:],
        loop=0,
        duration=[70] * 90 + [2100],
        disposal=2,
        optimize=True,
    )
