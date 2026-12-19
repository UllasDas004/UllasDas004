#!/usr/bin/env python3
"""
All-in-One Battle Tower Experience Generator
Runs all generators in correct order: header -> banners -> timeline
"""

import subprocess
import sys
import os

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_SCRIPTS_DIR = os.path.join(SCRIPTS_DIR, "..", "assets", "scripts")
ROOT_DIR = os.path.dirname(SCRIPTS_DIR)

# Use ASCII-only symbols for Windows console compatibility
OK = "[OK]"
FAIL = "[FAIL]"
WARN = "[WARN]"
ERR = "[ERR]"

def run_script(script_path, description):
    """Run a Python script and return success status."""
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print(f"Running: {os.path.basename(script_path)}")
    print(f"{'='*60}")

    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            cwd=ROOT_DIR
        )
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        if result.returncode != 0:
            print(f"{FAIL} {os.path.basename(script_path)} exited with code {result.returncode}")
            return False
        print(f"{OK} {description}")
        return True
    except Exception as e:
        print(f"{ERR} running {os.path.basename(script_path)}: {e}")
        return False


def main():
    print("=" * 60)
    print("BATTLE TOWER - ALL-IN-ONE GENERATOR")
    print("=" * 60)
    print("This runs all generators in order:")
    print("  1. Header -> 2. Banners -> 3. Timeline")
    print("=" * 60)

    steps = [
        (os.path.join(ASSETS_SCRIPTS_DIR, "generate_battle_tower_header.py"), "Generate Battle Tower Header"),
        (os.path.join(ASSETS_SCRIPTS_DIR, "generate_banners.py"), "Generate Company Banners"),
        (os.path.join(SCRIPTS_DIR, "generate_timeline.py"), "Generate Timeline in README"),
    ]

    all_success = True
    for script_path, desc in steps:
        if not run_script(script_path, desc):
            all_success = False
            print(f"\n{WARN} Stopping due to failure in {os.path.basename(script_path)}")
            break

    print("\n" + "=" * 60)
    if all_success:
        print(f"{OK} ALL GENERATORS COMPLETED SUCCESSFULLY!")
        print("Check README.md for updated Battle Tower section.")
    else:
        print(f"{FAIL} SOME GENERATORS FAILED - Check output above")
    print("=" * 60)

    return 0 if all_success else 1


if __name__ == "__main__":
    sys.exit(main())