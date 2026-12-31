"""Teal background (#33D5CA) for YASB's app icon and tray icon. The white Y stays white. Run from the source root."""

import io
import struct
from pathlib import Path

from PIL import Image

TEAL = (0x33, 0xD5, 0xCA)
DARK = (14, 16, 20)
IMAGES = Path("src/assets/images")
ICO_SIZES = (16, 24, 32, 48, 64, 128)


def recolour(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    out = []
    for r, g, b, a in image.getdata():
        # 0 = the dark background, 1 = the white letter; edge pixels lie in between
        t = max(0.0, min(1.0, ((r - DARK[0]) / (255 - DARK[0]) + (g - DARK[1]) / (255 - DARK[1]) + (b - DARK[2]) / (255 - DARK[2])) / 3))
        out.append((*(round(c + (255 - c) * t) for c in TEAL), a))
    image.putdata(out)
    return image


def main() -> None:
    png = IMAGES / "app_icon.png"
    recolour(Image.open(png)).save(png)

    ico = IMAGES / "app_icon.ico"
    blobs = []
    with Image.open(ico) as source:
        if source.info["sizes"] != {(s, s) for s in ICO_SIZES}:
            raise SystemExit(f"unexpected icon sizes: {source.info['sizes']}")
        for size in ICO_SIZES:
            buffer = io.BytesIO()
            recolour(source.ico.getimage((size, size))).save(buffer, "PNG")
            blobs.append((size, buffer.getvalue()))
    head, offset = struct.pack("<HHH", 0, 1, len(blobs)), 6 + 16 * len(blobs)
    for size, blob in blobs:
        head += struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(blob), offset)
        offset += len(blob)
    ico.write_bytes(head + b"".join(blob for _, blob in blobs))

    for path in (png, ico):
        with Image.open(path) as check:
            corner = check.convert("RGBA").getpixel((check.width // 2, check.height // 12))
        if max(abs(c - t) for c, t in zip(corner, TEAL)) > 3:
            raise SystemExit(f"{path}: background is {corner}")
        print(f"{path}: background {corner}")


if __name__ == "__main__":
    main()
