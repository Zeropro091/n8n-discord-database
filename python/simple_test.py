import os
import sys
from dotenv import load_dotenv

load_dotenv()

token = os.getenv('DISCORD_BOT_TOKEN')
channel_id = os.getenv('DISCORD_CHANNEL_ID')

print("Starting Discord connection test...")
print(f"Token: {token[:20] if token else 'MISSING'}...")
print(f"Channel: {channel_id}")

try:
    import discord
    from discord.ext import commands

    intents = discord.Intents.default()
    intents.message_content = True

    print("\nCreating Discord client...")
    client = discord.Client(intents=intents)

    @client.event
    async def on_ready():
        print(f"Connected as {client.user}")
        print(f"User ID: {client.user.id}")
        print(f"Guilds: {len(client.guilds)}")

        # Try to get channel
        channel = client.get_channel(int(channel_id))
        if channel:
            print(f"Channel found: {channel.name}")
            print(f"Channel type: {channel.type}")
        else:
            print("Channel NOT found!")

        await client.close()

    print("\nConnecting to Discord (this takes 10-20 seconds)...")
    import asyncio

    async def main():
        async with client:
            await client.login(token)

    asyncio.run(main())

except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
