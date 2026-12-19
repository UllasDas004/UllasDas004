#!/usr/bin/env python3
"""
Company Banner Generator for Battle Tower
Generates ~800x200 banners for each company floor.
Supports custom pokéballs, custom images, flexible layouts, and color schemes.
Supports color_preset in logo/banner config for easy theming.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import json
import requests
from io import BytesIO

# We only need requests/BytesIO for PokeAPI sprite downloading

# ─── Paths ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # assets/
REPO_ROOT = os.path.dirname(BASE_DIR)  # repo root
FONTS_DIR = os.path.join(BASE_DIR, "fonts")
BANNERS_DIR = os.path.join(BASE_DIR, "experience", "banners")
POKEBALL_CACHE_DIR = os.path.join(BASE_DIR, "experience", "pokeball_cache")

os.makedirs(BANNERS_DIR, exist_ok=True)
os.makedirs(POKEBALL_CACHE_DIR, exist_ok=True)

# ─── Fonts ──────────────────────────────────────────────────────────────
POKEMON_SOLID = os.path.join(FONTS_DIR, "Pokemon Solid.ttf")
POKEMON_GB = os.path.join(FONTS_DIR, "PokemonGb-RAeo.ttf")

# ─── Colors ─────────────────────────────────────────────────────────────
POKE_YELLOW = "#FFCB05"
POKE_BLUE = "#3C5AA6"
POKE_RED = "#CC0000"
WHITE = "#FFFFFF"
BLACK = "#000000"
TRANSPARENT = "#00000000"
DARK_BG = "#1A1B26"
PANEL_BG = "#1F2335"
BORDER_COLOR = "#2F354D"

# ─── Color Preset Resolution ────────────────────────────────────────────

def load_color_presets():
    """Load color presets from experience.json"""
    DATA_FILE = os.path.join(BASE_DIR, "..", "data", "experience.json")
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
        return data.get("_meta", {}).get("color_presets", {}).get("presets", {})


def resolve_color_preset(config, presets):
    """Resolve color_preset in config to actual hex values"""
    if not config or "color_preset" not in config:
        return config

    preset_name = config["color_preset"]
    if preset_name not in presets:
        print(f"Warning: Unknown color preset '{preset_name}', using config values")
        return config

    preset = presets[preset_name]
    # Create new config with preset values, overriding with any explicit values
    resolved = config.copy()
    resolved["primary_color"] = config.get("primary_color", preset["primary"])
    resolved["accent_color"] = config.get("accent_color", preset["accent"])
    # secondary_colors only needed for windows_tile fallback, use primary if not in preset
    if "secondary_colors" not in config:
        # Try to get from preset, otherwise generate from primary
        if "secondary" in preset:
            resolved["secondary_colors"] = preset["secondary"]
        else:
            # Generate 3 variants from primary for Windows tile fallback
            resolved["secondary_colors"] = [preset["primary"]] * 3
    # For banner, also resolve pokeball from preset if not explicitly set
    if "pokeball" not in config:
        resolved["pokeball"] = preset.get("pokeball", "master_ball")
    return resolved


# ─── Company Logo ───────────────────────────────────────────────────────────
# Uses custom_image from config (path relative to repo root)
# Falls back to generated Windows tile style

# ─── Pokéball Sprite URLs (from PokeAPI) ────────────────────────────────
POKEBALL_SPRITES = {
    "master_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/master-ball.png",
    "ultra_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/ultra-ball.png",
    "great_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/great-ball.png",
    "poke_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/poke-ball.png",
    "quick_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/quick-ball.png",
    "timer_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/timer-ball.png",
    "dusk_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/dusk-ball.png",
    "premier_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/premier-ball.png",
    "luxury_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/luxury-ball.png",
    "heal_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/heal-ball.png",
    "net_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/net-ball.png",
    "nest_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/nest-ball.png",
    "dive_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/dive-ball.png",
    "repeat_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/repeat-ball.png",
    "cherish_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/cherish-ball.png",
    "beast_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/beast-ball.png",
    "dream_ball": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/items/dream-ball.png",
}

# ─── Helper Functions ───────────────────────────────────────────────────

def load_font(path, size, fallback=True):
    try:
        return ImageFont.truetype(path, size)
    except Exception as e:
        print(f"Font load failed ({path}): {e}")
        if fallback:
            return ImageFont.load_default()
        return None


def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    """Draw rounded rectangle."""
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def draw_windows_tile(draw, x, y, size, color, secondary_colors, gap=2):
    """Draw a Windows 4-square tile with custom colors."""
    half = size // 2
    colors = [color] + secondary_colors[:3]
    draw.rectangle([x, y, x + half - gap, y + half - gap], fill=colors[0])
    draw.rectangle([x + half + gap, y, x + size, y + half - gap], fill=colors[1] if len(colors) > 1 else color)
    draw.rectangle([x, y + half + gap, x + half - gap, y + size], fill=colors[2] if len(colors) > 2 else color)
    draw.rectangle([x + half + gap, y + half + gap, x + size, y + size], fill=colors[3] if len(colors) > 3 else color)


def load_pokeball_sprite(pokeball_name, size=48):
    """Load pokéball sprite from cache or download from PokeAPI."""
    cache_path = os.path.join(POKEBALL_CACHE_DIR, f"{pokeball_name}_{size}.png")

    if os.path.exists(cache_path):
        try:
            return Image.open(cache_path).convert("RGBA")
        except Exception as e:
            print(f"Failed to load cached pokéball: {e}")

    # Download from PokeAPI
    url = POKEBALL_SPRITES.get(pokeball_name.lower())
    if not url:
        print(f"Unknown pokéball: {pokeball_name}")
        return None

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        img = Image.open(BytesIO(response.content)).convert("RGBA")
        # Resize to target size
        img = img.resize((size, size), Image.Resampling.LANCZOS)
        # Save to cache
        img.save(cache_path)
        print(f"Downloaded and cached {pokeball_name} sprite")
        return img
    except Exception as e:
        print(f"Failed to download pokéball {pokeball_name}: {e}")
        return None


def draw_fallback_pokeball(draw, center_x, center_y, radius, ball_type="master_ball"):
    """Draw a fallback pokéball if sprite not available."""
    if ball_type == "master_ball":
        # Classic Master Ball: red top, black middle, white bottom
        draw.ellipse([center_x - radius, center_y - radius, center_x + radius, center_y + radius], fill=POKE_RED, outline=WHITE, width=2)
        draw.line([center_x - radius, center_y, center_x + radius, center_y], fill=BLACK, width=4)
        draw.ellipse([center_x - radius + 2, center_y + 2, center_x + radius - 2, center_y + radius - 2], fill=WHITE)
        draw.ellipse([center_x - 4, center_y - radius + 2, center_x + 4, center_y - 2], fill=WHITE)
    elif ball_type == "ultra_ball":
        # Ultra Ball: black top, yellow middle, white bottom
        draw.ellipse([center_x - radius, center_y - radius, center_x + radius, center_y + radius], fill=BLACK, outline=WHITE, width=2)
        draw.line([center_x - radius, center_y, center_x + radius, center_y], fill=POKE_YELLOW, width=4)
        draw.ellipse([center_x - radius + 2, center_y + 2, center_x + radius - 2, center_y + radius - 2], fill=WHITE)
    elif ball_type == "great_ball":
        # Great Ball: blue top, red middle, white bottom
        draw.ellipse([center_x - radius, center_y - radius, center_x + radius, center_y + radius], fill=POKE_BLUE, outline=WHITE, width=2)
        draw.line([center_x - radius, center_y, center_x + radius, center_y], fill=POKE_RED, width=4)
        draw.ellipse([center_x - radius + 2, center_y + 2, center_x + radius - 2, center_y + radius - 2], fill=WHITE)
    else:
        # Standard Poké Ball: red top, black middle, white bottom
        draw.ellipse([center_x - radius, center_y - radius, center_x + radius, center_y + radius], fill=POKE_RED, outline=WHITE, width=2)
        draw.line([center_x - radius, center_y, center_x + radius, center_y], fill=BLACK, width=4)
        draw.ellipse([center_x - radius + 2, center_y + 2, center_x + radius - 2, center_y + radius - 2], fill=WHITE)


def generate_banner_from_config(data, output_name, presets=None):
    """
    Generate banner from config.
    data = {
        "floor": 1,
        "company": "Microsoft",
        "role": "Software Engineering Intern",
        "location": "Hyderabad, India",
        "current_team": "Azure AI Platform",
        "logo": {...},
        "banner": {...}
    }
    """
    # Resolve color presets for both logo and banner configs
    if presets:
        logo_config = resolve_color_preset(data.get("logo", {}), presets)
        banner_config = resolve_color_preset(data.get("banner", {}), presets)
    else:
        logo_config = data.get("logo", {})
        banner_config = data.get("banner", {})

    width = 800
    height = 200
    img = Image.new('RGBA', (width, height), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # ─── Style Config ───────────────────────────────────────────────────
    style = banner_config.get("style", "modern")
    primary_color = banner_config.get("primary_color", "#0078D4")
    accent_color = banner_config.get("accent_color", "#00BCF2")
    show_pokeball = banner_config.get("show_pokeball", True)
    pokeball_type = banner_config.get("pokeball", "master_ball")
    layout = banner_config.get("layout", "side_by_side")
    background = banner_config.get("background", "gradient")

    # ─── Background ─────────────────────────────────────────────────────
    panel_margin = 12
    panel_rect = [panel_margin, panel_margin, width - panel_margin, height - panel_margin]

    if background == "gradient":
        # Create gradient background
        gradient = Image.new('RGBA', (width - panel_margin * 2, height - panel_margin * 2), TRANSPARENT)
        g_draw = ImageDraw.Draw(gradient)
        for y in range(height - panel_margin * 2):
            ratio = y / (height - panel_margin * 2)
            r1, g1, b1 = int(PANEL_BG[1:3], 16), int(PANEL_BG[3:5], 16), int(PANEL_BG[5:7], 16)
            r2, g2, b2 = int(primary_color[1:3], 16), int(primary_color[3:5], 16), int(primary_color[5:7], 16)
            r = int(r1 + (r2 - r1) * ratio * 0.3)
            g = int(g1 + (g2 - g1) * ratio * 0.3)
            b = int(b1 + (b2 - b1) * ratio * 0.3)
            color = (r, g, b, 255)
            g_draw.line([(0, y), (width - panel_margin * 2, y)], fill=color)
        img.paste(gradient, (panel_margin, panel_margin), gradient)
    elif background == "solid":
        draw_rounded_rect(draw, panel_rect, 16, fill=PANEL_BG, outline=BORDER_COLOR, width=2)
    else:
        draw_rounded_rect(draw, panel_rect, 16, fill=PANEL_BG, outline=BORDER_COLOR, width=2)

    # Accent bar (left)
    draw_rounded_rect(draw, [panel_margin + 4, panel_margin + 4, panel_margin + 10, height - panel_margin - 4], 3, fill=primary_color)

# ─── Layout: Side by Side (Logo Left, Info Right) ───────────────────
    if layout == "side_by_side":
        logo_size = 150  # Increased from 120 for better visibility
        logo_x = panel_margin + 30
        logo_y = (height - logo_size) // 2

        # Logo area - priority: custom_image > fetched logo > generated styles
        logo_img = None

        # 1. Try custom_image from config (user-provided logo)
        if logo_config.get("custom_image"):
            custom_path = os.path.join(REPO_ROOT, logo_config["custom_image"])
            if os.path.exists(custom_path):
                logo_img = Image.open(custom_path).convert("RGBA")

        # 2. Try fetched logo from APIs (Clearbit, Simple Icons, Google Favicon)
        if not logo_img:
            logo_img = fetch_company_logo(data["company"], logo_config)

        if logo_img:
            # Resize to fit logo_size maintaining aspect ratio
            logo_img.thumbnail((logo_size, logo_size), Image.Resampling.LANCZOS)
            # Center the logo in the logo area
            lx = logo_x + (logo_size - logo_img.width) // 2
            ly = logo_y + (logo_size - logo_img.height) // 2
            img.paste(logo_img, (lx, ly), logo_img)
        else:
            # Fallback to generated styles
            logo_style = logo_config.get("style", "windows_tile")
            if logo_style == "windows_tile":
                primary = logo_config.get("primary_color", primary_color)
                secondary = logo_config.get("secondary_colors", ["#107C10", "#FF8C00", "#E81123"])
                draw_windows_tile(draw, logo_x, logo_y, logo_size, primary, secondary, gap=3)

                # Company initial in center of tile
                font_big = load_font(POKEMON_SOLID, 48)
                if font_big:
                    initial = logo_config.get("initial", data["company"][0].upper())
                    dummy = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
                    bbox = dummy.textbbox((0, 0), initial, font=font_big)
                    iw = bbox[2] - bbox[0]
                    ih = bbox[3] - bbox[1]
                    ix = logo_x + (logo_size - iw) // 2
                    iy = logo_y + (logo_size - ih) // 2 - 2
                    draw.text((ix, iy), initial, font=font_big, fill=WHITE, stroke_width=3, stroke_fill=POKE_BLUE)

            elif logo_style == "initial":
                primary = logo_config.get("primary_color", primary_color)
                draw_rounded_rect(draw, [logo_x, logo_y, logo_x + logo_size, logo_y + logo_size], 12, fill=primary)
                font_big = load_font(POKEMON_SOLID, 48)
                if font_big:
                    initial = logo_config.get("initial", data["company"][0].upper())
                    dummy = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
                    bbox = dummy.textbbox((0, 0), initial, font=font_big)
                    iw = bbox[2] - bbox[0]
                    ih = bbox[3] - bbox[1]
                    ix = logo_x + (logo_size - iw) // 2
                    iy = logo_y + (logo_size - ih) // 2 - 2
                    draw.text((ix, iy), initial, font=font_big, fill=WHITE, stroke_width=3, stroke_fill=POKE_BLUE)

        # ─── Right: Info Panel ────────────────────────────────────────────
        info_x = logo_x + logo_size + 40  # Increased gap for larger logo
        info_y = logo_y

        # Floor badge
        floor_font = load_font(POKEMON_GB, 14)
        if floor_font:
            floor_text = f"FLOOR {data['floor']}"
            draw.text((info_x, info_y), floor_text, font=floor_font, fill=accent_color, stroke_width=1, stroke_fill=POKE_BLUE)

        # Company name
        name_font = load_font(POKEMON_SOLID, 32)
        if name_font:
            draw.text((info_x, info_y + 25), data["company"], font=name_font, fill=WHITE, stroke_width=2, stroke_fill=POKE_BLUE)

        # Current role
        role_font = load_font(POKEMON_GB, 16)
        if role_font:
            draw.text((info_x, info_y + 68), data["role"], font=role_font, fill=accent_color)

        # Current team + location
        meta_font = load_font(POKEMON_GB, 13)
        if meta_font:
            team_text = data.get("current_team", "Team TBD")
            location_text = data.get("location", "Location TBD")
            meta_text = f"{team_text}  •  {location_text}"
            draw.text((info_x, info_y + 92), meta_text, font=meta_font, fill="#8892B0")

    # ─── Layout: Centered (Logo Centered, Info Below) ───────────────────
    elif layout == "centered":
        logo_size = 100
        logo_x = (width - logo_size) // 2
        logo_y = panel_margin + 20

        logo_style = logo_config.get("style", "windows_tile")
        if logo_style == "windows_tile":
            primary = logo_config.get("primary_color", primary_color)
            secondary = logo_config.get("secondary_colors", ["#107C10", "#FF8C00", "#E81123"])
            draw_windows_tile(draw, logo_x, logo_y, logo_size, primary, secondary, gap=3)

            font_big = load_font(POKEMON_SOLID, 40)
            if font_big:
                initial = logo_config.get("initial", data["company"][0].upper())
                dummy = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
                bbox = dummy.textbbox((0, 0), initial, font=font_big)
                iw = bbox[2] - bbox[0]
                ih = bbox[3] - bbox[1]
                ix = logo_x + (logo_size - iw) // 2
                iy = logo_y + (logo_size - ih) // 2 - 2
                draw.text((ix, iy), initial, font=font_big, fill=WHITE, stroke_width=3, stroke_fill=POKE_BLUE)

        # Info below logo
        info_y = logo_y + logo_size + 15
        info_x = panel_margin + 30

        floor_font = load_font(POKEMON_GB, 14)
        if floor_font:
            floor_text = f"FLOOR {data['floor']}"
            draw.text((info_x, info_y), floor_text, font=floor_font, fill=accent_color, stroke_width=1, stroke_fill=POKE_BLUE)

        name_font = load_font(POKEMON_SOLID, 28)
        if name_font:
            draw.text((info_x, info_y + 22), data["company"], font=name_font, fill=WHITE, stroke_width=2, stroke_fill=POKE_BLUE)

        role_font = load_font(POKEMON_GB, 14)
        if role_font:
            draw.text((info_x, info_y + 55), data["role"], font=role_font, fill=accent_color)

        meta_font = load_font(POKEMON_GB, 12)
        if meta_font:
            team_text = data.get("current_team", "Team TBD")
            location_text = data.get("location", "Location TBD")
            draw.text((info_x, info_y + 75), f"{team_text}  •  {location_text}", font=meta_font, fill="#8892B0")

    # ─── Top-Right: Pokéball ─────────────────────────────────────────────
    if show_pokeball:
        pokeball_size = 48
        ball_x = width - panel_margin - pokeball_size - 4
        ball_y = panel_margin + 12

        pokeball_img = load_pokeball_sprite(pokeball_type, pokeball_size)
        if pokeball_img:
            img.paste(pokeball_img, (ball_x, ball_y), pokeball_img)
        else:
            # Fallback drawn pokéball
            ball_center_x = ball_x + pokeball_size // 2
            ball_center_y = ball_y + pokeball_size // 2
            draw_fallback_pokeball(draw, ball_center_x, ball_center_y, pokeball_size // 2, pokeball_type)

    out_path = os.path.join(BANNERS_DIR, output_name)
    img.save(out_path)
    print(f"Generated banner: {out_path}")


def load_experience_data():
    """Load experience entries from JSON file."""
    DATA_FILE = os.path.join(BASE_DIR, "..", "data", "experience.json")
    if not os.path.exists(DATA_FILE):
        print(f"Data file not found: {DATA_FILE}")
        return [], {}
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
        presets = data.get("_meta", {}).get("color_presets", {}).get("presets", {})
        if isinstance(data, list):
            return data, presets
        elif isinstance(data, dict) and "entries" in data:
            return data["entries"], presets
        else:
            print("Unexpected JSON structure")
            return [], presets


def generate_all():
    print("=" * 50)
    print("Generating Battle Tower Banners")
    print("=" * 50)

    experience_data, presets = load_experience_data()
    if not experience_data:
        print("No experience data found!")
        return

    for exp in experience_data:
        generate_banner_from_config(exp, exp["banner_file"], presets)

    print("=" * 50)
    print("Done!")
    print("=" * 50)


if __name__ == "__main__":
    generate_all()