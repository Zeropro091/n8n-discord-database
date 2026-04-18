#!/usr/bin/env python3
"""
Test script for n8n Discord Database webhook
"""

import requests
import json
import time
from typing import Dict, Any, List

# Configuration
WEBHOOK_URL = "https://your-n8n-instance.com/webhook/discord-db-add"
API_KEY = "your-secret-api-key"  # Optional, if you add authentication

def send_entry(location: str, data: str, metadata: Dict[str, Any] = None) -> Dict:
    """
    Send a single entry to the Discord database

    Args:
        location: Location identifier (e.g., "Server A", "Sensor 1")
        data: The data content to store
        metadata: Optional metadata dict

    Returns:
        Response JSON from webhook
    """
    payload = {
        "location": location,
        "data": data,
        "metadata": metadata or {}
    }

    headers = {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY  # Optional authentication
    }

    try:
        response = requests.post(WEBHOOK_URL, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Error sending entry: {e}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        return None


def send_batch(entries: List[Dict]) -> List[Dict]:
    """
    Send multiple entries in batch with delays

    Args:
        entries: List of entry dicts with 'location', 'data', 'metadata'

    Returns:
        List of response JSONs
    """
    results = []

    for i, entry in enumerate(entries, 1):
        print(f"Sending entry {i}/{len(entries)}...")
        result = send_entry(**entry)
        results.append(result)

        # Small delay to avoid rate limits
        if i < len(entries):
            time.sleep(1)

    return results


def test_single_entry():
    """Test sending a single entry"""
    print("🧪 Testing single entry...")

    result = send_entry(
        location="Server A",
        data="Temperature: 72°F, Humidity: 45%",
        metadata={
            "source": "sensor-1",
            "tags": ["temperature", "humidity", "monitoring"],
            "priority": "normal"
        }
    )

    if result:
        print(f"✅ Success! Entry count: {result.get('entryCount')}")
    else:
        print("❌ Failed!")

    return result


def test_multiple_entries():
    """Test sending multiple entries sequentially"""
    print("\n🧪 Testing multiple entries...")

    entries = [
        {
            "location": "Server A",
            "data": "Temperature: 72°F",
            "metadata": {"source": "sensor-1"}
        },
        {
            "location": "Server B",
            "data": "CPU Usage: 45%",
            "metadata": {"source": "monitoring", "alert": "normal"}
        },
        {
            "location": "Server C",
            "data": "Disk Usage: 82%",
            "metadata": {"source": "monitoring", "alert": "warning"}
        },
        {
            "location": "Database",
            "data": "Connections: 245/500",
            "metadata": {"source": "postgres", "alert": "normal"}
        },
        {
            "location": "API Gateway",
            "data": "Requests/sec: 1250",
            "metadata": {"source": "nginx", "tags": ["performance"]}
        }
    ]

    results = send_batch(entries)

    if results and all(r is not None for r in results):
        final_count = results[-1].get('entryCount')
        print(f"✅ Success! Final entry count: {final_count}")
    else:
        print("❌ Some entries failed!")

    return results


def test_duplicate_detection():
    """Test if duplicate entries are handled"""
    print("\n🧪 Testing duplicate entries...")

    # Send same entry twice
    entry = {
        "location": "Server A",
        "data": "Temperature: 72°F",
        "metadata": {"source": "sensor-1"}
    }

    print("Sending first entry...")
    result1 = send_entry(**entry)
    time.sleep(2)

    print("Sending duplicate entry...")
    result2 = send_entry(**entry)

    if result1 and result2:
        count1 = result1.get('entryCount')
        count2 = result2.get('entryCount')
        print(f"First entry count: {count1}")
        print(f"Second entry count: {count2}")

        if count2 == count1:
            print("✅ Duplicates are being filtered!")
        else:
            print("ℹ️ Duplicates are being added (that's okay too)")


def test_large_data():
    """Test with larger data payload"""
    print("\n🧪 Testing large data payload...")

    large_data = {
        "location": "Main Server",
        "data": "Full system report: CPU 45%, Memory 62%, Disk 78%, Network 1.2 Gbps, Uptime 45 days, Active connections 1234, Queue depth 56",
        "metadata": {
            "source": "monitoring-system",
            "report_type": "full",
            "tags": ["comprehensive", "hourly"],
            "details": {
                "cpu_cores": 16,
                "memory_gb": 64,
                "disk_tb": 2,
                "network_interface": "eth0"
            }
        }
    }

    result = send_entry(**large_data)

    if result:
        print(f"✅ Large data sent successfully! Entry count: {result.get('entryCount')}")
    else:
        print("❌ Failed!")


def interactive_test():
    """Interactive mode for manual testing"""
    print("\n🎮 Interactive test mode")
    print("Type 'quit' to exit\n")

    while True:
        location = input("Location: ").strip()
        if location.lower() == 'quit':
            break

        data = input("Data: ").strip()
        if data.lower() == 'quit':
            break

        print(f"Sending: {location} - {data}")
        result = send_entry(location, data)
        print(f"Result: {result}\n")


def main():
    """Main test runner"""
    print("=" * 60)
    print("n8n Discord Database - Test Suite")
    print("=" * 60)

    # Check configuration
    if WEBHOOK_URL == "https://your-n8n-instance.com/webhook/discord-db-add":
        print("\n⚠️  WARNING: Webhook URL not configured!")
        print("Please edit this script and set WEBHOOK_URL")
        return

    print(f"\nTarget: {WEBHOOK_URL}")
    print(f"API Key: {'Configured' if API_KEY else 'None'}\n")

    # Run tests
    test_single_entry()
    test_multiple_entries()
    test_duplicate_detection()
    test_large_data()

    # Optional: interactive mode
    if input("\nRun interactive mode? (y/n): ").lower() == 'y':
        interactive_test()

    print("\n" + "=" * 60)
    print("Tests completed! Check your Discord channel.")
    print("=" * 60)


if __name__ == "__main__":
    main()
