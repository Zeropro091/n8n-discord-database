#!/usr/bin/env python3
"""
Discord Database - Working CLI (HTTP API Version)
"""

import os
import sys
import json
from dotenv import load_dotenv

# Use HTTP version instead of async
from discord_db_http import DiscordDatabaseSync

load_dotenv()


def add_entry(location, data, source=None, priority=None, category=None, tags=None):
    """Add a new entry"""
    print(f"[INFO] Adding entry to database...")

    token = os.getenv('DISCORD_BOT_TOKEN')
    channel_id = os.getenv('DISCORD_CHANNEL_ID')

    if not token or not channel_id:
        print("[ERROR] Missing DISCORD_BOT_TOKEN or DISCORD_CHANNEL_ID in .env file")
        sys.exit(1)

    # Build metadata
    metadata = {}
    if source:
        metadata['source'] = source
    if priority:
        metadata['priority'] = priority
    if category:
        metadata['category'] = category
    if tags:
        metadata['tags'] = [tag.strip() for tag in tags.split(',')]

    # Add entry
    db = DiscordDatabaseSync(token, int(channel_id))
    result = db.add_entry(location, data, metadata if metadata else None)

    print()
    print("=" * 50)
    print("[SUCCESS] Entry added!")
    print("=" * 50)
    print(f"Location: {location}")
    print(f"Data: {data}")
    print(f"Total entries: {result['entry_count']}")
    print(f"Entry ID: {result['entry']['id']}")
    print("=" * 50)


def list_entries(limit=10):
    """List all entries"""
    print("[INFO] Fetching entries...")

    token = os.getenv('DISCORD_BOT_TOKEN')
    channel_id = os.getenv('DISCORD_CHANNEL_ID')

    db = DiscordDatabaseSync(token, int(channel_id))
    entries = db.get_all_entries()

    if not entries:
        print("[INFO] No entries found")
        return

    if limit:
        entries = entries[-limit:]

    print()
    print("=" * 100)
    print(f"Database Entries (showing {len(entries)} of {len(entries)} total)")
    print("=" * 100)

    for entry in entries:
        time_str = entry['timestamp'][:19].replace('T', ' ')
        metadata = entry.get('metadata', {})

        print(f"\n[{entry['id'][-8:]}] {entry['location']}")
        print(f"Data: {entry['data']}")
        print(f"Time: {time_str}")
        if metadata:
            print(f"Metadata: {json.dumps(metadata, indent=2)}")

    print()
    print("=" * 100)


def export_entries(output_file=None):
    """Export entries to JSON"""
    print("[INFO] Exporting data...")

    token = os.getenv('DISCORD_BOT_TOKEN')
    channel_id = os.getenv('DISCORD_CHANNEL_ID')

    db = DiscordDatabaseSync(token, int(channel_id))
    entries = db.export_data()

    if output_file:
        with open(output_file, 'w') as f:
            json.dump(entries, f, indent=2)
        print(f"[SUCCESS] Exported {len(entries)} entries to {output_file}")
    else:
        print(json.dumps(entries, indent=2))


def interactive_mode():
    """Interactive mode"""
    print("\n" + "=" * 60)
    print("Discord Database - Interactive Mode")
    print("=" * 60)
    print("Press Ctrl+C to exit\n")

    token = os.getenv('DISCORD_BOT_TOKEN')
    channel_id = os.getenv('DISCORD_CHANNEL_ID')
    db = DiscordDatabaseSync(token, int(channel_id))

    entry_count = 0

    try:
        while True:
            print("\n" + "-" * 60)

            location = input("\nLocation: ").strip()
            if not location:
                continue

            data = input("Data: ").strip()
            if not data:
                continue

            source = input("Source (optional, press Enter to skip): ").strip() or None
            priority = input("Priority (optional, press Enter to skip): ").strip() or None
            tags = input("Tags (optional, press Enter to skip): ").strip() or None

            metadata = {}
            if source:
                metadata['source'] = source
            if priority:
                metadata['priority'] = priority
            if tags:
                metadata['tags'] = [tag.strip() for tag in tags.split(',')]

            result = db.add_entry(location, data, metadata if metadata else None)
            entry_count += 1

            print(f"\n[SUCCESS] Entry added! (Entry #{entry_count})")
            print(f"[INFO] Total entries in database: {result['entry_count']}")

    except KeyboardInterrupt:
        print(f"\n\n[INFO] Session summary: Added {entry_count} entries")
        print("[SUCCESS] Goodbye!")


def main():
    """Main CLI"""
    if len(sys.argv) < 2:
        print("Discord Database CLI")
        print("\nUsage:")
        print("  python cli_working.py add <location> <data> [options]")
        print("  python cli_working.py list [--limit N]")
        print("  python cli_working.py export [--output file]")
        print("  python cli_working.py interactive")
        print("\nExamples:")
        print("  python cli_working.py add 'Server A' 'CPU: 45%' --source monitoring")
        print("  python cli_working.py list")
        print("  python cli_working.py interactive")
        sys.exit(1)

    command = sys.argv[1]

    if command == 'add':
        if len(sys.argv) < 4:
            print("[ERROR] add requires location and data")
            print("Usage: python cli_working.py add <location> <data> [options]")
            sys.exit(1)

        location = sys.argv[2]
        data = sys.argv[3]

        # Parse optional arguments
        source = None
        priority = None
        category = None
        tags = None

        i = 4
        while i < len(sys.argv):
            if sys.argv[i] == '--source' and i + 1 < len(sys.argv):
                source = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == '--priority' and i + 1 < len(sys.argv):
                priority = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == '--category' and i + 1 < len(sys.argv):
                category = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == '--tags' and i + 1 < len(sys.argv):
                tags = sys.argv[i + 1]
                i += 2
            else:
                i += 1

        add_entry(location, data, source, priority, category, tags)

    elif command == 'list':
        limit = 10

        i = 2
        while i < len(sys.argv):
            if sys.argv[i] == '--limit' and i + 1 < len(sys.argv):
                limit = int(sys.argv[i + 1])
                i += 2
            else:
                i += 1

        list_entries(limit)

    elif command == 'export':
        output = None

        i = 2
        while i < len(sys.argv):
            if sys.argv[i] == '--output' and i + 1 < len(sys.argv):
                output = sys.argv[i + 1]
                i += 2
            else:
                i += 1

        export_entries(output)

    elif command == 'interactive':
        interactive_mode()

    else:
        print(f"[ERROR] Unknown command: {command}")
        sys.exit(1)


if __name__ == '__main__':
    main()
