# Your Personalized Setup Guide

## ✅ Channel ID Pre-Configured

Your workflow.json has been updated with your channel ID:
- **Channel ID**: `1316334422777270356`
- **Server ID**: `1316334422777270353`

## 📋 Setup Checklist

### Step 1: Create Discord Bot (5 minutes)

1. Go to **Discord Developer Portal**: https://discord.com/developers/applications
2. Click **New Application** → Name it "DiscordDB"
3. Go to **Bot** section → Click **Add Bot**
4. Under **Privileged Gateway Intents**, enable:
   - ✅ **Message Content Intent**
5. Click **Reset Token** → **Copy the token** (save it securely!)

### Step 2: Invite Bot to Your Server

1. In Discord Developer Portal, go to **OAuth2** → **URL Generator**
2. Under **Scopes**, select: ✅ **bot**
3. Under **Bot Permissions**, select:
   - ✅ Send Messages
   - ✅ Manage Messages
   - ✅ Read Messages/View Channels
   - ✅ Embed Links
4. Copy the generated URL and open it in your browser
5. Select your server → **Authorize**

### Step 3: Configure n8n Credentials

1. Open n8n
2. Go to **Credentials** → **Add Credential**
3. Select **Discord API**
4. Configure:
   - **Name**: `Discord Bot` (or any name you prefer)
   - **Access Token**: Paste your bot token from Step 1
5. Click **Save**
6. **Copy the Credential ID** (you'll need it in Step 4)

### Step 4: Import & Configure Workflow

1. In n8n, click **Import from File**
2. Select `workflow.json` from the n8n-discord-database folder
3. Find the **REPLACE_WITH_YOUR_DISCORD_CREDENTIAL_ID** placeholder in the JSON
4. Replace it with your actual credential ID from n8n
5. **Save** the workflow

### Step 5: Activate Workflow

1. Click the **Inactive** toggle to activate the workflow
2. n8n will generate a webhook URL like:
   ```
   https://your-n8n-instance.com/webhook/discord-db-add
   ```
3. **Copy this webhook URL**

### Step 6: Test It!

```bash
curl -X POST YOUR_WEBHOOK_URL \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Server A",
    "data": "Temperature: 72°F",
    "metadata": {"source": "sensor-1"}
  }'
```

Check your Discord channel - you should see a beautiful embed!

## 🎯 What Happens Next

1. **First entry**: Creates a new message with your data
2. **Second entry**: Deletes the first message, sends a new one with both entries
3. **Third entry**: Deletes the second message, sends a new one with all three entries

Each message always contains the **complete history** of all data!

## 📊 Example Discord Output

```
📊 Database Entries (3)

Latest Entry
Location: Server C
Data: Disk Usage: 82%
Time: 3/21/2026, 8:10:00 PM

Recent History
• Server C: Disk Usage: 82%
• Server B: CPU Usage: 45%
• Server A: Temperature: 72°F

Last updated: 3/21/2026, 8:10:00 PM | Total: 3 entries
```

## 🐛 Troubleshooting

### "Invalid Channel" Error
- Verify bot has access to the channel
- Check channel ID is correct: `1316334422777270356`
- Ensure bot is in the correct server

### "Missing Permissions" Error
- Bot needs these permissions:
  - ✅ Send Messages
  - ✅ Manage Messages
  - ✅ Read Messages/View Channels
  - ✅ Embed Links

### "Can't Delete Message" Error
- Bot can only delete messages **it sent**
- Check "Manage Messages" permission is enabled

### Webhook Not Responding
- Make sure workflow is **active** (green toggle)
- Check webhook URL is correct
- Look at n8n execution logs for errors

## 📝 Quick Reference

### Your Configuration
- **Channel ID**: `1316334422777270356`
- **Webhook Path**: `/discord-db-add`
- **Credential Name**: `Discord Bot` (or your custom name)

### Test Commands

**Python**:
```python
import requests

url = "YOUR_WEBHOOK_URL"
data = {
    "location": "Server A",
    "data": "Temperature: 72°F",
    "metadata": {"source": "sensor-1"}
}

response = requests.post(url, json=data)
print(response.json())
```

**JavaScript/Node.js**:
```javascript
fetch('YOUR_WEBHOOK_URL', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    location: 'Server A',
    data: 'Temperature: 72°F',
    metadata: {source: 'sensor-1'}
  })
})
.then(r => r.json())
.then(console.log);
```

## 🔒 Security Note

Your webhook URL is public! Anyone who knows it can add data.

**To protect it**:

1. Add an authentication node after the webhook:
```javascript
// In a Function node after Webhook
const apiKey = $input.item.json.headers['x-api-key'];

if (apiKey !== 'your-secret-key') {
  throw new Error('Unauthorized');
}
```

2. Then send requests with the header:
```bash
curl -X POST YOUR_WEBHOOK_URL \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secret-key" \
  -d '{"location":"Server A","data":"Test"}'
```

## 📚 Next Steps

1. ✅ Create Discord bot
2. ✅ Configure n8n credentials
3. ✅ Import workflow
4. ✅ Test with curl
5. 📖 Read `README.md` for advanced features
6. 🧪 Run `test-scripts.py` for comprehensive testing

## 🆘 Need Help?

- Check `SETUP.md` for detailed setup instructions
- Check `README.md` for full documentation
- Check n8n execution logs for errors
- Verify bot permissions in Discord

---

**Ready to test?** Once your workflow is active, try the curl command above! 🚀
