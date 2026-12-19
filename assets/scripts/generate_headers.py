#!/usr/bin/env python3
"""
Header Image Generator
Reads from data/headers.json and generates all section header images.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "..", "assets")
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
HEADERS_DIR = os.path.join(ASSETS_DIR, "badges", "headers")

DATA_FILE = os.path.join(DATA_DIR, "headers.json")

os.makedirs(HEADERS_DIR, exist_ok=True)

def load_headers_data():
    """Load headers configuration from JSON file."""
    if not os.path.exists(DATA_FILE):
        print(f"Data file not found: {DATA_FILE}")
        return None
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def generate_header(data, filename):
    """Generate a single header image."""
    font_path = os.path.join(ASSETS_DIR, "fonts", os.path.basename(data["font"]["path"]))
    font_size = data["font"]["size"]
    text_color = data["font"]["color"]
    stroke_color = data["font"]["stroke_color"]
    stroke_width = data["font"]["stroke_width"]
    padding = data["font"]["padding"]

    try:
        font = ImageFont.truetype(font_path, font_size)
    except IOError:
        print(f"Could not load font at {font_path}")
        return

    # Calculate text size using textbbox
    dummy_img = Image.new('RGBA', (1, 1))
    draw = ImageDraw.Draw(dummy_img)
    bbox = draw.textbbox((0, 0), filename, font=font)  # Use filename for text? No, use the text field
    # Actually we need the text from the header entry
    # Let's find the matching header entry
    return font, padding, text_color, stroke_color, stroke_width

def generate_all():
    print("=" * 50)
    print("Generating Header Assets")
    print("=" * 50)

    # Load data from JSON
    headers_data = load_headers_data()
    if not headers_data:
        print("No headers data found!")
        return

    font_config = headers_data.get("font", {})
    font_path = os.path.join(ASSETS_DIR, "fonts", os.path.basename(font_config.get("path", "Pokemon Solid.ttf")))
    font_size = font_config.get("size", 80)
    text_color = font_config.get("color", "#FFCB05")
    stroke_color = font_config.get("stroke_color", "#3C5AA6")
    stroke_width = font_config.get("stroke_width", 5)
    padding = font_config.get("padding", 20)

    try:
        font = ImageFont.truetype(font_path, font_size)
    except IOError:
        print(f"Could not load font at {font_path}")
        return

    for header in headers_data.get("headers", []):
        filename = header["file"]
        text = header["text"]

        # Calculate text size
        dummy_img = Image.new('RGBA', (1, 1))
        draw = ImageDraw.Draw(dummy_img)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Image dimensions
        width = text_width + padding * 2
        height = text_height + padding * 2 + 20  # Extra height for safety

        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Position
        x = padding
        y = padding

        # Draw Stroke
        draw.text((x, y), text, font=font, fill=text_color, stroke_width=stroke_width, stroke_fill=stroke_color)

        out_path = os.path.join(HEADERS_DIR, filename)
        img.save(out_path)
        print(f"Generated {filename}")

    print("=" * 50)
    print("Done!")
    print("=" * 50)

if __name__ == "__main__":
    generate_all()