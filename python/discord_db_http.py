"""
Discord Database - HTTP API Version
Uses Discord HTTP API instead of websocket connection
"""

import json
import os
import time
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()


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
        return cls(
            id=str(int(time.time() * 1000)),
            location=location,
            data=data,
            timestamp=datetime.now().isoformat(),
            metadata=metadata or {}
        )


class DiscordDatabaseHTTP:
    """Discord database using HTTP API (no websocket needed)"""

    def __init__(self, token: str, channel_id: int):
        """
        Initialize Discord database

        Args:
            token: Discord bot token
            channel_id: Channel ID for storing messages
        """
        self.token = token
        self.channel_id = channel_id
        self.base_url = "https://discord.com/api/v10"
        self.headers = {
            'Authorization': f'Bot {token}',
            'Content-Type': 'application/json'
        }

    def get_latest_message(self) -> Optional[Dict]:
        """Fetch the latest message from the channel"""
        url = f"{self.base_url}/channels/{self.channel_id}/messages?limit=1"
        response = requests.get(url, headers=self.headers)

        if response.status_code != 200:
            return None

        messages = response.json()
        return messages[0] if messages else None

    def parse_embed_data(self, message: Dict) -> List[DatabaseEntry]:
        """
        Parse existing data from a Discord message embed

        Args:
            message: Discord message dict

        Returns:
            List of DatabaseEntry objects
        """
        if not message or 'embeds' not in message or not message['embeds']:
            return []

        embed = message['embeds'][0]

        # Find the _data field that contains the full state
        if 'fields' in embed:
            for field in embed['fields']:
                if field['name'] == '_data':
                    try:
                        data = json.loads(field['value'])
                        return [DatabaseEntry.from_dict(entry) for entry in data]
                    except (json.JSONDecodeError, KeyError, TypeError) as e:
                        print(f"Warning: Failed to parse existing data: {e}")
                        return []

        return []

    def create_embed(self, entries: List[DatabaseEntry]) -> Dict:
        """
        Create a Discord embed from database entries

        Args:
            entries: List of DatabaseEntry objects

        Returns:
            Discord embed dict
        """
        # Get latest entry
        latest = entries[-1] if entries else None

        # Build embed
        embed = {
            "title": f"📊 Database Entries ({len(entries)})",
            "color": 523547,  # Green
            "timestamp": datetime.now().isoformat(),
            "fields": []
        }

        if latest:
            # Latest entry field
            latest_time = datetime.fromisoformat(latest.timestamp).strftime("%Y-%m-%d %H:%M:%S")
            embed['fields'].append({
                "name": "Latest Entry",
                "value": f"**Location**: {latest.location}\n**Data**: {latest.data}\n**Time**: {latest_time}",
                "inline": False
            })

        # Recent history (last 5 entries, reversed)
        if entries:
            recent = entries[-5:][::-1]
            history = "\n".join([
                f"• {entry.location}: {entry.data}"
                for entry in recent
            ])
            embed['fields'].append({
                "name": "Recent History",
                "value": history,
                "inline": False
            })

        # Store full data in hidden field
        embed['fields'].append({
            "name": "_data",
            "value": json.dumps([entry.to_dict() for entry in entries]),
            "inline": False
        })

        # Footer
        embed['footer'] = {
            "text": f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Total: {len(entries)} entries"
        }

        return embed

    def add_entry(self, location: str, data: str, metadata: Dict = None) -> Dict:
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
        message = self.get_latest_message()
        existing_data = self.parse_embed_data(message) if message else []

        # Merge: existing + new
        all_entries = existing_data + [new_entry]

        # Limit to 20 entries to avoid Discord's 1024 character field limit
        if len(all_entries) > 20:
            all_entries = all_entries[-20:]

        # Delete old message if exists
        if message:
            delete_url = f"{self.base_url}/channels/{self.channel_id}/messages/{message['id']}"
            delete_response = requests.delete(delete_url, headers=self.headers)
            # Small delay to avoid rate limits
            import time
            time.sleep(0.5)

        # Send new message with embed
        url = f"{self.base_url}/channels/{self.channel_id}/messages"
        embed = self.create_embed(all_entries)
        response = requests.post(url, headers=self.headers, json={'embeds': [embed]})

        if response.status_code == 429:
            # Rate limited - wait and retry
            import time
            retry_after = response.json().get('retry_after', 1)
            print(f"[WARN] Rate limited. Waiting {retry_after}s...")
            time.sleep(retry_after)
            response = requests.post(url, headers=self.headers, json={'embeds': [embed]})

        if response.status_code != 200:
            raise Exception(f"Failed to send message: {response.status_code} - {response.text}")

        new_message = response.json()

        return {
            "success": True,
            "entry_count": len(all_entries),
            "entry": new_entry.to_dict(),
            "message_id": new_message['id']
        }

    def get_all_entries(self) -> List[Dict]:
        """
        Retrieve all entries from the database

        Returns:
            List of entry dicts
        """
        message = self.get_latest_message()
        entries = self.parse_embed_data(message) if message else []
        return [entry.to_dict() for entry in entries]

    def clear_database(self) -> bool:
        """
        Clear all entries by deleting the latest message

        Returns:
            True if successful
        """
        message = self.get_latest_message()
        if message:
            delete_url = f"{self.base_url}/channels/{self.channel_id}/messages/{message['id']}"
            response = requests.delete(delete_url, headers=self.headers)
            return response.status_code == 204
        return False

    def export_data(self) -> List[Dict]:
        """
        Export all data as JSON

        Returns:
            List of entry dicts
        """
        return self.get_all_entries()


# Wrapper for backward compatibility
class DiscordDatabaseSync:
    """Synchronous wrapper (same interface as HTTP version)"""

    def __init__(self, token: str, channel_id: int):
        self.db = DiscordDatabaseHTTP(token, channel_id)

    def add_entry(self, location: str, data: str, metadata: Dict = None) -> Dict:
        return self.db.add_entry(location, data, metadata)

    def get_all_entries(self) -> List[Dict]:
        return self.db.get_all_entries()

    def clear_database(self) -> bool:
        return self.db.clear_database()

    def export_data(self) -> List[Dict]:
        return self.db.export_data()
