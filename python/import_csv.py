#!/usr/bin/env python3
"""
Import CSV data into Discord Database
"""

import os
import re
import time
from dotenv import load_dotenv
from discord_db_http import DiscordDatabaseSync

load_dotenv()


def extract_csv_from_rtf(rtf_file_path):
    """Extract CSV data from RTF file"""
    with open(rtf_file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # Extract lines that look like CSV data (lines with commas)
    lines = content.split('\\par')
    csv_lines = []

    for line in lines:
        # Remove RTF formatting
        clean_line = re.sub(r'\\[a-z]+\d*', '', line)
        clean_line = clean_line.strip()

        # Skip header and empty lines
        if clean_line and not clean_line.startswith('id,'):
            csv_lines.append(clean_line)

    return csv_lines


def parse_csv_line(line):
    """Parse a CSV line and return dict"""
    parts = line.split(',')

    if len(parts) >= 6:
        return {
            'id': parts[0].strip(),
            'name': parts[1].strip(),
            'email': parts[2].strip(),
            'country': parts[3].strip(),
            'signup_date': parts[4].strip(),
            'status': parts[5].strip()
        }
    return None


def import_users(csv_file_path):
    """Import users from CSV file to Discord database"""

    print("=" * 60)
    print("Discord Database - CSV Import")
    print("=" * 60)

    # Extract CSV data
    print(f"\n[INFO] Reading file: {csv_file_path}")
    csv_lines = extract_csv_from_rtf(csv_file_path)

    print(f"[INFO] Found {len(csv_lines)} users to import")

    # Initialize database
    token = os.getenv('DISCORD_BOT_TOKEN')
    channel_id = os.getenv('DISCORD_CHANNEL_ID')
    db = DiscordDatabaseSync(token, int(channel_id))

    # Import each user
    success_count = 0
    error_count = 0

    print("\n[INFO] Starting import...")
    print("-" * 60)

    for i, line in enumerate(csv_lines, 1):
        try:
            user_data = parse_csv_line(line)

            if not user_data:
                print(f"[SKIP] Line {i}: Invalid data format")
                error_count += 1
                continue

            # Create entry description
            location = f"User #{user_data['id']} - {user_data['name']}"
            data = (f"Email: {user_data['email']}\n"
                   f"Country: {user_data['country']}\n"
                   f"Signup: {user_data['signup_date']}\n"
                   f"Status: {user_data['status']}")

            metadata = {
                'source': 'csv-import',
                'category': 'user-database',
                'tags': ['user', user_data['country'], user_data['status']],
                'user_id': user_data['id'],
                'email': user_data['email']
            }

            # Add to database
            result = db.add_entry(location, data, metadata)

            success_count += 1
            print(f"[{i:2d}/{len(csv_lines)}] ✓ {user_data['name']} - Total entries: {result['entry_count']}")

            # Small delay to avoid rate limits
            time.sleep(1)

        except Exception as e:
            error_count += 1
            print(f"[ERROR] Line {i}: {e}")

    print("-" * 60)
    print(f"\n[SUCCESS] Import complete!")
    print(f"  Imported: {success_count} users")
    print(f"  Errors: {error_count}")
    print(f"  Total entries in database: {db.get_all_entries() | len([])}")
    print("=" * 60)


def main():
    csv_file = r"C:\Users\JayamAirways\Desktop\users.csv.rtf"

    if not os.path.exists(csv_file):
        print(f"[ERROR] File not found: {csv_file}")
        print("\nPlease check the file path:")
        print("  - Is the file on your Desktop?")
        print("  - Is it named 'users.csv.rtf'?")
        return

    import_users(csv_file)


if __name__ == '__main__':
    main()
