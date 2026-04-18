#!/usr/bin/env python3
"""
Example scripts for using the Discord Database
"""

import time
import random
from discord_db import DiscordDatabaseSync
import os
from dotenv import load_dotenv

load_dotenv()


def example_simple_entry():
    """Example: Add a simple entry"""
    print("Example 1: Simple Entry")

    db = DiscordDatabaseSync(
        os.getenv('DISCORD_BOT_TOKEN'),
        int(os.getenv('DISCORD_CHANNEL_ID'))
    )

    result = db.add_entry(
        location="Server A",
        data="Temperature: 72°F, Humidity: 45%"
    )

    print(f"✓ Added entry! Total entries: {result['entry_count']}")


def example_with_metadata():
    """Example: Add entry with full metadata"""
    print("\nExample 2: Entry with Metadata")

    db = DiscordDatabaseSync(
        os.getenv('DISCORD_BOT_TOKEN'),
        int(os.getenv('DISCORD_CHANNEL_ID'))
    )

    result = db.add_entry(
        location="API Gateway",
        data="Response time: 125ms, Throughput: 1000 req/s",
        metadata={
            "source": "monitoring",
            "priority": "normal",
            "category": "performance",
            "tags": ["api", "performance", "metrics"]
        }
    )

    print(f"✓ Added entry with metadata! Total: {result['entry_count']}")


def example_list_entries():
    """Example: List all entries"""
    print("\nExample 3: List All Entries")

    db = DiscordDatabaseSync(
        os.getenv('DISCORD_BOT_TOKEN'),
        int(os.getenv('DISCORD_CHANNEL_ID'))
    )

    entries = db.get_all_entries()

    print(f"\nTotal entries: {len(entries)}")
    for entry in entries[-5:]:  # Show last 5
        print(f"  • {entry['location']}: {entry['data']}")


def example_monitoring_simulation():
    """Example: Simulate server monitoring"""
    print("\nExample 4: Monitoring Simulation")

    db = DiscordDatabaseSync(
        os.getenv('DISCORD_BOT_TOKEN'),
        int(os.getenv('DISCORD_CHANNEL_ID'))
    )

    # Simulate 5 monitoring updates
    for i in range(5):
        cpu = random.randint(20, 90)
        memory = random.randint(30, 80)

        result = db.add_entry(
            location="Server A",
            data=f"CPU: {cpu}%, Memory: {memory}%",
            metadata={
                "source": "monitoring-script",
                "priority": "high" if cpu > 80 else "normal",
                "category": "performance",
                "tags": ["server", "metrics", "automated"]
            }
        )

        print(f"  Update {i+1}/5: CPU {cpu}%, Memory {memory}%")
        time.sleep(1)  # Wait 1 second between updates

    print(f"\n✓ Simulation complete! Total entries: {result['entry_count']}")


def example_alert_system():
    """Example: Simulate alert system"""
    print("\nExample 5: Alert System")

    db = DiscordDatabaseSync(
        os.getenv('DISCORD_BOT_TOKEN'),
        int(os.getenv('DISCORD_CHANNEL_ID'))
    )

    # Simulate different alert types
    alerts = [
        {
            "location": "Database",
            "data": "Connection pool exhausted: 98% used",
            "priority": "critical",
            "tags": ["database", "alert", "critical"]
        },
        {
            "location": "API Gateway",
            "data": "High error rate: 15% (5min avg)",
            "priority": "high",
            "tags": ["api", "alert", "errors"]
        },
        {
            "location": "Server B",
            "data": "Disk space low: 5% remaining",
            "priority": "critical",
            "tags": ["server", "disk", "critical"]
        }
    ]

    for alert in alerts:
        result = db.add_entry(
            location=alert['location'],
            data=alert['data'],
            metadata={
                "source": "alerting-system",
                "priority": alert['priority'],
                "category": "alert",
                "tags": alert['tags']
            }
        )

        print(f"  ✓ Alert sent: {alert['location']} - {alert['data']}")
        time.sleep(0.5)

    print(f"\n✓ All alerts sent! Total entries: {result['entry_count']}")


def example_export_data():
    """Example: Export all data to JSON"""
    print("\nExample 6: Export Data")

    db = DiscordDatabaseSync(
        os.getenv('DISCORD_BOT_TOKEN'),
        int(os.getenv('DISCORD_CHANNEL_ID'))
    )

    # Export all entries
    entries = db.export_data()

    # Save to file
    import json
    with open('database_export.json', 'w') as f:
        json.dump(entries, f, indent=2)

    print(f"✓ Exported {len(entries)} entries to database_export.json")


def example_clear_database():
    """Example: Clear all entries"""
    print("\nExample 7: Clear Database")

    confirm = input("⚠️  This will delete all entries! Type 'yes' to confirm: ")

    if confirm.lower() != 'yes':
        print("Cancelled")
        return

    db = DiscordDatabaseSync(
        os.getenv('DISCORD_BOT_TOKEN'),
        int(os.getenv('DISCORD_CHANNEL_ID'))
    )

    result = db.clear_database()

    if result:
        print("✓ Database cleared!")
    else:
        print("Database was already empty")


def main():
    """Run all examples"""
    print("=" * 60)
    print("Discord Database - Example Scripts")
    print("=" * 60)

    try:
        # Run examples
        example_simple_entry()
        example_with_metadata()
        example_list_entries()
        # example_monitoring_simulation()  # Uncomment to run
        # example_alert_system()  # Uncomment to run
        # example_export_data()  # Uncomment to run
        # example_clear_database()  # Uncomment to run

        print("\n" + "=" * 60)
        print("Examples completed!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you have:")
        print("  1. Created a .env file with DISCORD_BOT_TOKEN and DISCORD_CHANNEL_ID")
        print("  2. Invited the bot to your server")
        print("  3. Granted the bot proper permissions")


if __name__ == '__main__':
    main()
