"""Generate clean editorial page-only mockup screenshots of generic vs. honest
local-business websites (dentist, law firm, clinic) in Yasir K.'s maroon & cream palette.

Usage:
    python tools/make_mockups.py reels/<name>

Rules:
- Writes page-only PNGs to reels/<name>/assets/screens/ (no built-in browser bar,
  since reel_kit's `screen` kind already renders the browser window chrome).
- Invented businesses with example.com domains only (never real businesses/domains).
- Strictly no fake analytics, numbers, or performance stats.
"""
import argparse
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent

CREAM = (247, 239, 231)
CARD = (255, 249, 243)
SAND = (234, 217, 198)
MAROON = (74, 15, 20)
MAROON_DARK = (46, 9, 13)
MAROON_SOFT = (107, 30, 36)
MUTED = (128, 92, 95)
RED = (182, 44, 44)
GREEN = (32, 128, 72)
GRAY_UI = (224, 212, 200)
WHITE = (255, 255, 255)


def load_font(size: int, bold: bool = False):
    brand_fonts = ROOT / "brand" / "fonts"
    candidates = []
    if bold:
        candidates += [
            brand_fonts / "Poppins-ExtraBold.ttf",
            brand_fonts / "Poppins-Bold.ttf",
            brand_fonts / "Inter-Bold.ttf",
            pathlib.Path(r"C:\Windows\Fonts\segoeuib.ttf"),
            pathlib.Path(r"C:\Windows\Fonts\arialbd.ttf"),
            pathlib.Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            pathlib.Path("/Library/Fonts/DejaVuSans-Bold.ttf"),
        ]
    else:
        candidates += [
            brand_fonts / "Inter-Regular.ttf",
            brand_fonts / "Poppins-Regular.ttf",
            pathlib.Path(r"C:\Windows\Fonts\segoeui.ttf"),
            pathlib.Path(r"C:\Windows\Fonts\arial.ttf"),
            pathlib.Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            pathlib.Path("/Library/Fonts/DejaVuSans.ttf"),
        ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def make_generic_dentist(out_dir: pathlib.Path):
    w, h = 1080, 680
    img = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(img)

    # Top site nav (page content starts directly at the top — no duplicate browser bar)
    d.text((52, 40), "BRIGHT SMILE DENTAL", fill=MAROON, font=load_font(26, True))
    for i, nav in enumerate(("About", "Services", "Contact")):
        d.text((660 + i * 125, 42), nav, fill=MUTED, font=load_font(23, False))
    d.line([48, 92, w - 48, 92], fill=GRAY_UI, width=2)

    # Hero copy
    d.rounded_rectangle([52, 134, 310, 176], radius=20, fill=SAND)
    d.text((78, 143), "WELCOME TO OUR SITE", fill=MAROON_SOFT, font=load_font(19, True))
    d.text((52, 204), "We're the Best Dentist", fill=MAROON, font=load_font(58, True))
    d.text((52, 276), "in the City.", fill=MAROON, font=load_font(58, True))
    d.text((52, 368), "Trusted, professional, compassionate care for your family.", fill=MUTED, font=load_font(26, False))
    d.rounded_rectangle([52, 438, 326, 512], radius=36, fill=MAROON)
    d.text((104, 456), "Book a call", fill=WHITE, font=load_font(31, True))

    # Placeholder stock photo block
    d.rounded_rectangle([720, 134, 1028, 512], radius=24, fill=SAND)
    d.text((796, 294), "STOCK", fill=MUTED, font=load_font(36, True))
    d.text((792, 340), "PHOTO", fill=MUTED, font=load_font(36, True))

    # Red X strike + stamp
    d.line([80, 215, 680, 405], fill=RED, width=14)
    d.line([680, 215, 80, 405], fill=RED, width=14)
    d.rounded_rectangle([552, 548, 1028, 632], radius=16, fill=WHITE, outline=RED, width=5)
    d.text((590, 570), "NO REAL ANSWERS", fill=RED, font=load_font(35, True))

    img.save(out_dir / "generic_dentist.png")


def make_generic_law(out_dir: pathlib.Path):
    w, h = 1080, 680
    img = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(img)

    # Top site nav
    d.text((52, 40), "STERLING LAW FIRM", fill=MAROON, font=load_font(26, True))
    for i, nav in enumerate(("Practice", "Team", "Contact")):
        d.text((660 + i * 125, 42), nav, fill=MUTED, font=load_font(23, False))
    d.line([48, 92, w - 48, 92], fill=GRAY_UI, width=2)

    # Dark generic hero band
    d.rounded_rectangle([48, 126, w - 48, 518], radius=26, fill=MAROON_DARK)
    d.text((92, 182), "Top-Rated Law Firm", fill=WHITE, font=load_font(58, True))
    d.text((92, 256), "Fighting For You.", fill=(249, 185, 140), font=load_font(58, True))
    d.text((92, 352), "Aggressive representation. Call for a free consultation.", fill=(224, 200, 194), font=load_font(26, False))
    d.rounded_rectangle([92, 412, 405, 484], radius=36, fill=SAND)
    d.text((132, 430), "Book a call today", fill=MAROON_DARK, font=load_font(29, True))

    # Cross out + stamp
    d.line([92, 190, 690, 380], fill=RED, width=13)
    d.rounded_rectangle([534, 548, 1028, 632], radius=16, fill=WHITE, outline=RED, width=5)
    d.text((568, 571), "EVERY FIRM SAYS THIS", fill=RED, font=load_font(31, True))

    img.save(out_dir / "generic_law.png")


def make_honest_clinic(out_dir: pathlib.Path):
    w, h = 1080, 680
    img = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(img)

    # Page header
    d.rounded_rectangle([52, 38, 290, 80], radius=20, fill=MAROON)
    d.text((78, 46), "HONEST GUIDE", fill=WHITE, font=load_font(20, True))
    d.text((314, 46), "yourclinic.example.com/do-i-need-a-root-canal", fill=MUTED, font=load_font(20, False))
    d.text((52, 106), "Do I even need a root canal?", fill=MAROON, font=load_font(54, True))
    d.text((52, 178), "Short answer: not always. Here's how to tell before you book.", fill=MUTED, font=load_font(26, False))

    # Two honest side-by-side cards
    d.rounded_rectangle([52, 246, 520, 552], radius=22, fill=CARD, outline=GRAY_UI, width=3)
    d.text((84, 282), "Probably NOT needed", fill=GREEN, font=load_font(30, True))
    for i, line in enumerate(("• Mild cold sensitivity", "• Pain fades in seconds", "• Old worn filling")):
        d.text((84, 348 + i * 56), line, fill=MAROON, font=load_font(27, False))

    d.rounded_rectangle([560, 246, 1028, 552], radius=22, fill=MAROON)
    d.text((592, 282), "Call us if you notice:", fill=(249, 185, 140), font=load_font(30, True))
    for i, line in enumerate(("• Pain wakes you at night", "• Lingers after hot drinks", "• Swelling near the gum")):
        d.text((592, 348 + i * 56), line, fill=WHITE, font=load_font(27, False))

    d.rounded_rectangle([52, 582, 540, 642], radius=28, fill=SAND)
    d.text((84, 597), "Quoted by ChatGPT & Google AI", fill=MAROON, font=load_font(24, True))

    img.save(out_dir / "honest_clinic.png")


def main():
    parser = argparse.ArgumentParser(description="Generate page-only editorial website mockups for a reel.")
    parser.add_argument("reel", help="Path to the reel folder, e.g. reels/ai-answers-honest-pages")
    args = parser.parse_args()

    out_dir = pathlib.Path(args.reel).resolve() / "assets" / "screens"
    out_dir.mkdir(parents=True, exist_ok=True)
    make_generic_dentist(out_dir)
    make_generic_law(out_dir)
    make_honest_clinic(out_dir)
    print("generated mockups:", sorted(p.name for p in out_dir.glob("*.png")), "->", out_dir)


if __name__ == "__main__":
    main()
