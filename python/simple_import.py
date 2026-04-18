#!/usr/bin/env python3
"""
Import users from CSV with better parsing
"""

import os
import re
import time
from dotenv import load_dotenv
from discord_db_http import DiscordDatabaseSync

load_dotenv()

print("Reading CSV file...")
rtf_file = r"C:\Users\JayamAirways\Desktop\users.csv.rtf"

with open(rtf_file, 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

# Extract lines that look like user data
lines = content.split('\\par')
users = []

for line in lines:
    # Remove RTF formatting
    clean_line = re.sub(r'\\[a-z]+\d*', '', line).strip()

    # Skip header and empty lines
    if not clean_line or clean_line.startswith('id,'):
        continue

    # Parse CSV line (handle quoted strings)
    parts = [p.strip() for p in clean_line.split(',')]

    if len(parts) >= 6:
        users.append({
            'id': parts[0],
            'name': parts[1],
            'email': parts[2],
            'country': parts[3],
            'signup_date': parts[4],
            'status': parts[5]
        })

print(f"Found {len(users)} users\n")

# Initialize database
token = os.getenv('DISCORD_BOT_TOKEN')
channel_id = os.getenv('DISCORD_CHANNEL_ID')
db = DiscordDatabaseSync(token, int(channel_id))

# Import first 5 users as test
print("Importing first 5 users as test...")
print("=" * 60)

for i, user in enumerate(users[:5], 1):
    location = f"User #{user['id']} - {user['name']}"
    data = (f"Email: {user['email']}\n"
           f"Country: {user['country']}\n"
           f"Signup: {user['signup_date']}\n"
           f"Status: {user['status']}")

    metadata = {
        'source': 'csv-import',
        'category': 'user-database',
        'tags': ['user', user['country'], user['status']],
        'user_id': user['id'],
        'email': user['email']
    }

    try:
        result = db.add_entry(location, data, metadata)
        print(f"[{i}/5] OK - {user['name']} | Total: {result['entry_count']}")
        time.sleep(1)
    except Exception as e:
        print(f"[{i}/5] ERROR - {user['name']}: {e}")

print("=" * 60)
print(f"\nTest complete!")
print(f"To import all {len(users)} users, edit this script and change users[:5] to users[:]")
