#!/usr/bin/env python3
"""
Simple script to replace author name and email throughout the project
Usage: python replace_names.py
"""

import os
import re
from pathlib import Path

# Define replacements
REPLACEMENTS = {
    # Old name → New name
    "Kapil": "Kapil",
    "KAPIL": "KAPIL",
    "kapil": "kapil",
    "Kapil Garg": "Kapil",
    "KAPIL GARG": "KAPIL",

    # Old email → New email
    "kapil.garggkota@gmail.com": "ky8050989@gmail.com",
    "kapilgargkota@gmail.com": "ky8050989@gmail.com",
    "kapil@": "kapil@",  # Generic catch
    "kapil_": "kapil_",
}

# File types to process
FILE_EXTENSIONS = ['.py', '.md', '.txt', '.js', '.json']

def replace_in_file(filepath):
    """Replace text in a single file"""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        original_content = content

        # Apply replacements
        for old, new in REPLACEMENTS.items():
            content = content.replace(old, new)

        # Write back if changes were made
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Updated: {filepath}")
            return True
        return False

    except Exception as e:
        print(f"⚠️ Error processing {filepath}: {e}")
        return False

def main():
    """Main function"""
    print("=" * 70)
    print("REPLACING AUTHOR NAME AND EMAIL")
    print("=" * 70)
    print()
    print("OLD → NEW:")
    print(f"  Kapil → Kapil")
    print(f"  kapil.garggkota@gmail.com → ky8050989@gmail.com")
    print()

    # Get current directory
    current_dir = Path('.')

    # Find and process all relevant files
    updated_count = 0
    total_count = 0

    for ext in FILE_EXTENSIONS:
        for filepath in current_dir.glob(f'**/*{ext}'):
            # Skip node_modules and virtual envs
            if 'node_modules' in str(filepath) or 'venv' in str(filepath):
                continue

            total_count += 1
            if replace_in_file(filepath):
                updated_count += 1

    print()
    print("=" * 70)
    print(f"SUMMARY: {updated_count}/{total_count} files updated")
    print("=" * 70)

    if updated_count == 0:
        print("\n✅ No personal information found in project files.")
        print("   Project uses generic author references.")
    else:
        print(f"\n✅ Successfully replaced {updated_count} files")

if __name__ == '__main__':
    main()
