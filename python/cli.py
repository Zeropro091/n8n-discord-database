#!/usr/bin/env python3
"""
Discord Database - Command Line Interface
Add entries to your Discord database from the terminal
"""

import argparse
import sys
import os
import json
from typing import Dict, Optional
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
from rich import print as rprint

from discord_db import DiscordDatabaseSync

# Initialize rich console
console = Console()

# Load environment variables
load_dotenv()


def get_config():
    """Get configuration from environment variables"""
    token = os.getenv('DISCORD_BOT_TOKEN')
    channel_id = os.getenv('DISCORD_CHANNEL_ID')

    if not token:
        console.print("[red]Error:[/red] DISCORD_BOT_TOKEN not found in environment variables")
        console.print("Create a .env file with:\n  DISCORD_BOT_TOKEN=your_token_here\n  DISCORD_CHANNEL_ID=your_channel_id")
        sys.exit(1)

    if not channel_id:
        console.print("[red]Error:[/red] DISCORD_CHANNEL_ID not found in environment variables")
        console.print("Add to .env file:\n  DISCORD_CHANNEL_ID=1316334422777270356")
        sys.exit(1)

    return token, int(channel_id)


def add_entry(location: str, data: str, source: str = None,
              priority: str = None, category: str = None,
              tags: str = None, metadata_file: str = None):
    """Add a new entry to the database"""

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

    # Load additional metadata from file if provided
    if metadata_file:
        try:
            with open(metadata_file, 'r') as f:
                file_metadata = json.load(f)
                metadata.update(file_metadata)
        except Exception as e:
            console.print(f"[red]Error reading metadata file:[/red] {e}")
            sys.exit(1)

    # Get config
    token, channel_id = get_config()

    # Add entry
    with console.status("[bold green]Adding entry to database...", spinner="dots"):
        db = DiscordDatabaseSync(token, channel_id)
        result = db.add_entry(location, data, metadata if metadata else None)

    # Display result
    console.print()
    console.print(Panel.fit(
        f"[bold green]✓ Success![/bold green]\n\n"
        f"[cyan]Location:[/cyan] {location}\n"
        f"[cyan]Data:[/cyan] {data}\n"
        f"[cyan]Total Entries:[/cyan] {result['entry_count']}",
        title="Entry Added",
        border_style="green"
    ))


def list_entries(limit: int = 10, json_output: bool = False):
    """List all entries in the database"""

    token, channel_id = get_config()

    with console.status("[bold green]Fetching entries...", spinner="dots"):
        db = DiscordDatabaseSync(token, channel_id)
        entries = db.get_all_entries()

    if not entries:
        console.print("[yellow]No entries found in database[/yellow]")
        return

    # Limit entries if specified
    if limit:
        entries = entries[-limit:]

    # JSON output
    if json_output:
        console.print(json.dumps(entries, indent=2))
        return

    # Table output
    table = Table(title=f"Database Entries (showing {len(entries)} of {len(entries)})")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Location", style="green")
    table.add_column("Data", style="yellow")
    table.add_column("Time", style="blue")
    table.add_column("Metadata", style="dim")

    for entry in entries:
        from datetime import datetime
        time_str = datetime.fromisoformat(entry['timestamp']).strftime("%Y-%m-%d %H:%M")
        metadata_str = json.dumps(entry.get('metadata', {})) if entry.get('metadata') else ""

        table.add_row(
            entry['id'][-8:],  # Last 8 chars of ID
            entry['location'],
            entry['data'][:50] + "..." if len(entry['data']) > 50 else entry['data'],
            time_str,
            metadata_str[:30] + "..." if len(metadata_str) > 30 else metadata_str
        )

    console.print(table)
    console.print(f"\n[bold]Total entries:[/bold] {len(entries)}")


def export_entries(output_file: str = None):
    """Export all entries to JSON"""

    token, channel_id = get_config()

    with console.status("[bold green]Exporting data...", spinner="dots"):
        db = DiscordDatabaseSync(token, channel_id)
        entries = db.export_data()

    # Output to file or stdout
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(entries, f, indent=2)
        console.print(f"[green]✓ Exported {len(entries)} entries to {output_file}[/green]")
    else:
        console.print(json.dumps(entries, indent=2))


def clear_database():
    """Clear all entries from the database"""

    token, channel_id = get_config()

    # Confirm
    console.print("[red]⚠️  Warning:[/red] This will delete all entries from the database!")
    confirm = console.input("[bold]Type 'yes' to confirm:[/bold] ")

    if confirm.lower() != 'yes':
        console.print("[yellow]Cancelled[/yellow]")
        return

    with console.status("[bold green]Clearing database...", spinner="dots"):
        db = DiscordDatabaseSync(token, channel_id)
        result = db.clear_database()

    if result:
        console.print("[green]✓ Database cleared[/green]")
    else:
        console.print("[yellow]Database was already empty[/yellow]")


def interactive_mode():
    """Interactive mode for adding entries"""

    console.print("\n[bold cyan]📊 Discord Database - Interactive Mode[/bold cyan]\n")
    console.print("Press Ctrl+C at any time to exit\n")

    token, channel_id = get_config()
    db = DiscordDatabaseSync(token, channel_id)

    entry_count = 0

    try:
        while True:
            console.print("\n[bold]─" * 50)

            # Get input
            location = console.input("\n[bold cyan]Location:[/bold cyan] ").strip()
            if not location:
                continue

            data = console.input("[bold cyan]Data:[/bold cyan] ").strip()
            if not data:
                continue

            # Optional fields
            source = console.input("[dim]Source (optional):[/dim] ").strip() or None
            priority = console.input("[dim]Priority (optional):[/dim] ").strip() or None
            category = console.input("[dim]Category (optional):[/dim] ").strip() or None
            tags = console.input("[dim]Tags (comma-separated, optional):[/dim] ").strip() or None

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
            with console.status("[bold green]Adding entry...", spinner="dots"):
                result = db.add_entry(location, data, metadata if metadata else None)

            entry_count += 1

            console.print(f"\n[green]✓ Entry added! (Entry #{entry_count})[/green]")
            console.print(f"[dim]Total entries in database: {result['entry_count']}[/dim]")

    except KeyboardInterrupt:
        console.print(f"\n\n[bold]Session summary:[/bold] Added {entry_count} entries")
        console.print("[green]Goodbye! 👋[/green]")


def show_templates():
    """Display available entry templates"""

    templates = {
        "server": {
            "location": "Server A",
            "data": "CPU: 45%, Memory: 62%, Disk: 78%",
            "metadata": {"source": "monitoring", "priority": "normal", "category": "performance"}
        },
        "alert": {
            "location": "System",
            "data": "High CPU usage detected: 95%",
            "metadata": {"source": "alerting", "priority": "critical", "category": "alert"}
        },
        "performance": {
            "location": "API Gateway",
            "data": "Response time: 125ms, Throughput: 1000 req/s",
            "metadata": {"source": "monitoring", "priority": "normal", "category": "performance"}
        },
        "backup": {
            "location": "Database",
            "data": "Daily backup completed: 2.3GB in 45s",
            "metadata": {"source": "backup-service", "priority": "normal", "category": "backup"}
        }
    }

    table = Table(title="Available Templates")
    table.add_column("Template", style="cyan")
    table.add_column("Example", style="green")

    for name, template in templates.items():
        example = f"Location: {template['location']}\nData: {template['data']}"
        table.add_row(name, example)

    console.print(table)
    console.print("\n[dim]Usage: cli.py add --template <template_name>[/dim]")


def main():
    """Main CLI entry point"""

    parser = argparse.ArgumentParser(
        description="Discord Database CLI - Add entries from terminal",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Add a simple entry
  python cli.py add "Server A" "CPU: 45%"

  # Add entry with metadata
  python cli.py add "Server A" "CPU: 45%" --source monitoring --priority normal

  # List all entries
  python cli.py list

  # Export to JSON
  python cli.py export --output backup.json

  # Interactive mode
  python cli.py interactive
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Add command
    add_parser = subparsers.add_parser('add', help='Add a new entry')
    add_parser.add_argument('location', help='Location identifier')
    add_parser.add_argument('data', help='Data content')
    add_parser.add_argument('--source', help='Source of the data')
    add_parser.add_argument('--priority', choices=['low', 'normal', 'high', 'critical'], help='Priority level')
    add_parser.add_argument('--category', help='Category')
    add_parser.add_argument('--tags', help='Comma-separated tags')
    add_parser.add_argument('--metadata-file', help='JSON file with additional metadata')

    # List command
    list_parser = subparsers.add_parser('list', help='List all entries')
    list_parser.add_argument('--limit', type=int, default=10, help='Number of entries to show (default: 10)')
    list_parser.add_argument('--json', action='store_true', help='Output as JSON')

    # Export command
    export_parser = subparsers.add_parser('export', help='Export entries to JSON')
    export_parser.add_argument('--output', '-o', help='Output file (default: stdout)')

    # Clear command
    subparsers.add_parser('clear', help='Clear all entries')

    # Interactive command
    subparsers.add_parser('interactive', help='Interactive mode')

    # Templates command
    subparsers.add_parser('templates', help='Show available templates')

    # Parse arguments
    args = parser.parse_args()

    # Execute command
    if args.command == 'add':
        add_entry(
            location=args.location,
            data=args.data,
            source=args.source,
            priority=args.priority,
            category=args.category,
            tags=args.tags,
            metadata_file=args.metadata_file
        )
    elif args.command == 'list':
        list_entries(limit=args.limit, json_output=args.json)
    elif args.command == 'export':
        export_entries(output_file=args.output)
    elif args.command == 'clear':
        clear_database()
    elif args.command == 'interactive':
        interactive_mode()
    elif args.command == 'templates':
        show_templates()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
