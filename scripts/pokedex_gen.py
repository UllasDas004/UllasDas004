#!/usr/bin/env python3
"""
Pokédex Bug Generator
Reads from data/misc.json and generates the pokedex_bug.png asset.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
DATA_DIR = os.path.join(BASE_DIR, "data")

DATA_FILE = os.path.join(DATA_DIR, "misc.json")

def load_misc_data():
    """Load misc configuration from JSON file."""
    if not os.path.exists(DATA_FILE):
        print(f"Data file not found: {DATA_FILE}")
        return None
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def draw_pokedex(data):
    """Draw the Pokédex bug asset."""
    width = data["width"]
    height = data["height"]
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    colors = data["colors"]
    COLOR_RED = colors["red"]
    COLOR_DARK_RED = colors["dark_red"]
    COLOR_SCREEN_BG = colors["screen_bg"]
    COLOR_SCREEN_DARK = colors["screen_dark"]
    COLOR_BLUE_LENS = colors["blue_lens"]

    # 1. Main Body (Red) - Wider
    draw.rounded_rectangle([10, 60, 390, 540], radius=20, fill=COLOR_RED, outline=COLOR_DARK_RED, width=5)

    # Top part
    draw.polygon([(10, 60), (10, 10), (160, 10), (190, 40), (390, 40), (390, 60)], fill=COLOR_RED, outline=COLOR_DARK_RED)
    draw.line([(10, 60), (390, 60)], fill=COLOR_RED, width=4)

    # 2. Blue Lens (Top Left)
    draw.ellipse([30, 15, 80, 65], fill=COLOR_BLUE_LENS, outline="white", width=3)
    draw.ellipse([40, 25, 55, 40], fill="white")

    # 3. Small LEDs - Shifted Right
    draw.ellipse([260, 20, 275, 35], fill="red", outline="black")
    draw.ellipse([290, 20, 305, 35], fill="yellow", outline="black")
    draw.ellipse([320, 20, 335, 35], fill="lime", outline="black")

    # 4. The Screen Area - Wider
    draw.rounded_rectangle([40, 100, 360, 350], radius=10, fill="#DEDEDE", outline="#555555", width=3)

    # 5. The Actual Screen - Wider
    screen_rect = [60, 120, 340, 310]
    draw.rectangle(screen_rect, fill=COLOR_SCREEN_BG, outline=COLOR_SCREEN_DARK, width=3)

    # 6. D-Pad and Buttons
    # D-Pad (Left aligned, same)
    dpad_x, dpad_y = 60, 420
    draw.rectangle([dpad_x + 30, dpad_y, dpad_x + 60, dpad_y + 90], fill="#222", outline="black")
    draw.rectangle([dpad_x, dpad_y + 30, dpad_x + 90, dpad_y + 60], fill="#222", outline="black")

    # A/B Buttons (Shifted Right)
    draw.ellipse([300, 430, 340, 470], fill="#222", outline="black")

    # 7. Text
    font_path = os.path.join(ASSETS_DIR, "fonts", "PokemonGb-RAeo.ttf")
    try:
        font = ImageFont.truetype(font_path, 25)
    except:
        font = ImageFont.load_default()
        print("Default font loaded")

    # Draw text centered in the screen_rect
    dummy = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bbox = dummy.multiline_textbbox((0, 0), data["text"], font=font, align="center")
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    screen_center_x = (screen_rect[0] + screen_rect[2]) // 2
    screen_center_y = (screen_rect[1] + screen_rect[3]) // 2

    # Draw text
    draw.multiline_text((screen_center_x - text_w // 2, screen_center_y - text_h // 2),
                        data["text"], font=font, fill=COLOR_SCREEN_DARK, align="center", spacing=4)

    output_path = os.path.join(ASSETS_DIR, "misc", data["output_file"])
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path)
    print(f"Generated {output_path}")

def generate_all():
    print("=" * 50)
    print("Generating Misc Assets")
    print("=" * 50)

    # Load data from JSON
    misc_data = load_misc_data()
    if not misc_data:
        print("No misc data found!")
        return

    if "pokedex_bug" in misc_data:
        draw_pokedex(misc_data["pokedex_bug"])

    print("=" * 50)
    print("Done!")
    print("=" * 50)

if __name__ == "__main__":
    generate_all()