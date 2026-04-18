# 🐍 Python Discord Database - Complete Guide

## 📦 What You Get

A complete Python application for managing a Discord-based database:

```
python/
├── discord_db.py       (8.7 KB)  ← Core database module
├── cli.py             (12 KB)    ← Command-line interface
├── tui.py             (12 KB)    ← Beautiful TUI interface
├── examples.py        (5.8 KB)   ← Example scripts
├── requirements.txt   (85 B)     ← Dependencies
├── .env.example       (200 B)    ← Config template
├── QUICKSTART.md      (1.7 KB)   ← 5-minute setup
└── README.md          (9 KB)     ← Full documentation
```

## 🎯 What It Does

Same as the n8n workflow, but in Python:

1. **Accepts input** from terminal or TUI
2. **Fetches latest message** from Discord
3. **Merges data** (existing + new)
4. **Deletes old message**
5. **Sends new message** with all data

## ⚡ Quick Start (5 minutes)

### 1. Install Dependencies

```bash
cd python/
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env:
# DISCORD_BOT_TOKEN=your_token_here
# DISCORD_CHANNEL_ID=1316334422777270356
```

### 3. Run!

**CLI**:
```bash
python cli.py add "Server A" "CPU: 45%"
python cli.py list
```

**TUI**:
```bash
python tui.py
```

## 📖 Interface Comparison

### CLI Interface

**Best for**: Automation, scripts, quick entries

```bash
# Simple entry
python cli.py add "Server A" "Temperature: 72°F"

# With metadata
python cli.py add "Server A" "CPU: 45%" \
  --source monitoring \
  --priority normal \
  --tags performance,metrics

# List entries
python cli.py list

# Export
python cli.py export --output backup.json

# Interactive mode
python cli.py interactive
```

**Features**:
- ✅ Fast and scriptable
- ✅ Full metadata support
- ✅ Interactive mode
- ✅ Export functionality
- ⚠️ Requires typing

### TUI Interface

**Best for**: Interactive use, visual feedback

```bash
python tui.py
```

**Features**:
- ✅ Beautiful visual interface
- ✅ Quick templates (one-click)
- ✅ Real-time data viewing
- ✅ Form-based input
- ✅ Mouse support
- ⚠️ Not scriptable

## 🎨 TUI Screenshots (Description)

```
┌────────────────────────────────────────────────────────────┐
│                    📊 Discord Database TUI                 │
├──────────────────────────┬─────────────────────────────────┤
│  📝 Add New Entry        │  📋 Database Entries            │
│                          │                                 │
│  Location: [Server A    ]│  ID       Location  Data        │
│  Data: [CPU: 45%       ]│  ────     ────────  ────        │
│  Source: [monitoring   ]│  1234567  Server A  CPU: 45%    │
│  Priority: [Normal    ▼]│  1234568  Server B  CPU: 60%    │
│  Tags: [perf,mon     ] │  1234569  Server C  CPU: 30%    │
│                          │                                 │
│  ⚡ Quick Templates:     │                                 │
│  [🖥️ Server] [🚨 Alert]  │                                 │
│  [📈 Perf]   [💾 Backup] │                                 │
│                          │                                 │
│  [📤 Submit Entry]       │                                 │
│  [🔄 Refresh]            │                                 │
│  [🗑️ Clear All]          │                                 │
└──────────────────────────┴─────────────────────────────────┘
```

## 🔧 Configuration

### Required Environment Variables

Create a `.env` file:

```bash
DISCORD_BOT_TOKEN=your_bot_token_here
DISCORD_CHANNEL_ID=1316334422777270356
```

### Get Bot Token

1. Go to https://discord.com/developers/applications
2. Create Application → Bot → Copy Token
3. Enable "Message Content Intent"

### Get Channel ID

1. Enable Developer Mode in Discord (Settings → Advanced)
2. Right-click your channel → Copy ID

### Invite Bot to Server

Use OAuth2 URL Generator with:
- **Scopes**: bot
- **Permissions**:
  - Send Messages
  - Manage Messages
  - Read Messages/View Channels
  - Embed Links

## 💡 Usage Examples

### Server Monitoring

```bash
# Simple monitoring
python cli.py add "Server A" "CPU: 45%, Memory: 62%, Disk: 78%"

# With alerting
python cli.py add "Server A" "CPU: 95%" \
  --source monitoring \
  --priority critical \
  --tags alert,cpu
```

### Backup Logging

```bash
python cli.py add "Database" \
  "Daily backup completed: 2.3GB in 45s" \
  --source backup-service \
  --category backup \
  --tags backup,success
```

### Deployment Tracking

```bash
python cli.py add "Production" \
  "Deployed v2.3.1 - All services healthy" \
  --source deploy-bot \
  --priority high \
  --category deployment \
  --tags deployment,production
```

## 🔄 Integration Examples

### Cron Job (Automated Monitoring)

```bash
# Add to crontab
*/5 * * * * cd /path/to/python && python cli.py add "Server A" "$(curl -s http://localhost:8080/api/cpu)" --source cron
```

### Shell Script

```bash
#!/bin/bash
# monitor.sh

CPU=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'%' -f1)
MEMORY=$(free | grep Mem | awk '{print ($3/$2) * 100.0}')

python cli.py add "Server A" \
  "CPU: ${CPU}%, Memory: ${MEMORY}%" \
  --source monitoring \
  --priority normal
```

### Python Script

```python
#!/usr/bin/env python3
from discord_db import DiscordDatabaseSync
import os
from dotenv import load_dotenv

load_dotenv()

db = DiscordDatabaseSync(
    os.getenv('DISCORD_BOT_TOKEN'),
    int(os.getenv('DISCORD_CHANNEL_ID'))
)

result = db.add_entry(
    location="Server A",
    data="CPU: 45%, Memory: 62%",
    metadata={
        "source": "python-script",
        "priority": "normal",
        "tags": ["automated", "monitoring"]
    }
)

print(f"Added! Total entries: {result['entry_count']}")
```

## 📊 Data Format

### Input

```json
{
  "location": "Server A",
  "data": "CPU: 45%, Memory: 62%",
  "metadata": {
    "source": "monitoring",
    "priority": "normal",
    "category": "performance",
    "tags": ["cpu", "memory"]
  }
}
```

### Discord Output

The bot creates a beautiful embed showing:
- Entry count
- Latest entry (location, data, time)
- Recent history (last 5 entries)
- Full data in hidden field

## 🎯 Templates

Available in TUI (one-click):

| Template | Use For |
|----------|---------|
| 🖥️ **Server** | Server status metrics |
| 🚨 **Alert** | Critical alerts |
| 📈 **Performance** | API/performance metrics |
| 💾 **Backup** | Backup completion |

## 🐛 Troubleshooting

### "Module not found"

```bash
pip install -r requirements.txt --upgrade
```

### "Bot token not found"

```bash
cp .env.example .env
# Edit .env with your values
```

### "Channel not found"

- Verify `DISCORD_CHANNEL_ID` in `.env`
- Check bot has access to the channel
- Ensure bot is in correct server

### "Missing permissions"

Re-invite bot with:
- Send Messages
- Manage Messages
- Read Messages/View Channels
- Embed Links

### TUI display issues

- Try a different terminal
- Ensure terminal supports colors
- Check terminal size (min 80x24)

## 📚 Documentation

| File | Purpose |
|------|---------|
| **QUICKSTART.md** | 5-minute setup guide ⭐ |
| **README.md** | Full documentation |
| **examples.py** | Working code examples |
| **discord_db.py** | Core module (for imports) |

## 🚀 Next Steps

1. ✅ Complete setup (QUICKSTART.md)
2. ✅ Test CLI: `python cli.py add "Test" "Testing 123"`
3. ✅ Test TUI: `python tui.py`
4. ✅ Try examples: `python examples.py`
5. ✅ Set up automation (cron jobs)
6. ✅ Integrate with your tools

## 🆘 Support

For issues:
1. Check `.env` file is configured
2. Verify bot permissions in Discord
3. Check bot token is correct
4. Review examples in `examples.py`
5. Read full README.md

## 🎉 Success!

You now have:
- ✅ CLI interface for automation
- ✅ TUI interface for interactive use
- ✅ Full Discord database functionality
- ✅ Example scripts to learn from
- ✅ Complete documentation

---

**Ready to start?** Open `QUICKSTART.md` and get running in 5 minutes! 🚀
