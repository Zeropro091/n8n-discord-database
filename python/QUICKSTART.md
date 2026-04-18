# ⚡ Quick Start Guide

Get up and running in 5 minutes!

## 1️⃣ Create Discord Bot (2 minutes)

```bash
# Go to: https://discord.com/developers/applications
# 1. Create Application → Bot → Copy Token
# 2. Enable "Message Content Intent"
# 3. OAuth2 → URL Generator
#    - Scopes: bot
#    - Permissions: Send Messages, Manage Messages, Read Messages
# 4. Open URL → Authorize
```

## 2️⃣ Install & Configure (2 minutes)

```bash
# Navigate to python directory
cd python/

# Install dependencies
pip install -r requirements.txt

# Copy env file
cp .env.example .env

# Edit .env (use your favorite editor)
# DISCORD_BOT_TOKEN=your_token_here
# DISCORD_CHANNEL_ID=1316334422777270356
```

## 3️⃣ Test It! (1 minute)

```bash
# Add your first entry
python cli.py add "Server A" "CPU: 45%, Memory: 62%"

# List entries
python cli.py list
```

Check your Discord channel - you should see a beautiful embed!

## 🎉 Success!

You now have:
- ✅ Working Discord database
- ✅ CLI interface
- ✅ TUI interface (run `python tui.py`)
- ✅ All data stored in Discord

## 📖 Next Steps

- Read [README.md](README.md) for full documentation
- Try the TUI: `python tui.py`
- Try interactive mode: `python cli.py interactive`
- Set up automation with cron jobs

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Module not found | Run `pip install -r requirements.txt` |
| Bot token not found | Create `.env` file from `.env.example` |
| Channel not found | Check `DISCORD_CHANNEL_ID` in `.env` |
| Permission errors | Re-invite bot with correct permissions |

---

**Need help?** Check the full README.md for detailed documentation!
