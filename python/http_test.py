import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

token = os.getenv('DISCORD_BOT_TOKEN')
channel_id = os.getenv('DISCORD_CHANNEL_ID')

print("=" * 60)
print("Discord API Direct Test")
print("=" * 60)

print(f"\nToken: {token[:20]}...")
print(f"Channel: {channel_id}")

# Test 1: Get bot info
print("\n[Test 1] Getting bot user info...")
headers = {
    'Authorization': f'Bot {token}',
    'Content-Type': 'application/json'
}

try:
    response = requests.get('https://discord.com/api/v10/users/@me', headers=headers, timeout=10)
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        user = response.json()
        print(f"[OK] Bot username: {user.get('username')}")
        print(f"      Bot ID: {user.get('id')}")
    else:
        print(f"[ERROR] {response.text}")
        exit(1)
except Exception as e:
    print(f"[ERROR] {e}")
    exit(1)

# Test 2: Get guilds
print("\n[Test 2] Getting bot guilds...")
try:
    response = requests.get('https://discord.com/api/v10/users/@me/guilds', headers=headers, timeout=10)
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        guilds = response.json()
        print(f"[OK] Bot is in {len(guilds)} guild(s):")
        for guild in guilds[:5]:
            print(f"      - {guild.get('name')} (ID: {guild.get('id')})")
    else:
        print(f"[ERROR] {response.text}")
except Exception as e:
    print(f"[ERROR] {e}")

# Test 3: Get channel info
print(f"\n[Test 3] Getting channel {channel_id}...")
try:
    response = requests.get(f'https://discord.com/api/v10/channels/{channel_id}', headers=headers, timeout=10)
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        channel = response.json()
        print(f"[OK] Channel name: {channel.get('name')}")
        print(f"      Channel type: {channel.get('type')}")
        print(f"      Guild ID: {channel.get('guild_id')}")
    else:
        print(f"[ERROR] {response.text}")
        if response.status_code == 403:
            print("       Bot doesn't have access to this channel!")
        elif response.status_code == 404:
            print("       Channel not found!")
except Exception as e:
    print(f"[ERROR] {e}")

# Test 4: Send a test message
print(f"\n[Test 4] Sending test message...")
embed = {
    "title": "Test Message",
    "description": "This is a test from Python!",
    "color": 523547,
    "fields": [
        {
            "name": "Test",
            "value": "Connection successful!"
        }
    ]
}

try:
    response = requests.post(
        f'https://discord.com/api/v10/channels/{channel_id}/messages',
        headers=headers,
        json={'embeds': [embed]},
        timeout=10
    )
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        message = response.json()
        print(f"[OK] Message sent successfully!")
        print(f"      Message ID: {message.get('id')}")
        print("\n" + "=" * 60)
        print("[SUCCESS] Check your Discord channel!")
        print("=" * 60)
    else:
        print(f"[ERROR] {response.text}")
except Exception as e:
    print(f"[ERROR] {e}")
