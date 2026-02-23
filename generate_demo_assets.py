from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def make_mk_avatar(output_path: Path, text: str = "MK", size: int = 540):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    blue = (68, 166, 255, 255)
    dark = (8, 55, 122, 255)

    pad = int(size * 0.02)
    draw.ellipse((pad, pad, size - pad, size - pad), fill=blue)

    font = None
    preferred_fonts = [
        "arialbd.ttf",
        "Arial Bold.ttf",
        "DejaVuSans-Bold.ttf",
    ]
    font_size = int(size * 0.33)
    for candidate in preferred_fonts:
        try:
            font = ImageFont.truetype(candidate, font_size)
            break
        except OSError:
            continue
    if font is None:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    tx = (size - text_w) // 2
    ty = (size - text_h) // 2 - int(size * 0.02)
    draw.text((tx, ty), text, font=font, fill=dark)

    image.save(output_path, "PNG")
    return output_path


if __name__ == "__main__":
    out = make_mk_avatar(Path("assets/mk_profile.png"))
    print(f"Generated demo avatar: {out}")
