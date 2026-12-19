#!/usr/bin/env python3
"""
Social Card Generator
Reads from data/socials.json and generates social card images + header.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
DATA_DIR = os.path.join(BASE_DIR, "data")

# Config
FONT_TEXT = os.path.join(ASSETS_DIR, "fonts", "PokemonGb-RAeo.ttf")
FONT_HEADER = os.path.join(ASSETS_DIR, "fonts", "Pokemon Solid.ttf")

DATA_FILE = os.path.join(DATA_DIR, "socials.json")

# Colors
COLOR_BG = "#383838"
COLOR_TEXT = "#FFFFFF"

def load_socials_data():
    """Load socials configuration from JSON file."""
    if not os.path.exists(DATA_FILE):
        print(f"Data file not found: {DATA_FILE}")
        return None
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def draw_social_card(data, filename):
    """Draw a single social card."""
    width = 250
    height = 100
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Main Box
    draw.rounded_rectangle([0, 0, width, height], radius=10, fill=COLOR_BG, outline=data["color_primary"], width=4)

    try:
        font_type = ImageFont.truetype(FONT_TEXT, 10)
        font_label = ImageFont.truetype(FONT_TEXT, 16)
        font_val = ImageFont.truetype(FONT_TEXT, 8)
    except:
        font_type = ImageFont.load_default()
        font_label = ImageFont.load_default()
        font_val = ImageFont.load_default()

    # Decor: Pokeball simplified
    draw.ellipse([width-40, -10, width+10, 40], fill=data["color_dark"])

    # Type Label (Top Left)
    draw.text((15, 10), data["type_name"], font=font_type, fill=data["color_primary"])

    # Main Label (Center)
    draw.text((15, 35), data["label"], font=font_label, fill=COLOR_TEXT)

    # Value/Handle (Bottom)
    draw.text((15, 70), data["value"], font=font_val, fill="#AAAAAA")

    # Type Icon (Simulated with simple shapes)
    cx, cy = width - 30, height - 30
    draw.ellipse([cx-15, cy-15, cx+15, cy+15], fill=data["color_primary"])

    img.save(os.path.join(ASSETS_DIR, "social", filename))
    print(f"Generated {filename}")

def generate_header(header_text, header_file):
    """Generate section header image."""
    try:
        font = ImageFont.truetype(FONT_HEADER, 60)
    except:
        return

    dummy = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bbox = dummy.textbbox((0, 0), header_text, font=font)
    width = (bbox[2] - bbox[0]) + 40
    height = (bbox[3] - bbox[1]) + 40

    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.text((20, 20), header_text, font=font, fill="#FFCB05", stroke_width=4, stroke_fill="#3C5AA6")

    img.save(os.path.join(ASSETS_DIR, "badges", "headers", header_file))
    print(f"Generated {header_file}")

def generate_all():
    print("=" * 50)
    print("Generating Social Assets")
    print("=" * 50)

    # Load data from JSON
    socials_data = load_socials_data()
    if not socials_data:
        print("No socials data found!")
        return

    os.makedirs(os.path.join(ASSETS_DIR, "social"), exist_ok=True)
    os.makedirs(os.path.join(ASSETS_DIR, "badges", "headers"), exist_ok=True)

    # Generate each social card
    for link in socials_data.get("links", []):
        draw_social_card(link, link["image"])

    # Generate header
    generate_header(socials_data.get("header", "CHOOSE YOUR STARTER"), socials_data.get("header_file", "header_socials.png"))

    print("=" * 50)
    print("Done!")
    print("=" * 50)

if __name__ == "__main__":
    generate_all()