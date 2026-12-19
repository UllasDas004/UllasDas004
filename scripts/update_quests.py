#!/usr/bin/env python3
"""
Quest Card Generator
Reads from data/quests.json and generates quest card images + category headers.
"""

from PIL import Image, ImageDraw, ImageFont
import textwrap
import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
DATA_DIR = os.path.join(BASE_DIR, "data")

# Config
FONT_TEXT = os.path.join(ASSETS_DIR, "fonts", "PokemonGb-RAeo.ttf")
FONT_HEADER = os.path.join(ASSETS_DIR, "fonts", "Pokemon Solid.ttf")

DATA_FILE = os.path.join(DATA_DIR, "quests.json")

# Colors
COLOR_BG = "#383838"
COLOR_BORDER = "#A8A8A8"
COLOR_TITLE = "#FFCB05"
COLOR_TEXT = "#FFFFFF"
COLOR_ACCENT = "#3C5AA6"

def load_quests_data():
    """Load quests configuration from JSON file."""
    if not os.path.exists(DATA_FILE):
        print(f"Data file not found: {DATA_FILE}")
        return None
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def draw_quest_card(data, filename):
    """Draw a single quest card."""
    width = 800  # Wide Banner
    height = 140
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Main Box
    draw.rounded_rectangle([0, 0, width, height], radius=10, fill=COLOR_BG, outline=COLOR_BORDER, width=4)

    try:
        font_title = ImageFont.truetype(FONT_TEXT, 24)
        font_desc = ImageFont.truetype(FONT_TEXT, 16)
        font_small = ImageFont.truetype(FONT_TEXT, 14)
    except:
        font_title = ImageFont.load_default()
        font_desc = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # Title
    draw.text((20, 15), data["title"], font=font_title, fill=COLOR_TITLE)

    # Level (Right aligned)
    level = data.get("level", "")
    bbox = draw.textbbox((0, 0), level, font=font_title)
    w = bbox[2] - bbox[0]
    draw.text((width - w - 20, 15), level, font=font_title, fill=COLOR_TEXT)

    # Description (Wrapped)
    lines = textwrap.wrap(data["description"], width=60)
    y_text = 55
    for line in lines[:2]:  # Max 2 lines
        draw.text((20, y_text), line, font=font_desc, fill=COLOR_TEXT)
        y_text += 25

    # Tech Stack (Bottom)
    techs = data.get("techs", [])
    tech_str = "Loot: " + ", ".join(techs)
    draw.text((20, height - 30), tech_str, font=font_small, fill=COLOR_ACCENT)

    # Save to category folder
    category = data.get("category", "dsa-cp")
    out_dir = os.path.join(ASSETS_DIR, "quests", category)
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, filename))
    print(f"Generated {category}/{filename}")

def generate_header(text, filename):
    """Generate section header image."""
    try:
        font = ImageFont.truetype(FONT_HEADER, 60)
    except:
        return

    dummy = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bbox = dummy.textbbox((0, 0), text, font=font)
    width = (bbox[2] - bbox[0]) + 40
    height = (bbox[3] - bbox[1]) + 40

    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.text((20, 20), text, font=font, fill=COLOR_TITLE, stroke_width=4, stroke_fill=COLOR_ACCENT)

    img.save(os.path.join(ASSETS_DIR, "badges", "headers", filename))
    print(f"Generated {filename}")

def generate_all():
    print("=" * 50)
    print("Generating Quest Assets")
    print("=" * 50)

    # Load data from JSON
    quests_data = load_quests_data()
    if not quests_data:
        print("No quests data found!")
        return

    os.makedirs(os.path.join(ASSETS_DIR, "badges", "headers"), exist_ok=True)

    # Generate category headers and quest cards
    for cat in quests_data.get("categories", []):
        print(f"Processing Category: {cat['title']}")
        generate_header(cat["title"], cat["header_file"])
        for proj in cat["projects"]:
            # Add category to project data for saving
            proj["category"] = cat["id"]
            draw_quest_card(proj, proj["file"])

    # Generate other headers
    generate_header("TRAINER LEAGUE CARD", "header_trainer_card.png")
    generate_header("TRAINER INFO", "header_trainer_info.png")

    print("=" * 50)
    print("Done!")
    print("=" * 50)

if __name__ == "__main__":
    generate_all()