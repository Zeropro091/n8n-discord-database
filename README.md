# n8n Discord Database

A Discord-based data store using n8n workflows that maintains cumulative state through message updates.

## 📋 Overview

This system uses Discord messages as a persistent data store. Each update:
1. Fetches the latest message from a channel
2. Parses the existing data from the message embed
3. Merges new data with existing data
4. Deletes the old message
5. Sends a new message with all accumulated data

**Result**: A "stacked" database where each message contains the complete history.

```
Message 1: [data1]
Message 2: [data1, data2]  (replaces Message 1)
Message 3: [data1, data2, data3]  (replaces Message 2)
```

## 🚀 Quick Start

### 1. Prerequisites
- n8n instance (self-hosted or cloud)
- Discord server where you have admin privileges
- Basic understanding of webhooks

### 2. Setup (5 minutes)

#### Create Discord Bot
```bash
# Go to Discord Developer Portal
https://discord.com/developers/applications

# Create app → Add Bot → Copy token
# Enable "Message Content Intent"
```

#### Invite Bot to Server
```bash
# OAuth2 URL Generator → Select scopes:
# - bot
# - Send Messages
# - Manage Messages
# - Read Messages/View Channels
# - Embed Links
```

#### Configure n8n
1. Import `workflow.json` into n8n
2. Add Discord credential (bot token)
3. Set channel ID in all Discord nodes
4. Activate workflow
5. Copy webhook URL

### 3. Test It!

```bash
# Using the test script
python test-scripts.py

# Or using curl
curl -X POST https://your-n8n-instance.com/webhook/discord-db-add \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Server A",
    "data": "Temperature: 72°F",
    "metadata": {"source": "sensor-1"}
  }'
```

Check your Discord channel - you should see a beautiful embed with your data!

## 📁 Project Structure

```
n8n-discord-database/
├── README.md                 # This file
├── SETUP.md                  # Detailed setup guide
├── workflow-design.md        # Architecture documentation
├── workflow.json             # n8n workflow (import this)
├── test-scripts.py           # Python test suite
└── test.sh                   # Bash test script
```

## 🏗️ Architecture

### Workflow Nodes

```
Webhook → Get Previous Message → Merge Data → Check if Delete
                                                         │
                                                         ├─→ Delete Old Message ─┐
                                                         │                       │
                                                         └───────────────────────┤
                                                                                 ▼
                                                                         Send New Message
                                                                                 │
                                                                         Respond to Webhook
```

### Data Flow

1. **Webhook Node**: Receives structured data via POST request
2. **Get Previous Message**: Fetches latest message from Discord channel
3. **Merge Data Function**: Parses existing data, merges with new entry
4. **Check if Delete**: Conditional logic - skip if first message
5. **Delete Old Message**: Removes previous message (if exists)
6. **Send New Message**: Posts new embed with all accumulated data
7. **Respond to Webhook**: Returns success response

## 📊 Data Structure

### Input Format (Webhook)

```json
{
  "location": "string",    // Required: Location identifier
  "data": "string",        // Required: Data content
  "metadata": {            // Optional: Additional context
    "source": "string",
    "tags": ["array"],
    "priority": "string"
  }
}
```

### Internal Storage (in Discord Embed)

```json
[
  {
    "id": "1711053600000",
    "location": "Server A",
    "data": "Temperature: 72°F",
    "timestamp": "2026-03-21T20:00:00.000Z",
    "metadata": {
      "source": "sensor-1",
      "tags": ["temperature"]
    }
  }
]
```

## 🎨 Discord Embed Format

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

## 🔧 Customization

### Add Data Validation

Edit the **Merge & Structure Data** function node:

```javascript
// Validate required fields
if (!newEntry.location || !newEntry.data) {
  throw new Error('Missing required fields: location, data');
}

// Validate data length
if (newEntry.data.length > 1000) {
  throw new Error('Data too long (max 1000 characters)');
}
```

### Add Duplicate Detection

```javascript
// Check for duplicates
const isDuplicate = existingData.some(entry =>
  entry.location === newEntry.location &&
  entry.data === newEntry.data
);

if (isDuplicate) {
  return { json: { skipped: true, reason: 'duplicate' } };
}
```

### Add Data Expiry

```javascript
// Remove entries older than 7 days
const maxAge = 7 * 24 * 60 * 60 * 1000;
const filteredData = existingData.filter(entry =>
  Date.now() - new Date(entry.timestamp).getTime() < maxAge
);
```

### Customize Embed Appearance

```javascript
// Change color (decimal color code)
const embed = {
  color: 0xff0000,  // Red
  // or
  color: 523547,    // Green (default)
};

// Add thumbnail
thumbnail: {
  url: "https://example.com/image.png"
}

// Add author
author: {
  name: "Database Bot",
  icon_url: "https://example.com/icon.png"
}
```

## 🔒 Security Considerations

### Protect Your Webhook

Add authentication in n8n:

```javascript
// After Webhook node, add Function node
const apiKey = $input.item.json.headers['x-api-key'];

if (apiKey !== process.env.API_KEY) {
  throw new Error('Unauthorized');
}
```

### Use Environment Variables

Store sensitive data in n8n environment variables:
- `DISCORD_BOT_TOKEN`
- `DISCORD_CHANNEL_ID`
- `API_KEY`

### Rate Limiting

Discord has rate limits (50 requests/second globally):
- Add **Wait node** with 1-2 second delay
- Use batch updates instead of real-time
- Monitor for 429 errors

## ⚠️ Limitations

### When to Use This Pattern

✅ **Good for:**
- Small datasets (< 100 entries)
- Visual dashboards and logs
- Team collaboration tools
- Prototyping and demos
- Non-critical data storage

❌ **Not suitable for:**
- High-frequency updates (more than 1/second)
- Large datasets (> 100 entries)
- Complex querying (no SQL-like filtering)
- Production-critical data
- Transactional operations

### Known Limitations

1. **Rate Limits**: Discord API has strict rate limits
2. **Message Size**: Embed fields limited to 1024 characters
3. **No Querying**: Can't filter or search efficiently
4. **Single Point of Failure**: If Discord is down, data is inaccessible
5. **No Rollback**: If message deletion fails, data is lost

## 🔄 Alternative Approaches

### Thread-Based (Better for Scale)

Instead of deleting messages, use Discord threads:

```
Main Post: "Database Log"
├─ Thread Reply 1: Entry 1
├─ Thread Reply 2: Entry 2
└─ Thread Reply 3: Entry 3
```

**Benefits**:
- No deletions needed
- Better history tracking
- Can handle more data
- Easier to export

### Hybrid Approach (Discord + Database)

```javascript
// Store in database, mirror to Discord
await database.insert(entry);
await discord.send(embed);
```

**Benefits**:
- Reliable persistence
- Queryable data
- Discord for notifications/visualization
- Best of both worlds

## 📈 Scaling Strategies

### For Growing Datasets

1. **Archive Old Entries**
   ```javascript
   const recent = allData.slice(-50);  // Keep last 50
   const archived = allData.slice(0, -50);  // Archive rest
   ```

2. **Multiple Channels**
   - Channel per category (servers, databases, applications)
   - Channel per time period (daily, weekly, monthly)

3. **Pagination**
   - Split data across multiple messages
   - Use message references for navigation

### For High Frequency

1. **Batch Updates**
   - Collect data for 1-5 minutes
   - Send one batch update instead of individual updates

2. **Queue System**
   - Use n8n's queue mode
   - Process updates asynchronously

3. **Throttling**
   - Limit updates to X per minute
   - Drop intermediate updates if overloaded

## 🧪 Testing

### Python Test Suite

```bash
# Run all tests
python test-scripts.py

# Run specific test
python test-scripts.py
# Select: single, multiple, duplicate, large, interactive
```

### Bash Test Script

```bash
# Make executable
chmod +x test.sh

# Run all tests
./test.sh all

# Run specific test
./test.sh single
./test.sh multiple
./test.sh interactive
```

### Manual Testing

```bash
# Single entry
curl -X POST YOUR_WEBHOOK_URL \
  -H "Content-Type: application/json" \
  -d '{"location":"Test","data":"Testing 123"}'

# With metadata
curl -X POST YOUR_WEBHOOK_URL \
  -H "Content-Type: application/json" \
  -d '{
    "location":"Server A",
    "data":"Alert: High CPU",
    "metadata":{"priority":"critical","source":"monitoring"}
  }'
```

## 🐛 Troubleshooting

### Bot Not Posting Messages

**Check**:
- Bot token is correct
- Bot has "Send Messages" permission
- Channel ID is correct
- n8n workflow is active

### Can't Delete Old Messages

**Check**:
- Bot has "Manage Messages" permission
- Bot is trying to delete its own messages (not others')
- Message ID is being passed correctly

### Webhook Not Responding

**Check**:
- Workflow is active (green toggle)
- Webhook URL is correct
- Check n8n execution logs
- Test with simple curl request

### Data Not Persisting

**Check**:
- `_data` field in embed contains JSON
- Function node isn't throwing errors
- Discord message character limit not exceeded

### Rate Limit Errors

**Solutions**:
- Add Wait node with 1-2 second delay
- Reduce update frequency
- Use batch updates
- Consider thread-based approach

## 📚 Additional Resources

- [n8n Documentation](https://docs.n8n.io/)
- [Discord API Documentation](https://discord.com/developers/docs/intro)
- [Discord.py Guide](https://discordpy.readthedocs.io/)
- [Webhook Best Practices](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/)

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional validation options
- More embed customization
- Export/import functionality
- Advanced filtering and querying
- Thread-based implementation

## 📝 License

MIT License - feel free to use and modify for your projects.

## 🎯 Future Enhancements

- [ ] Web UI for viewing/managing data
- [ ] Automatic data export to JSON/CSV
- [ ] Search and filter capabilities
- [ ] Data visualization charts
- [ ] Multi-channel support
- [ ] Backup and restore functionality
- [ ] Data retention policies
- [ ] Alert thresholds and notifications

## 📞 Support

For issues or questions:
- Check n8n Discord community
- Review workflow execution logs
- Test with simple curl requests first
- Verify Discord bot permissions

---

**Made with ❤️ for the n8n and Discord communities**

Last updated: 2026-03-21
