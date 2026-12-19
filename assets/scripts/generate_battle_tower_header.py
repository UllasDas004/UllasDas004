#!/usr/bin/env python3
"""
Battle Tower Header Generator
Generates the 'BATTLE TOWER' section header with tower silhouette.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import json

# ─── Paths ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS_DIR = os.path.join(BASE_DIR, "fonts")
HEADERS_DIR = os.path.join(BASE_DIR, "badges", "headers")

os.makedirs(HEADERS_DIR, exist_ok=True)

# ─── Fonts ──────────────────────────────────────────────────────────────
POKEMON_SOLID = os.path.join(FONTS_DIR, "Pokemon Solid.ttf")
POKEMON_GB = os.path.join(FONTS_DIR, "PokemonGb-RAeo.ttf")

# ─── Colors ─────────────────────────────────────────────────────────────
POKE_YELLOW = "#FFCB05"
POKE_BLUE = "#3C5AA6"
AZURE_LIGHT = "#00BCF2"
TRANSPARENT = "#00000000"

# ─── Helper Functions ───────────────────────────────────────────────────

def load_font(path, size, fallback=True):
    try:
        return ImageFont.truetype(path, size)
    except Exception as e:
        print(f"Font load failed ({path}): {e}")
        if fallback:
            return ImageFont.load_default()
        return None


def load_header_config():
    """Load header config from experience.json"""
    DATA_FILE = os.path.join(BASE_DIR, "..", "data", "experience.json")
    if not os.path.exists(DATA_FILE):
        return {"header": "BATTLE TOWER", "header_file": "header_battle_tower.png"}
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
        return {
            "header": data.get("header", "BATTLE TOWER"),
            "header_file": data.get("header_file", "header_battle_tower.png")
        }


def generate_tower_header():
    """Generate 'BATTLE TOWER' header with tower silhouette."""
    config = load_header_config()
    text = config["header"]
    output_name = config["header_file"]

    font = load_font(POKEMON_SOLID, 72)
    if not font:
        return

    dummy = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bbox = dummy.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    # Extra width for tower silhouette on sides
    padding = 40
    tower_width = 60
    width = tw + padding * 2 + tower_width * 2
    height = th + padding * 2 + 30

    img = Image.new('RGBA', (width, height), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # Draw tower silhouette (left and right)
    tower_color = POKE_BLUE
    # Left tower
    draw.rectangle([padding - tower_width, padding, padding - 10, height - padding], fill=tower_color)
    # Tower windows (left)
    for i in range(4):
        wy = padding + 15 + i * 35
        draw.rectangle([padding - tower_width + 5, wy, padding - 15, wy + 20], fill=AZURE_LIGHT)
    # Right tower
    draw.rectangle([width - padding + 10, padding, width - padding + tower_width, height - padding], fill=tower_color)
    for i in range(4):
        wy = padding + 15 + i * 35
        draw.rectangle([width - padding + 15, wy, width - padding + tower_width - 5, wy + 20], fill=AZURE_LIGHT)

    # Draw text centered
    x = (width - tw) // 2
    y = padding + 10
    # Stroke
    draw.text((x, y), text, font=font, fill=POKE_YELLOW, stroke_width=5, stroke_fill=POKE_BLUE)

    out_path = os.path.join(HEADERS_DIR, output_name)
    img.save(out_path)
    print(f"Generated header: {out_path}")


def generate_all():
    print("=" * 50)
    print("Generating Battle Tower Header")
    print("=" * 50)
    generate_tower_header()
    print("=" * 50)
    print("Done!")
    print("=" * 50)


if __name__ == "__main__":
    generate_all()