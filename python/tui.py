#!/usr/bin/env python3
"""
Discord Database - Text User Interface (TUI)
Beautiful terminal interface for managing your Discord database
"""

import os
import sys
import json
from typing import List, Dict, Optional
from datetime import datetime
from dotenv import load_dotenv

from textual.app import App, ComposeResult
from textual.widgets import (
    Header, Footer, Static, Input, Button, Select,
    DataTable, Label, TextArea, OptionList
)
from textual.containers import Horizontal, Vertical, Container, ScrollableContainer
from textual.reactive import reactive
from textual import events
from rich.text import Text

from discord_db import DiscordDatabaseSync

# Load environment variables
load_dotenv()


class DiscordDatabaseTUI(App):
    """Discord Database TUI Application"""

    CSS = """
    Screen {
        background: #1a1a2e;
    }

    Header {
        background: #16213e;
        text-style: bold;
        padding: 1 2;
    }

    Footer {
        background: #16213e;
    }

    #main-container {
        layout: horizontal;
    }

    #left-panel {
        width: 40%;
        padding: 1;
    }

    #right-panel {
        width: 60%;
        padding: 1;
    }

    #input-section {
        height: 50%;
        border: solid #0f3460;
        padding: 1;
    }

    #entries-section {
        height: 50%;
        border: solid #0f3460;
        padding: 1;
    }

    Label {
        text-style: bold;
        color: #e94560;
        padding: 0 1;
    }

    Input {
        margin: 1 0;
        border: solid #0f3460;
    }

    TextArea {
        margin: 1 0;
        border: solid #0f3460;
        height: 5;
    }

    Button {
        margin: 1 0;
        width: 100%;
        background: #0f3460;
    }

    Button:hover {
        background: #e94560;
    }

    DataTable {
        border: solid #0f3460;
    }

    DataTable > DataTableCursor {
        background: #0f3460;
    }

    #status-bar {
        height: 3;
        background: #0f3460;
        padding: 0 1;
        text-style: bold;
    }

    #template-buttons {
        height: 7;
    }

    .success {
        color: #00ff00;
        text-style: bold;
    }

    .error {
        color: #ff0000;
        text-style: bold;
    }

    .info {
        color: #00ffff;
    }
    """

    TITLE = "📊 Discord Database TUI"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.token = os.getenv('DISCORD_BOT_TOKEN')
        self.channel_id = os.getenv('DISCORD_CHANNEL_ID')

        if not self.token or not self.channel_id:
            print("Error: Missing DISCORD_BOT_TOKEN or DISCORD_CHANNEL_ID in .env file")
            sys.exit(1)

        self.channel_id = int(self.channel_id)
        self.db = DiscordDatabaseSync(self.token, self.channel_id)
        self.entries = []
        self.load_entries()

    def compose(self) -> ComposeResult:
        """Compose the UI"""

        yield Header()
        yield Footer()

        with Container(id="main-container"):
            # Left panel - Input form
            with Vertical(id="left-panel"):
                with Container(id="input-section"):
                    yield Label("📝 Add New Entry")
                    yield Label("Location:", classes="info")
                    yield Input(placeholder="e.g., Server A", id="location-input")
                    yield Label("Data:", classes="info")
                    yield TextArea(id="data-input", placeholder="e.g., CPU: 45%, Memory: 62%")
                    yield Label("Source (optional):")
                    yield Input(placeholder="e.g., monitoring", id="source-input")
                    yield Label("Priority (optional):")
                    yield Select(
                        [
                            ("None", ""),
                            ("Low", "low"),
                            ("Normal", "normal"),
                            ("High", "high"),
                            ("Critical", "critical")
                        ],
                        id="priority-select",
                        value=""
                    )
                    yield Label("Tags (comma-separated):")
                    yield Input(placeholder="e.g., performance, monitoring", id="tags-input")

                with Container(id="template-buttons"):
                    yield Label("⚡ Quick Templates:")
                    with Horizontal():
                        yield Button("🖥️ Server", id="btn-server", variant="primary")
                        yield Button("🚨 Alert", id="btn-alert", variant="error")
                    with Horizontal():
                        yield Button("📈 Performance", id="btn-performance")
                        yield Button("💾 Backup", id="btn-backup")

                yield Button("📤 Submit Entry", id="btn-submit", variant="primary")
                yield Button("🔄 Refresh", id="btn-refresh")
                yield Button("🗑️ Clear All", id="btn-clear", variant="error")

            # Right panel - Entries display
            with Vertical(id="right-panel"):
                with Container(id="entries-section"):
                    yield Label("📋 Database Entries")
                    yield DataTable(id="entries-table")

                yield Static("", id="status-bar")

    def on_mount(self) -> None:
        """Initialize the table when app starts"""
        table = self.query_one("#entries-table", DataTable)
        table.add_column("ID", width=8)
        table.add_column("Location", width=15)
        table.add_column("Data", width=30)
        table.add_column("Time", width=16)
        table.add_column("Priority", width=10)
        self.refresh_table()

    def load_entries(self):
        """Load entries from Discord"""
        try:
            self.entries = self.db.get_all_entries()
        except Exception as e:
            self.show_status(f"Error loading entries: {e}", "error")

    def refresh_table(self):
        """Refresh the entries table"""
        self.load_entries()

        table = self.query_one("#entries-table", DataTable)
        table.clear()

        # Show last 20 entries, reversed
        for entry in self.entries[-20:][::-1]:
            time_str = datetime.fromisoformat(entry['timestamp']).strftime("%Y-%m-%d %H:%M")
            priority = entry.get('metadata', {}).get('priority', '—')

            table.add_row(
                entry['id'][-8:],
                entry['location'],
                entry['data'][:30] + "..." if len(entry['data']) > 30 else entry['data'],
                time_str,
                priority
            )

        self.show_status(f"Loaded {len(self.entries)} entries", "info")

    def show_status(self, message: str, style: str = "info"):
        """Show status message"""
        status_bar = self.query_one("#status-bar", Static)
        status_text = Text()
        status_text.append(message, style)
        status_bar.update(status_text)

    def apply_template(self, template_name: str):
        """Apply a template to the input fields"""

        templates = {
            "server": {
                "location": "Server A",
                "data": "CPU: 45%, Memory: 62%, Disk: 78%",
                "source": "monitoring",
                "priority": "normal",
                "tags": "server, metrics, health"
            },
            "alert": {
                "location": "System",
                "data": "High CPU usage detected: 95%",
                "source": "alerting",
                "priority": "critical",
                "tags": "alert, critical, cpu"
            },
            "performance": {
                "location": "API Gateway",
                "data": "Response time: 125ms, Throughput: 1000 req/s",
                "source": "monitoring",
                "priority": "normal",
                "tags": "api, performance, metrics"
            },
            "backup": {
                "location": "Database",
                "data": "Daily backup completed: 2.3GB in 45s",
                "source": "backup-service",
                "priority": "normal",
                "tags": "backup, database, success"
            }
        }

        if template_name not in templates:
            return

        template = templates[template_name]

        self.query_one("#location-input", Input).value = template['location']
        self.query_one("#data-input", TextArea).load_text(template['data'])
        self.query_one("#source-input", Input).value = template['source']
        self.query_one("#priority-select", Select).value = template['priority']
        self.query_one("#tags-input", Input).value = template['tags']

        self.show_status(f"Applied {template_name} template", "info")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses"""

        if event.button.id == "btn-submit":
            self.submit_entry()
        elif event.button.id == "btn-refresh":
            self.refresh_table()
        elif event.button.id == "btn-clear":
            self.clear_database()
        elif event.button.id == "btn-server":
            self.apply_template("server")
        elif event.button.id == "btn-alert":
            self.apply_template("alert")
        elif event.button.id == "btn-performance":
            self.apply_template("performance")
        elif event.button.id == "btn-backup":
            self.apply_template("backup")

    def submit_entry(self):
        """Submit a new entry"""

        # Get input values
        location = self.query_one("#location-input", Input).value.strip()
        data = self.query_one("#data-input", TextArea).text.strip()
        source = self.query_one("#source-input", Input).value.strip()
        priority = self.query_one("#priority-select", Select).value
        tags = self.query_one("#tags-input", Input).value.strip()

        # Validate
        if not location or not data:
            self.show_status("Error: Location and Data are required!", "error")
            return

        # Build metadata
        metadata = {}
        if source:
            metadata['source'] = source
        if priority:
            metadata['priority'] = priority
        if tags:
            metadata['tags'] = [tag.strip() for tag in tags.split(',')]

        # Submit
        try:
            self.show_status("Submitting entry...", "info")

            result = self.db.add_entry(location, data, metadata if metadata else None)

            # Clear inputs
            self.query_one("#location-input", Input).value = ""
            self.query_one("#data-input", TextArea).load_text("")
            self.query_one("#source-input", Input).value = ""
            self.query_one("#priority-select", Select).value = ""
            self.query_one("#tags-input", Input).value = ""

            # Refresh table
            self.refresh_table()

            self.show_status(f"✓ Entry added! Total: {result['entry_count']}", "success")

        except Exception as e:
            self.show_status(f"Error: {e}", "error")

    def clear_database(self):
        """Clear all entries (with confirmation)"""

        # Simple confirmation by requiring button press
        # In a real app, you'd want a proper confirmation dialog
        self.show_status("Press Clear All again to confirm...", "error")


def main():
    """Main entry point"""
    app = DiscordDatabaseTUI()
    app.run()


if __name__ == '__main__':
    main()
