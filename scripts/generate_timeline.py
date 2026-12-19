#!/usr/bin/env python3
"""
Battle Tower Experience Generator - Banner + Timeline Combined
Reads from data/experience.json and generates HTML for the Battle Tower section.
Each floor's banner image becomes the clickable summary that expands its timeline.
Outputs to README.md by replacing marked section.
"""

import os
import json
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "experience.json")
README_FILE = os.path.join(BASE_DIR, "README.md")

# Timeline event type configurations
EVENT_TYPES = {
    "join": {"color": "#107C10", "label": "JOIN", "icon": "🏁"},
    "project": {"color": "#0078D4", "label": "PROJECT", "icon": "🎯"},
    "promotion": {"color": "#FF8C00", "label": "PROMOTION", "icon": "⬆️"},
    "team_switch": {"color": "#6F35FC", "label": "TEAM SWITCH", "icon": "🔄"},
    "achievement": {"color": "#FFCB05", "label": "ACHIEVEMENT", "icon": "🏆"},
    "departure": {"color": "#E81123", "label": "DEPARTURE", "icon": "🏁"},
}

def load_experience_data():
    """Load experience entries from JSON file."""
    if not os.path.exists(DATA_FILE):
        print(f"Data file not found: {DATA_FILE}")
        return []
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and "entries" in data:
            return data["entries"]
        else:
            print("Unexpected JSON structure")
            return []

def generate_battle_tower_html(entries):
    """Generate complete Battle Tower HTML with banner-as-summary for each floor."""
    html_parts = []

    # Container for all floors
    html_parts.append('<div style="max-width: 900px; margin: 0 auto;">')

    for i, exp in enumerate(entries):
        floor = exp.get("floor", i + 1)
        company = exp.get("company", "Company")
        role = exp.get("role", "Role")
        current_team = exp.get("current_team", "Team TBD")
        location = exp.get("location", "Location TBD")
        banner_file = exp.get("banner_file", f"{company.lower()}_banner.png")
        timeline = exp.get("timeline", [])

        # Sort timeline by date descending (latest first)
        timeline_sorted = sorted(timeline, key=lambda x: x.get("date", ""), reverse=True)

        is_current_floor = (i == 0)
        open_attr = " open" if is_current_floor else ""

        # Banner path
        banner_path = f"./assets/experience/banners/{banner_file}"

        # Floor details with banner as clickable summary
        html_parts.append(f'''  <details{open_attr} style="border: 2px solid #2F354D; border-radius: 16px; background: #1F2335; margin-bottom: 16px; overflow: hidden; transition: all 0.3s ease;">
    <summary style="cursor: pointer; user-select: none; list-style: none; display: block; padding: 0; margin: 0;">
      <img src="{banner_path}" alt="{company} - Floor {floor}" style="width: 100%; height: auto; display: block; border-radius: 14px 14px 0 0; transition: transform 0.2s ease;">
    </summary>
    <div style="padding: 20px 24px; border-left: 3px solid #0078D4; background: #1A1B26; border-radius: 0 0 14px 14px; animation: slideDown 0.3s ease-out;">''')

        # Timeline events
        for j, event in enumerate(timeline_sorted):
            event_type = event.get("type", "join")
            type_config = EVENT_TYPES.get(event_type, EVENT_TYPES["join"])
            date = event.get("date", "TBD")
            title = event.get("title", "Event")
            details = event.get("details", "")
            team = event.get("team", "")
            location_event = event.get("location", "")
            tech_stack = event.get("tech_stack", [])
            impact = event.get("impact", "")
            new_role = event.get("new_role", "")
            next_step = event.get("next_step", "")

            is_last = (j == len(timeline_sorted) - 1)

            html_parts.append(f'''      <!-- Timeline Event: {type_config['label']} -->
      <div style="position: relative; padding-left: 24px; margin-bottom: 20px;">
        <div style="position: absolute; left: -6px; top: 4px; width: 12px; height: 12px; border-radius: 50%; background: {type_config['color']}; border: 2px solid #1F2335; box-shadow: 0 0 0 2px {type_config['color']};"></div>
        <div style="position: absolute; left: 0; top: 18px; bottom: {0 if is_last else '0'}; width: 2px; background: #2F354D;"></div>
        <div style="background: #1F2335; border: 1px solid #2F354D; border-radius: 8px; padding: 12px 16px; transition: transform 0.2s ease, box-shadow 0.2s ease;" onmouseover="this.style.transform='translateX(4px)'; this.style.boxShadow='0 4px 12px rgba(0,120,212,0.15)'" onmouseout="this.style.transform='translateX(0)'; this.style.boxShadow='none'">
          <div style="display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap; margin-bottom: 8px;">
            <span style="font-family: 'PokemonGb-RAeo', monospace; font-size: 11px; color: #00BCF2;">{date}</span>
            <span style="background: {type_config['color']}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 10px; font-family: 'PokemonGb-RAeo', monospace; text-transform: uppercase;">{type_config['label']}</span>
            <span style="font-family: 'Pokemon Solid', sans-serif; font-size: 14px; color: #FFCB05; text-shadow: 1px 1px 0 #3C5AA6;">{title}</span>
          </div>
          <p style="margin: 0 0 8px 0; color: #A9B1D6; font-size: 13px; line-height: 1.5;">{details}</p>''')

            # Meta info (team, location, tech stack, impact)
            meta_parts = []
            if team:
                meta_parts.append(f"<span>🏢 {team}</span>")
            if location_event:
                meta_parts.append(f"<span>📍 {location_event}</span>")
            if tech_stack:
                meta_parts.append(f"<span>⚙️ {', '.join(tech_stack)}</span>")
            if impact:
                meta_parts.append(f"<span>📈 {impact}</span>")
            if new_role:
                meta_parts.append(f"<span>⬆️ {new_role}</span>")
            if next_step:
                meta_parts.append(f"<span>➡️ {next_step}</span>")

            if meta_parts:
                html_parts.append(f'''          <div style="display: flex; gap: 12px; flex-wrap: wrap; font-size: 11px; color: #8892B0; font-family: 'PokemonGb-RAeo', monospace;">
            {''.join(meta_parts)}
          </div>''')

            html_parts.append("        </div>")
            html_parts.append("      </div>")

        # Placeholder for future events
        if not timeline_sorted:
            html_parts.append('''      <div style="text-align: center; padding: 16px; color: #565F89; font-family: 'PokemonGb-RAeo', monospace; font-size: 11px; border-top: 1px dashed #2F354D; margin-top: 8px;">
        Timeline events will appear here...
      </div>''')

        html_parts.append("    </div>")
        html_parts.append("  </details>")

    html_parts.append('</div>')

    # Add CSS for animations
    html_parts.append('''
<style>
@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
details[open] summary img {
  transform: scale(1.005);
}
details summary::-webkit-details-marker {
  display: none;
}
details summary {
  outline: none;
}
</style>''')

    return "\n".join(html_parts)

def update_readme(battle_tower_html):
    """Update README.md by replacing the Battle Tower section."""
    if not os.path.exists(README_FILE):
        print(f"README not found: {README_FILE}")
        return False

    with open(README_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    # Find and replace the Battle Tower section (between markers)
    start_marker = "<!-- BATTLE_TOWER_START -->"
    end_marker = "<!-- BATTLE_TOWER_END -->"

    new_section = f"{start_marker}\n{battle_tower_html}\n{end_marker}"

    if start_marker in content and end_marker in content:
        # Replace existing
        pattern = re.compile(re.escape(start_marker) + r".*?" + re.escape(end_marker), re.DOTALL)
        content = pattern.sub(new_section, content)
        print("Replaced existing Battle Tower section")
    else:
        print("Markers not found in README. Please add <!-- BATTLE_TOWER_START --> and <!-- BATTLE_TOWER_END --> markers.")
        return False

    with open(README_FILE, "w", encoding="utf-8") as f:
        f.write(content)

    print("README.md updated with Battle Tower section")
    return True

def generate_all():
    print("=" * 50)
    print("Generating Battle Tower (Banners + Timelines)")
    print("=" * 50)

    entries = load_experience_data()
    if not entries:
        print("No experience data found!")
        return

    battle_tower_html = generate_battle_tower_html(entries)

    # Save to a separate file for reference
    out_file = os.path.join(BASE_DIR, "assets", "experience", "battle_tower.html")
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(battle_tower_html)
    print(f"Saved Battle Tower HTML to {out_file}")

    # Update README
    update_readme(battle_tower_html)

    print("=" * 50)
    print("Done!")
    print("=" * 50)

if __name__ == "__main__":
    generate_all()