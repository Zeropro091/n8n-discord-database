#!/usr/bin/env python3
"""
Quick test - import first 3 users
"""

import os
import re
import time
from dotenv import load_dotenv
from discord_db_http import DiscordDatabaseSync

load_dotenv()

# Read the RTF file
rtf_file = r"C:\Users\JayamAirways\Desktop\users.csv.rtf"
with open(rtf_file, 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

# Extract CSV lines
lines = content.split('\\par')
csv_lines = []
for line in lines:
    clean_line = re.sub(r'\\[a-z]+\d*', '', line).strip()
    if clean_line and not clean_line.startswith('id,'):
        csv_lines.append(clean_line)

print(f"Found {len(csv_lines)} users")
print("\nFirst 3 users:")
print("=" * 60)

# Initialize database
token = os.getenv('DISCORD_BOT_TOKEN')
channel_id = os.getenv('DISCORD_CHANNEL_ID')
db = DiscordDatabaseSync(token, int(channel_id))

# Import first 3 users
for i, line in enumerate(csv_lines[:3], 1):
    parts = line.split(',')
    if len(parts) >= 6:
        user_id = parts[0].strip()
        name = parts[1].strip()
        email = parts[2].strip()
        country = parts[3].strip()
        signup_date = parts[4].strip()
        status = parts[5].strip()

        location = f"User #{user_id} - {name}"
        data = f"Email: {email}\nCountry: {country}\nSignup: {signup_date}\nStatus: {status}"

        metadata = {
            'source': 'csv-import',
            'category': 'user-database',
            'tags': ['user', country, status],
            'user_id': user_id,
            'email': email
        }

        result = db.add_entry(location, data, metadata)
        print(f"\n[{i}] [OK] {name}")
        print(f"    Total entries: {result['entry_count']}")

        time.sleep(1)

print("\n" + "=" * 60)
print("Test complete! Check your Discord channel.")
print(f"\nTo import all {len(csv_lines)} users, run: python import_csv.py")
