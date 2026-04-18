# n8n Discord Database Workflow

## Overview
A Discord-based data store using n8n that maintains cumulative state through message updates.

## Workflow Nodes

### 1. Webhook Node (Trigger)
**Purpose**: Receive structured data from external systems

**Configuration**:
- **Path**: `/discord-db/add`
- **Method**: POST
- **Authentication**: Optional (header-based API key)

**Expected Request Body**:
```json
{
  "location": "string",
  "data": "string",
  "metadata": {
    "source": "string",
    "tags": ["array"]
  }
}
```

### 2. Discord Node - Get Channel Messages
**Purpose**: Retrieve the latest message to extract existing data

**Configuration**:
- **Resource**: Message
- **Operation**: GetAll
- **Channel ID**: Your target channel ID
- **Limit**: 1 (get only the latest message)

### 3. Function Node - Merge & Structure Data
**Purpose**: Parse existing data, merge with new entry, prepare for embed

**JavaScript Code**:
```javascript
// Get webhook data (new entry)
const newEntry = {
  id: Date.now().toString(), // Unique ID based on timestamp
  location: $input.item.json.body.location,
  data: $input.item.json.body.data,
  timestamp: new Date().toISOString(),
  metadata: $input.item.json.body.metadata || {}
};

// Get existing data from previous Discord message
let existingData = [];
const previousMessages = $('Discord Message').first().json;

if (previousMessages && previousMessages.embeds && previousMessages.embeds[0]) {
  const embed = previousMessages.embeds[0];

  // Parse data from embed fields or description
  // We'll store it as JSON in a field called '_data'
  const dataField = embed.fields?.find(f => f.name === '_data');

  if (dataField && dataField.value) {
    try {
      existingData = JSON.parse(dataField.value);
    } catch (e) {
      console.error('Failed to parse existing data:', e);
      existingData = [];
    }
  }
}

// Merge: existing data + new entry
const allData = [...existingData, newEntry];

// Output formatted for Discord embed
return {
  json: {
    entryCount: allData.length,
    latestEntry: newEntry,
    allData: allData,
    // Format for Discord embed
    embed: {
      title: `📊 Database Entries (${allData.length})`,
      color: 0x00ff99,
      fields: [
        {
          name: 'Latest Entry',
          value: `**Location**: ${newEntry.location}\n**Data**: ${newEntry.data}\n**Time**: ${new Date(newEntry.timestamp).toLocaleString()}`,
          inline: false
        },
        {
          name: 'Recent History',
          value: allData.slice(-5).reverse().map(entry =>
            `• ${entry.location}: ${entry.data}`
          ).join('\n'),
          inline: false
        },
        {
          name: '_data', // Hidden field storing full state
          value: JSON.stringify(allData),
          inline: false
        }
      ],
      footer: {
        text: `Last updated: ${new Date().toLocaleString()} | Total: ${allData.length} entries`
      },
      timestamp: new Date().toISOString()
    },
    // Store message ID for deletion
    previousMessageId: previousMessages?.id || null
  }
};
```

### 4. Discord Node - Delete Previous Message
**Purpose**: Remove the old message before sending the updated one

**Configuration**:
- **Resource**: Message
- **Operation**: Delete
- **Channel ID**: Your target channel ID
- **Message ID**: `{{ $json.previousMessageId }}`

**Condition**: Only run if `previousMessageId` is not null

### 5. Discord Node - Send New Message
**Purpose**: Send the updated embed with all data

**Configuration**:
- **Resource**: Message
- **Operation**: Send
- **Channel ID**: Your target channel ID
- **Embed**: `{{ $json.embed }}`

## Data Flow Example

### Initial State
Channel: Empty

### First Entry (Webhook receives data)
```json
{
  "location": "Server A",
  "data": "Temperature: 72°F",
  "metadata": { "source": "sensor-1" }
}
```

**Discord Message Sent**:
```
📊 Database Entries (1)

Latest Entry
Location: Server A
Data: Temperature: 72°F
Time: 3/21/2026, 8:00:00 PM

Recent History
• Server A: Temperature: 72°F

_data (hidden field)
[{"id":"1711053600000","location":"Server A","data":"Temperature: 72°F",...}]
```

### Second Entry (Webhook receives more data)
```json
{
  "location": "Server B",
  "data": "CPU Usage: 45%",
  "metadata": { "source": "monitoring" }
}
```

**Action**: Delete first message → Send new message

**New Discord Message**:
```
📊 Database Entries (2)

Latest Entry
Location: Server B
Data: CPU Usage: 45%
Time: 3/21/2026, 8:05:00 PM

Recent History
• Server B: CPU Usage: 45%
• Server A: Temperature: 72°F

_data (hidden field)
[{"id":"1711053600000",...}, {"id":"1711053900000",...}]
```

## Discord Bot Setup

### Required Permissions
- **Read Messages**: To fetch existing messages
- **Manage Messages**: To delete old messages
- **Send Messages**: To post new messages
- **Embed Links**: For rich embed formatting

### Channel Setup
1. Create a dedicated channel (e.g., `#database-store`)
2. Restrict posting permissions to your bot only
3. Enable embed links for the bot

## n8n Discord Credentials

### Bot Token Setup
1. Go to Discord Developer Portal
2. Create application → Bot
3. Copy bot token
4. In n8n credentials:
   - **Name**: Discord Bot
   - **Access Token**: Your bot token
   - **Prefix**: (optional)

## Error Handling

### Rate Limiting
Discord has rate limits. Add these safeguards:
- **Wait node** after delete (1-2 seconds)
- **Error workflow** to retry on 429 errors

### Data Loss Prevention
```javascript
// In Function node, add validation
if (allData.length > 50) {
  // Archive old entries or warn
  console.warn('Database growing large:', allData.length);
}
```

### Concurrency Protection
If multiple webhooks hit simultaneously:
- Use n8n's **Queue Mode**
- Or add a **Wait node** with random delay (100-500ms)

## Alternative: Thread-Based Approach (Better for Scale)

If you expect lots of data:

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│  Webhook    │───▶│ Create Post  │───▶│  Add Thread │
│  (Receive)  │    │  in Channel  │    │  Reply      │
└─────────────┘    └──────────────┘    └─────────────┘
```

Each new entry = new thread reply (no deletion needed)

## API Usage Examples

### Adding Data via Webhook
```bash
curl -X POST https://your-n8n-instance.com/webhook/discord-db/add \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Server A",
    "data": "Temperature: 72°F",
    "metadata": {
      "source": "sensor-1",
      "tags": ["temperature", "critical"]
    }
  }'
```

### Python Example
```python
import requests

def add_discord_entry(location, data, metadata=None):
    url = "https://your-n8n-instance.com/webhook/discord-db/add"
    payload = {
        "location": location,
        "data": data,
        "metadata": metadata or {}
    }
    response = requests.post(url, json=payload)
    return response.json()

# Usage
add_discord_entry(
    location="Server A",
    data="Temperature: 72°F",
    metadata={"source": "sensor-1", "tags": ["temperature"]}
)
```

## Limitations & Considerations

### Pros
✓ No external database needed
✓ Visual history in Discord
✓ Easy to access and share
✓ Built-in notifications

### Cons
✗ Discord rate limits (50 requests/second global)
✗ Message character limits (2000 chars per embed field)
✗ Not queryable (no SQL-like filtering)
✗ Manual deletion if bot loses track

### When to Use This Pattern
- ✅ Small datasets (< 100 entries)
- ✅ Visual dashboards/logs
- ✅ Team collaboration tools
- ❌ High-frequency updates
- ❌ Complex querying needs
- ❌ Production-critical data

## Enhanced Features (Optional)

### 1. Data Expiry
```javascript
// Auto-delete entries older than 7 days
const maxAge = 7 * 24 * 60 * 60 * 1000; // 7 days in ms
const filteredData = allData.filter(entry =>
  Date.now() - new Date(entry.timestamp).getTime() < maxAge
);
```

### 2. Duplicate Detection
```javascript
// Check for duplicates before adding
const isDuplicate = existingData.some(entry =>
  entry.location === newEntry.location &&
  entry.data === newEntry.data
);

if (isDuplicate) {
  // Skip or update timestamp
  return { json: { skipped: true, reason: 'duplicate' } };
}
```

### 3. Data Validation
```javascript
// Validate required fields
if (!newEntry.location || !newEntry.data) {
  throw new Error('Missing required fields: location, data');
}
```

## Exporting Data

### Backup All Entries
Add a new webhook endpoint:
```javascript
// GET /webhook/discord-db/export
// Fetch latest message, parse _data field, return JSON
```

## Monitoring & Alerts

### n8n Workflow Settings
- **Error Workflow**: Send alert on failure
- **Execution Timeout**: 60 seconds
- **Retry on Fail**: Yes (3 attempts)

### Discord Alerts
Add error notifications to a separate channel:
```javascript
if (error) {
  await sendDiscordMessage({
    channel: 'error-log',
    content: `❌ Database update failed: ${error.message}`
  });
}
```

## Next Steps

1. **Set up Discord bot** and get token
2. **Create n8n workflow** with nodes above
3. **Test with sample data** using curl/Postman
4. **Configure error handling** and monitoring
5. **Consider scaling strategy** if data grows
