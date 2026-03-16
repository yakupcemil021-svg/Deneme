"""
İkon oluşturucu: icon.svg → çeşitli boyutlarda PNG
Çalıştır: python generate_icons.py
Gereksinim: pip install cairosvg  VEYA  pip install Pillow (fallback)
"""
import os
import sys

SIZES = [72, 96, 128, 192, 512]
SVG_FILE = os.path.join(os.path.dirname(__file__), "icon.svg")
OUT_DIR  = os.path.dirname(__file__)


def generate_with_cairosvg():
    import cairosvg
    for size in SIZES:
        out = os.path.join(OUT_DIR, f"icon-{size}.png")
        cairosvg.svg2png(url=SVG_FILE, write_to=out, output_width=size, output_height=size)
        print(f"  ✓ icon-{size}.png")


def generate_with_pillow():
    """Pillow SVG desteği yoksa basit renkli placeholder üretir."""
    from PIL import Image, ImageDraw, ImageFont

    bg     = (26, 29, 39)
    accent = (79, 142, 247)
    red    = (231, 76, 60)

    for size in SIZES:
        img  = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        r = size // 2
        # Yuvarlak arka plan
        draw.rounded_rectangle([0, 0, size, size], radius=size // 5, fill=bg)

        # Pin dairesi
        pad = size // 5
        draw.ellipse([pad, pad, size - pad, int(size * 0.65)], fill=accent)

        # İç nokta
        ip = int(size * 0.35)
        draw.ellipse([ip, ip, size - ip, size - ip], fill=red)

        out = os.path.join(OUT_DIR, f"icon-{size}.png")
        img.save(out, "PNG")
        print(f"  ✓ icon-{size}.png (placeholder)")


if __name__ == "__main__":
    print("İkonlar oluşturuluyor…")
    try:
        generate_with_cairosvg()
        print("cairosvg ile tamamlandı.")
    except ImportError:
        try:
            generate_with_pillow()
            print("Pillow ile tamamlandı (placeholder).")
            print("Daha iyi ikonlar için: pip install cairosvg")
        except ImportError:
            print("HATA: cairosvg veya Pillow kurulu değil.")
            print("Çalıştır: pip install cairosvg")
            sys.exit(1)
