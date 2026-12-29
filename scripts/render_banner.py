"""Render the GitHub profile artwork. Requires Pillow with WebP support."""
from argparse import ArgumentParser
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ASSETS = Path(__file__).resolve().parents[1] / "assets"
WIDTH, HEIGHT = 1680, 620
MOTION_WIDTH, MOTION_HEIGHT = 1320, 487
FRAME_COUNT, FRAME_MS = 120, 90
STARS = [
    (587, 67, 5), (703, 94, 3), (819, 54, 6), (928, 124, 4),
    (1034, 75, 4), (1113, 114, 6), (1188, 88, 3), (1237, 146, 5),
    (756, 186, 5), (882, 224, 3), (1013, 193, 4), (1157, 177, 3),
    (535, 106, 3), (654, 239, 4), (1267, 229, 4), (471, 77, 3),
]


def backdrop():
    source = Image.open(ASSETS / "night-observatory.png").convert("RGBA")
    image = ImageOps.fit(source, (WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    shade = Image.new("RGBA", image.size)
    draw = ImageDraw.Draw(shade)
    for x in range(1040):
        opacity = round(136 * (1 - x / 1040) ** 1.45)
        draw.line((x, 0, x, HEIGHT), fill=(5, 10, 25, opacity))
    return Image.alpha_composite(image, shade)


def typography(font_path):
    def face(size, weight):
        font = ImageFont.truetype(str(font_path), size)
        font.set_variation_by_axes([weight])
        return font

    layer = Image.new("RGBA", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(layer)
    draw.line((98, 113, 149, 113), fill="#86e6e1", width=3)
    draw.text((168, 109), "SUN YAT-SEN UNIVERSITY", font=face(31, 650),
              anchor="lm", fill="#a5eee7")
    draw.text((88, 258), "Yixi Zhang", font=face(136, 790), anchor="lm", fill="#f6f8ff")
    draw.text((99, 376), "张奕希", font=face(53, 680), anchor="lm", fill="#dbe9fc")
    draw.text((100, 482), "Computer Science  /  Class of 2028", font=face(34, 510),
              anchor="lm", fill="#e0eafa")
    return layer


def draw_meteor(layer, phase, start, span, origin, travel):
    progress = (phase - start) / span
    if not 0 < progress < 1:
        return
    envelope = min(1.0, progress * 8, (1 - progress) * 5)
    x = origin[0] + travel[0] * progress
    y = origin[1] + travel[1] * progress
    draw = ImageDraw.Draw(layer)
    for i in range(17, -1, -1):
        strength = (1 - i / 18) ** 1.45
        offset = i * 4.7
        px, py = x + offset, y - offset * .47
        draw.line((px, py, px+5, py-2.35), fill=(153, 220, 255, round(235*strength*envelope)),
                  width=2 if i < 9 else 1)
    draw.ellipse((x-2, y-2, x+2, y+2), fill=(237, 251, 255, round(250*envelope)))


def draw_motion(frame):
    layer = Image.new("RGBA", (MOTION_WIDTH, MOTION_HEIGHT))
    glow = Image.new("RGBA", layer.size)
    draw, soft = ImageDraw.Draw(layer), ImageDraw.Draw(glow)
    phase = frame / FRAME_COUNT
    for index, (x, y, radius) in enumerate(STARS):
        wave = (1 + sin(2 * pi * (phase * (1 + index % 2) + index * .227))) / 2
        power = .15 + .85 * wave ** 2
        reach = max(1, round(radius * (.45 + .55 * power)))
        soft.ellipse((x-radius, y-radius, x+radius, y+radius),
                     fill=(88, 177, 255, round(130*power)))
        draw.line((x-reach, y, x+reach, y), fill=(153, 215, 255, round(150*power)))
        draw.line((x, y-reach, x, y+reach), fill=(173, 228, 255, round(167*power)))
        draw.point((x, y), fill=(240, 250, 255, round(240*power)))
    draw_meteor(layer, phase, .05, .13, (1248, 40), (-308, 145))
    draw_meteor(layer, phase, .43, .11, (929, 52), (-214, 100))
    draw_meteor(layer, phase, .76, .13, (1201, 113), (-250, 118))
    return Image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(4)), layer)


def render(font_path):
    scene, text = backdrop(), typography(font_path)
    mask = Image.new("L", scene.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, WIDTH-1, HEIGHT-1), radius=31, fill=255)
    frames = []
    for index in range(FRAME_COUNT):
        motion = draw_motion(index).resize(scene.size, Image.Resampling.LANCZOS)
        frame = Image.alpha_composite(scene, motion)
        frame = Image.alpha_composite(frame, text)
        frame.putalpha(mask)
        frames.append(frame)
    frames[0].save(ASSETS / "observatory-cover.webp", lossless=True, method=5)
    frames[0].save(ASSETS / "observatory-animation.webp", save_all=True, append_images=frames[1:],
                   duration=FRAME_MS, loop=0, lossless=True, method=4, minimize_size=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, default=Path("C:/Windows/Fonts/NotoSansSC-VF.ttf"),
                        help="Path to the Noto Sans SC variable font")
    render(parser.parse_args().font)

