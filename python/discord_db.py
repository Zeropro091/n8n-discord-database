"""
Discord Database - Core Module
Manages data storage in Discord messages with stacking behavior
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import discord
from discord.ext import commands


@dataclass
class DatabaseEntry:
    """Represents a single database entry"""
    id: str
    location: str
    data: str
    timestamp: str
    metadata: Dict

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'DatabaseEntry':
        return cls(**data)

    @classmethod
    def create(cls, location: str, data: str, metadata: Dict = None) -> 'DatabaseEntry':
        """Create a new entry with auto-generated ID and timestamp"""
        import time
        return cls(
            id=str(int(time.time() * 1000)),
            location=location,
            data=data,
            timestamp=datetime.now().isoformat(),
            metadata=metadata or {}
        )


class DiscordDatabase:
    """Manages Discord-based data storage with message stacking"""

    def __init__(self, token: str, channel_id: int):
        """
        Initialize Discord database

        Args:
            token: Discord bot token
            channel_id: Channel ID for storing messages
        """
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True

        self.client = discord.Client(intents=intents)
        self.token = token
        self.channel_id = channel_id
        self._ready = False

        # Setup event handlers
        @self.client.event
        async def on_ready():
            self._ready = True

    async def __aenter__(self):
        """Async context manager entry"""
        import asyncio
        await self.client.login(self.token)
        await self.client.connect()
        # Wait for ready
        while not self._ready:
            await asyncio.sleep(0.1)
        return self

    async def __aexit__(self, *args):
        """Async context manager exit"""
        await self.client.close()

    async def get_channel(self):
        """Get the database channel"""
        return self.client.get_channel(self.channel_id)

    async def get_latest_message(self):
        """Fetch the latest message from the channel"""
        channel = await self.get_channel()
        if not channel:
            raise ValueError(f"Channel {self.channel_id} not found")

        async for message in channel.history(limit=1):
            return message
        return None

    def parse_embed_data(self, message) -> List[DatabaseEntry]:
        """
        Parse existing data from a Discord message embed

        Args:
            message: Discord message object

        Returns:
            List of DatabaseEntry objects
        """
        if not message or not message.embeds:
            return []

        embed = message.embeds[0]

        # Find the _data field that contains the full state
        for field in embed.fields:
            if field.name == '_data':
                try:
                    data = json.loads(field.value)
                    return [DatabaseEntry.from_dict(entry) for entry in data]
                except (json.JSONDecodeError, KeyError, TypeError) as e:
                    print(f"Warning: Failed to parse existing data: {e}")
                    return []

        return []

    def create_embed(self, entries: List[DatabaseEntry]) -> discord.Embed:
        """
        Create a Discord embed from database entries

        Args:
            entries: List of DatabaseEntry objects

        Returns:
            discord.Embed object
        """
        # Get latest entry
        latest = entries[-1] if entries else None

        # Create embed
        embed = discord.Embed(
            title=f"📊 Database Entries ({len(entries)})",
            color=0x00ff99,  # Green
            timestamp=datetime.now().isoformat()
        )

        if latest:
            # Latest entry field
            latest_time = datetime.fromisoformat(latest.timestamp).strftime("%Y-%m-%d %H:%M:%S")
            embed.add_field(
                name="Latest Entry",
                value=f"**Location**: {latest.location}\n**Data**: {latest.data}\n**Time**: {latest_time}",
                inline=False
            )

        # Recent history (last 5 entries, reversed)
        if entries:
            recent = entries[-5:][::-1]
            history = "\n".join([
                f"• {entry.location}: {entry.data}"
                for entry in recent
            ])
            embed.add_field(
                name="Recent History",
                value=history,
                inline=False
            )

        # Store full data in hidden field
        embed.add_field(
            name="_data",
            value=json.dumps([entry.to_dict() for entry in entries]),
            inline=False
        )

        # Footer
        embed.set_footer(
            text=f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Total: {len(entries)} entries"
        )

        return embed

    async def add_entry(self, location: str, data: str, metadata: Dict = None) -> Dict:
        """
        Add a new entry to the database

        Args:
            location: Location identifier
            data: Data content
            metadata: Optional metadata dict

        Returns:
            Dict with success status and entry info
        """
        # Create new entry
        new_entry = DatabaseEntry.create(location, data, metadata)

        # Get existing data
        message = await self.get_latest_message()
        existing_data = self.parse_embed_data(message) if message else []

        # Merge: existing + new
        all_entries = existing_data + [new_entry]

        # Delete old message if exists
        if message:
            await message.delete()

        # Send new message with embed
        channel = await self.get_channel()
        embed = self.create_embed(all_entries)
        new_message = await channel.send(embed=embed)

        return {
            "success": True,
            "entry_count": len(all_entries),
            "entry": new_entry.to_dict(),
            "message_id": new_message.id
        }

    async def get_all_entries(self) -> List[DatabaseEntry]:
        """
        Retrieve all entries from the database

        Returns:
            List of DatabaseEntry objects
        """
        message = await self.get_latest_message()
        return self.parse_embed_data(message) if message else []

    async def clear_database(self) -> bool:
        """
        Clear all entries by deleting the latest message

        Returns:
            True if successful
        """
        message = await self.get_latest_message()
        if message:
            await message.delete()
            return True
        return False

    async def export_data(self) -> List[Dict]:
        """
        Export all data as JSON

        Returns:
            List of entry dicts
        """
        entries = await self.get_all_entries()
        return [entry.to_dict() for entry in entries]


class DiscordDatabaseSync:
    """Synchronous wrapper for DiscordDatabase"""

    def __init__(self, token: str, channel_id: int):
        """
        Initialize sync wrapper

        Args:
            token: Discord bot token
            channel_id: Channel ID for storing messages
        """
        self.token = token
        self.channel_id = channel_id

    def add_entry(self, location: str, data: str, metadata: Dict = None) -> Dict:
        """Synchronous add_entry"""
        import asyncio

        async def _add():
            async with DiscordDatabase(self.token, self.channel_id) as db:
                return await db.add_entry(location, data, metadata)

        return asyncio.run(_add())

    def get_all_entries(self) -> List[Dict]:
        """Synchronous get_all_entries"""
        import asyncio

        async def _get():
            async with DiscordDatabase(self.token, self.channel_id) as db:
                entries = await db.get_all_entries()
                return [entry.to_dict() for entry in entries]

        return asyncio.run(_get())

    def clear_database(self) -> bool:
        """Synchronous clear_database"""
        import asyncio

        async def _clear():
            async with DiscordDatabase(self.token, self.channel_id) as db:
                return await db.clear_database()

        return asyncio.run(_clear())

    def export_data(self) -> List[Dict]:
        """Synchronous export_data"""
        import asyncio

        async def _export():
            async with DiscordDatabase(self.token, self.channel_id) as db:
                return await db.export_data()

        return asyncio.run(_export())
