#!/usr/bin/env python3
"""
Stat Badge Generator
Reads from data/stats.json and generates stat badge images + header.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
DATA_DIR = os.path.join(BASE_DIR, "data")

# Config
FONT_PATH = os.path.join(ASSETS_DIR, "fonts", "PokemonGb-RAeo.ttf")
FONT_HEADER = os.path.join(ASSETS_DIR, "fonts", "Pokemon Solid.ttf")

# Output directories
STATS_DIR = os.path.join(ASSETS_DIR, "stats")
HEADERS_DIR = os.path.join(ASSETS_DIR, "badges", "headers")

# Colors
COLOR_BG = "#00000000"     # Transparent
COLOR_TEXT = "#FFFFFF"     # White
COLOR_SHADOW = "#000000"   # Black Drop Shadow

DATA_FILE = os.path.join(DATA_DIR, "stats.json")

def load_stats_data():
    """Load stats configuration from JSON file."""
    if not os.path.exists(DATA_FILE):
        print(f"Data file not found: {DATA_FILE}")
        return None
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def draw_stat_badge(data, filename):
    """Draw a single stat badge."""
    img = Image.new("RGBA", (225, 50), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    try:
        font_main = ImageFont.truetype(FONT_PATH, 14)
        font_sub = ImageFont.truetype(FONT_PATH, 9)
    except:
        font_main = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    # Draw Main Stat (Value)
    text = f"{data['label']}: {data['value']}"
    draw.text((7, 7), text, font=font_main, fill=COLOR_SHADOW)  # Shadow
    draw.text((5, 5), text, font=font_main, fill=COLOR_TEXT)    # Main

    # Draw Subtext (Platform)
    draw.text((5, 30), data['subtext'], font=font_sub, fill="#DDDDDD")

    img.save(os.path.join(STATS_DIR, filename))
    print(f"Generated {filename}")

def generate_header(header_text, header_file):
    """Generate section header image."""
    try:
        font = ImageFont.truetype(FONT_HEADER, 50)
    except:
        return

    dummy = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bbox = dummy.textbbox((0, 0), header_text, font=font)
    width = (bbox[2] - bbox[0]) + 40
    height = (bbox[3] - bbox[1]) + 40

    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.text((20, 20), header_text, font=font, fill="#FFCB05", stroke_width=4, stroke_fill="#3C5AA6")

    img.save(os.path.join(HEADERS_DIR, header_file))
    print(f"Generated {header_file}")

def generate_all():
    print("=" * 50)
    print("Generating League Stats Assets")
    print("=" * 50)

    # Load data from JSON
    stats_data = load_stats_data()
    if not stats_data:
        print("No stats data found!")
        return

    os.makedirs(STATS_DIR, exist_ok=True)
    os.makedirs(HEADERS_DIR, exist_ok=True)

    # Generate each stat badge
    for stat in stats_data.get("stats", []):
        draw_stat_badge(stat, stat["file"])

    # Generate header
    generate_header(stats_data.get("header", "LEAGUE STATS"), stats_data.get("header_file", "header_league_stats.png"))

    print("=" * 50)
    print("Done!")
    print("=" * 50)

if __name__ == "__main__":
    generate_all()