#!/usr/bin/env python3
"""
Battle Tower Experience Generator - Markdown Timeline
Reads from data/experience.json and generates GitHub-flavored Markdown for the Battle Tower section.
Each floor: banner image + markdown timeline entries.
"""

import os
import json
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "experience.json")
README_FILE = os.path.join(BASE_DIR, "README.md")

# Timeline event type configurations (markdown-friendly)
EVENT_TYPES = {
    "join": {"label": "JOIN", "icon": "🏁", "color": "green"},
    "project": {"label": "PROJECT", "icon": "🎯", "color": "blue"},
    "promotion": {"label": "PROMOTION", "icon": "⬆️", "color": "orange"},
    "team_switch": {"label": "TEAM SWITCH", "icon": "🔄", "color": "purple"},
    "achievement": {"label": "ACHIEVEMENT", "icon": "🏆", "color": "gold"},
    "departure": {"label": "DEPARTURE", "icon": "🏁", "color": "red"},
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

def generate_battle_tower_markdown(entries):
    """Generate complete Battle Tower Markdown with banner + timeline for each floor."""
    md_parts = []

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

        # Banner path
        banner_path = f"./assets/experience/banners/{banner_file}"

        # Floor header with banner
        md_parts.append(f"### Floor {floor}: {company}")
        md_parts.append(f"**{role}**  \n{current_team}, {location}")
        md_parts.append("")
        md_parts.append(f"![{company} - Floor {floor}]({banner_path})")
        md_parts.append("")

        # Timeline events as markdown list
        if timeline_sorted:
            md_parts.append("**Timeline**")
            md_parts.append("")

            for event in timeline_sorted:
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

                icon = type_config["icon"]
                label = type_config["label"]

                # Main event line
                md_parts.append(f"- **{icon} {date}** — **{label}**: {title}")

                # Details
                if details:
                    md_parts.append(f"  > {details}")

                # Meta info as sub-bullets
                meta_lines = []
                if team:
                    meta_lines.append(f"🏢 {team}")
                if location_event:
                    meta_lines.append(f"📍 {location_event}")
                if tech_stack:
                    meta_lines.append(f"⚙️ {', '.join(tech_stack)}")
                if impact:
                    meta_lines.append(f"📈 {impact}")
                if new_role:
                    meta_lines.append(f"⬆️ {new_role}")
                if next_step:
                    meta_lines.append(f"➡️ {next_step}")

                for meta in meta_lines:
                    md_parts.append(f"  - {meta}")

                md_parts.append("")  # spacing between events
        else:
            md_parts.append("*No timeline events yet...*")
            md_parts.append("")

        # Separator between floors (except last)
        if i < len(entries) - 1:
            md_parts.append("---")
            md_parts.append("")

    return "\n".join(md_parts)

def update_readme(battle_tower_md):
    """Update README.md by replacing the Battle Tower section."""
    if not os.path.exists(README_FILE):
        print(f"README not found: {README_FILE}")
        return False

    with open(README_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    # Find and replace the Battle Tower section (between markers)
    start_marker = "<!-- BATTLE_TOWER_START -->"
    end_marker = "<!-- BATTLE_TOWER_END -->"

    new_section = f"{start_marker}\n{battle_tower_md}\n{end_marker}"

    if start_marker in content and end_marker in content:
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
    print("Generating Battle Tower (Markdown Timeline)")
    print("=" * 50)

    entries = load_experience_data()
    if not entries:
        print("No experience data found!")
        return

    battle_tower_md = generate_battle_tower_markdown(entries)

    # Update README
    update_readme(battle_tower_md)

    print("=" * 50)
    print("Done!")
    print("=" * 50)

if __name__ == "__main__":
    generate_all()