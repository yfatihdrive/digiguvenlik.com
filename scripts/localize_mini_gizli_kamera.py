import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

INPUT_DIR = Path(
    r"C:/Users/Monster/.gemini/antigravity/brain/883edb98-5bc8-41d1-9aa9-7531463b62d9/.user_uploaded"
)
OUTPUT_DIR = Path("public/uploads/products/mini-gizli-kamera")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
FONT_REG = "C:/Windows/Fonts/segoeui.ttf"
FONT_ARIAL_BD = "C:/Windows/Fonts/arialbd.ttf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def sample_color(img: Image.Image, x: int, y: int) -> tuple[int, int, int]:
    px = img.getpixel((max(0, min(img.width - 1, x)), max(0, min(img.height - 1, y))))
    return px[:3]


def erase_box(img: Image.Image, box: tuple[int, int, int, int], color=(255, 255, 255)):
    draw = ImageDraw.Draw(img)
    draw.rectangle(box, fill=color)


def soft_inpaint_box(img: Image.Image, box: tuple[int, int, int, int]):
    """Replace text over textured/photo region by blurring a slightly larger crop and pasting back."""
    x1, y1, x2, y2 = box
    pad = 12
    crop = img.crop((max(0, x1 - pad), max(0, y1 - pad), min(img.width, x2 + pad), min(img.height, y2 + pad)))
    blurred = crop.filter(ImageFilter.GaussianBlur(radius=7))
    inner = blurred.crop((pad, pad, pad + (x2 - x1), pad + (y2 - y1)))
    img.paste(inner, (x1, y1))


def draw_centered(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, fnt, fill):
    draw.text((cx, cy), text, font=fnt, fill=fill, anchor="mm")


def save_webp(img: Image.Image, filename: str):
    # Resize smoothly to 1000x1000 square for crisp, uniform e-commerce gallery
    out = img.convert("RGB").resize((1000, 1000), Image.Resampling.LANCZOS)
    out_path = OUTPUT_DIR / filename
    out.save(out_path, "WEBP", quality=88, method=6)
    size_kb = out_path.stat().st_size / 1024
    print(f"Saved {out_path} ({out.size[0]}x{out.size[1]}, {size_kb:.1f} KB)")


def process_1():
    img = Image.open(INPUT_DIR / "media_1796154409526_0197a976.jpg").convert("RGB")
    # Remove right-edge ^ v widget
    erase_box(img, (655, 305, img.width, 420), (255, 255, 255))
    save_webp(img, "1-ana-tr-v1.webp")


def process_2():
    img = Image.open(INPUT_DIR / "media_1796154415762_098fa9b2.jpg").convert("RGB")
    draw = ImageDraw.Draw(img)

    # Remove right-edge ^ v widget
    erase_box(img, (655, 305, img.width, 420), (255, 255, 255))

    # Replace "Mini Camera" -> "Mini Kamera"
    erase_box(img, (195, 50, 610, 155), (255, 255, 255))
    draw_centered(draw, 405, 102, "Mini Kamera", font(FONT_ARIAL_BD, 62), (22, 131, 216))

    # Replace "Night Vision" inside badge 2 (use dark charcoal badge color)
    erase_box(img, (34, 396, 108, 414), (62, 64, 67))
    draw_centered(draw, 71, 405, "Gece Görüşü", font(FONT_BOLD, 11), (225, 220, 210))

    # Replace "Motion Detection" inside badge 4 (use dark charcoal badge color)
    erase_box(img, (26, 636, 114, 654), (62, 64, 67))
    draw_centered(draw, 70, 645, "Hareket Algılama", font(FONT_BOLD, 10), (225, 220, 210))

    save_webp(img, "2-ozellikler-tr-v1.webp")


def process_3():
    img = Image.open(INPUT_DIR / "media_1796154422190_35fad5b2.jpg").convert("RGB")
    draw = ImageDraw.Draw(img)

    # Remove right-edge ^ v widget cleanly without clipping thumb
    erase_box(img, (668, 318, img.width, 412), (255, 255, 255))

    # Replace "1080P, 160° WIDE ANGLE" -> "1080P, 160° GENİŞ AÇI"
    erase_box(img, (75, 65, 655, 130), (255, 255, 255))
    draw_centered(draw, 362, 98, "1080P, 160° GENİŞ AÇI", font(FONT_BOLD, 42), (41, 152, 213))

    save_webp(img, "3-genis-aci-tr-v1.webp")


def process_4():
    img = Image.open(INPUT_DIR / "media_1796154429494_84be3af6.jpg").convert("RGB")
    draw = ImageDraw.Draw(img)

    # Remove right-edge ^ v widget
    erase_box(img, (655, 300, img.width, 400), (255, 255, 255))

    # "Specification" -> "Teknik Özellikler"
    erase_box(img, (42, 48, 305, 105), (255, 255, 255))
    draw.text((52, 58), "Teknik Özellikler", font=font(FONT_REG, 32), fill=(25, 25, 25))

    # "camera" -> "Kamera" (keep blue line below y=178 intact)
    erase_box(img, (65, 138, 220, 177), (255, 255, 255))
    draw.text((74, 144), "Kamera", font=font(FONT_REG, 27), fill=(25, 25, 25))

    # "TF Card slot" -> "Hafıza Kartı Yuvası"
    erase_box(img, (405, 344, 645, 396), (255, 255, 255))
    draw.text((408, 355), "Hafıza Kartı Yuvası", font=font(FONT_REG, 25), fill=(25, 25, 25))

    # "Infrared Lamp" -> "Kızılötesi Işık" (erase full text & redraw vertical blue pointer)
    erase_box(img, (40, 550, 255, 624), (255, 255, 255))
    draw.line([(97, 548), (97, 582)], fill=(77, 130, 158), width=2)
    draw.text((48, 584), "Kızılötesi Işık", font=font(FONT_REG, 25), fill=(25, 25, 25))

    # "Button" -> "Kontrol Tuşu"
    erase_box(img, (212, 598, 350, 645), (255, 255, 255))
    draw.text((216, 604), "Kontrol Tuşu", font=font(FONT_REG, 25), fill=(25, 25, 25))

    # "Charging Jack" -> "Şarj Girişi"
    erase_box(img, (380, 583, 645, 636), (255, 255, 255))
    draw.text((386, 590), "Şarj Girişi", font=font(FONT_REG, 28), fill=(25, 25, 25))

    save_webp(img, "4-teknik-olculer-tr-v1.webp")


def process_5():
    img = Image.open(INPUT_DIR / "media_1796154435670_152773fd.jpg").convert("RGB")
    draw = ImageDraw.Draw(img)

    # Remove right-edge ^ v widget cleanly without clipping camera
    erase_box(img, (676, 326, img.width, 418), (255, 255, 255))

    # Main title next to X5
    erase_box(img, (158, 35, 515, 134), (255, 255, 255))
    draw.text((164, 42), "WiFi Destekli", font=font(FONT_BOLD, 34), fill=(25, 25, 25))
    draw.text((164, 84), "Uzaktan Canlı İzleme", font=font(FONT_BOLD, 31), fill=(25, 25, 25))

    # Subtitle 2 lines
    erase_box(img, (42, 134, 525, 180), (255, 255, 255))
    draw.text((46, 136), "Kameranın WiFi ağına bağlanarak anlık izleme desteği", font=font(FONT_REG, 15), fill=(55, 55, 55))
    draw.text((46, 157), "Modeme bağlanarak uzaktan canlı izleme imkânı", font=font(FONT_REG, 15), fill=(55, 55, 55))

    # Right caption (also cover "Smart Phone")
    erase_box(img, (365, 388, 705, 535), (255, 255, 255))
    draw.text((370, 405), "Apple ve Android", font=font(FONT_REG, 27), fill=(25, 25, 25))
    draw.text((370, 444), "Akıllı Telefon Uygulaması", font=font(FONT_REG, 26), fill=(25, 25, 25))

    # Bottom orange bar
    bar_col = sample_color(img, 200, 700)
    erase_box(img, (0, 679, 530, 724), bar_col)
    draw.text((16, 691), "IPHONE, IPAD VE ANDROID CİHAZLARLA UYUMLU", font=font(FONT_BOLD, 18), fill=(255, 255, 255))

    save_webp(img, "5-wifi-uygulama-tr-v1.webp")


def process_6():
    img = Image.open(INPUT_DIR / "media_1796154442213_744bfc08.jpg").convert("RGB")
    draw = ImageDraw.Draw(img)

    # Remove right-edge ^ v widget cleanly without clipping camera
    erase_box(img, (666, 318, img.width, 410), (255, 255, 255))

    # "Recording" inside phone screen -> "Kayıt"
    soft_inpaint_box(img, (75, 252, 168, 286))
    draw_centered(draw, 121, 268, "Kayıt", font(FONT_BOLD, 21), (255, 255, 255))

    # Bottom labels (keep Android / iOS)
    erase_box(img, (15, 670, 126, 708), (255, 255, 255))
    draw_centered(draw, 71, 686, "Geniş Açı", font(FONT_REG, 16), (45, 45, 45))

    erase_box(img, (128, 670, 260, 708), (255, 255, 255))
    draw_centered(draw, 194, 686, "Hareket Algılama", font(FONT_REG, 15), (45, 45, 45))

    erase_box(img, (262, 670, 368, 708), (255, 255, 255))
    draw_centered(draw, 315, 686, "Gece Görüşü", font(FONT_REG, 16), (45, 45, 45))

    save_webp(img, "6-gece-gorusu-tr-v1.webp")


if __name__ == "__main__":
    process_1()
    process_2()
    process_3()
    process_4()
    process_5()
    process_6()
    print("Done!")
