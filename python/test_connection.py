#!/usr/bin/env python3
import os
import sys
from dotenv import load_dotenv

# Load environment
load_dotenv()

print("=" * 60)
print("Discord Database - Connection Test")
print("=" * 60)

# Check configuration
token = os.getenv('DISCORD_BOT_TOKEN')
channel_id = os.getenv('DISCORD_CHANNEL_ID')

print(f"\n1. Configuration Check:")
print(f"   Token found: {'OK' if token else 'MISSING'}")
if token:
    print(f"   Token (first 20 chars): {token[:20]}...")
print(f"   Channel ID: {channel_id}")

if not token or not channel_id:
    print("\n[ERROR] Missing configuration!")
    print("  Please check your .env file")
    sys.exit(1)

print("\n2. Testing Discord connection...")
print("   This may take 10-20 seconds...")

try:
    from discord_db import DiscordDatabaseSync

    db = DiscordDatabaseSync(token, int(channel_id))
    print("   [OK] Discord client created")

    print("\n3. Adding test entry...")
    result = db.add_entry(
        "Test Server",
        "CPU: 45%, Memory: 62%, Disk: 78%",
        {
            "source": "connection-test",
            "priority": "normal",
            "tags": ["test", "monitoring"]
        }
    )

    print(f"   [OK] Entry added successfully!")
    print(f"   Total entries in database: {result['entry_count']}")
    print(f"   Entry ID: {result['entry']['id']}")
    print(f"   Message ID: {result['message_id']}")

    print("\n" + "=" * 60)
    print("[SUCCESS] Check your Discord channel!")
    print("=" * 60)

except Exception as e:
    print(f"\n[ERROR] {e}")
    print("\nTroubleshooting:")
    print("  1. Make sure bot token is correct")
    print("  2. Make sure bot has permissions:")
    print("     - Send Messages")
    print("     - Manage Messages")
    print("     - Read Messages/View Channels")
    print("  3. Make sure channel ID is correct")
    print("  4. Make sure bot is in the correct server")
    import traceback
    traceback.print_exc()
    sys.exit(1)
