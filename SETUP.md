# Quick Setup Guide

## Prerequisites
- n8n instance (self-hosted or n8n cloud)
- Discord account
- Basic understanding of webhooks

## Step 1: Create Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click **New Application** → Name it "DiscordDB"
3. Go to **Bot** section → Click **Add Bot**
4. Under **Privileged Gateway Intents**, enable:
   - ✅ Message Content Intent
   - ✅ Server Members Intent (if needed)
5. Click **Reset Token** → Copy the token (save it securely!)

## Step 2: Configure Bot Permissions

1. In Discord Developer Portal, go to **OAuth2** → **URL Generator**
2. Under **Scopes**, select:
   - ✅ bot
3. Under **Bot Permissions**, select:
   - ✅ Send Messages
   - ✅ Manage Messages
   - ✅ Read Messages/View Channels
   - ✅ Embed Links
4. Copy the generated URL and open it in browser
5. Select your server → Authorize

## Step 3: Create Database Channel

1. In your Discord server, create a new channel
2. Name it something like `#database-store` or `#data-logs`
3. (Optional) Restrict permissions so only the bot can post
4. Copy the **Channel ID**:
   - Right-click channel → Copy Link
   - The ID is the number in the URL: `https://discord.com/channels/SERVER_ID/CHANNEL_ID`

## Step 4: Configure n8n Credentials

1. In n8n, go to **Credentials** → **Add Credential**
2. Select **Discord API**
3. Configure:
   - **Name**: Discord Bot
   - **Access Token**: Paste your bot token from Step 1
4. Click **Save**

## Step 5: Import Workflow

1. In n8n, click **Import from File**
2. Select `workflow.json` from this repository
3. Update the following in each Discord node:
   - **Channel ID**: Replace `YOUR_CHANNEL_ID` with your actual channel ID
   - **Credentials**: Select your Discord Bot credential

## Step 6: Activate Workflow

1. Click the **Inactive** toggle to activate the workflow
2. n8n will generate a webhook URL like:
   ```
   https://your-n8n-instance.com/webhook/discord-db-add
   ```
3. Copy this URL for testing

## Step 7: Test It!

### Using curl
```bash
curl -X POST https://your-n8n-instance.com/webhook/discord-db-add \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Server A",
    "data": "Temperature: 72°F",
    "metadata": {
      "source": "sensor-1",
      "tags": ["temperature", "monitoring"]
    }
  }'
```

### Using Python
```python
import requests

url = "https://your-n8n-instance.com/webhook/discord-db-add"
data = {
    "location": "Server A",
    "data": "Temperature: 72°F",
    "metadata": {
        "source": "sensor-1",
        "tags": ["temperature", "monitoring"]
    }
}

response = requests.post(url, json=data)
print(response.json())
```

### Using JavaScript/Node.js
```javascript
fetch('https://your-n8n-instance.com/webhook/discord-db-add', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    location: 'Server A',
    data: 'Temperature: 72°F',
    metadata: {
      source: 'sensor-1',
      tags: ['temperature', 'monitoring']
    }
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

## Expected Result

After sending the first request, check your Discord channel. You should see a beautiful embed like:

```
📊 Database Entries (1)

Latest Entry
Location: Server A
Data: Temperature: 72°F
Time: 3/21/2026, 8:00:00 PM

Recent History
• Server A: Temperature: 72°F

Last updated: 3/21/2026, 8:00:00 PM | Total: 1 entries
```

Send another request with different data, and you'll see the message get replaced with 2 entries!

## Troubleshooting

### Bot not posting messages?
- Check bot has **Send Messages** permission
- Verify bot token is correct
- Ensure channel ID is correct

### Can't delete old messages?
- Bot needs **Manage Messages** permission
- Bot can only delete messages sent by itself

### Webhook not responding?
- Check n8n workflow is **active** (toggle is green)
- Verify webhook URL is correct
- Check n8n execution logs

### Rate limit errors?
- Discord has rate limits (50 requests/second)
- Add a **Wait node** with 1-2 second delay
- Consider batch updates instead of real-time

### Data not persisting?
- Check the `_data` field in the embed
- Verify JSON parsing in the Function node
- Check n8n execution logs for errors

## Security Notes

### Protect Your Webhook
1. Add authentication to the webhook:
   - Add **Header Auth** node after webhook
   - Check for API key in headers
   - Reject unauthorized requests

Example authentication node:
```javascript
// In Function node after webhook
const apiKey = $input.item.json.headers['x-api-key'];

if (apiKey !== 'your-secret-api-key') {
  throw new Error('Unauthorized: Invalid API key');
}

// Continue with workflow...
```

### Use Environment Variables
Store sensitive values in n8n environment variables:
- `DISCORD_BOT_TOKEN`
- `API_KEY`
- `CHANNEL_ID`

## Next Steps

1. **Add more fields**: Customize the data structure
2. **Add validation**: Ensure required fields are present
3. **Add error handling**: Send alerts on failures
4. **Consider scaling**: Use threads for large datasets
5. **Add export**: Create webhook to export all data

## Support

For issues or questions:
- Check n8n Discord community
- Review Discord API documentation
- Check n8n workflow execution logs
