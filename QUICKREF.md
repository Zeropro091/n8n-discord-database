# Quick Reference Card

## 🚀 One-Minute Setup

```bash
1. Create Discord bot → Copy token
2. Create channel → Copy channel ID
3. Import workflow.json into n8n
4. Add Discord credential (bot token)
5. Set channel ID in nodes
6. Activate workflow
7. Test with curl!
```

## 📤 API Usage

### Basic Request
```bash
curl -X POST YOUR_WEBHOOK_URL \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Server A",
    "data": "Temperature: 72°F",
    "metadata": {"source": "sensor-1"}
  }'
```

### Python
```python
import requests
requests.post('YOUR_WEBHOOK_URL', json={
    'location': 'Server A',
    'data': 'Temperature: 72°F',
    'metadata': {'source': 'sensor-1'}
})
```

### JavaScript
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
```

## 📊 Expected Response

```json
{
  "success": true,
  "message": "Data added successfully",
  "entryCount": 3,
  "latestEntry": {
    "id": "1711053600000",
    "location": "Server A",
    "data": "Temperature: 72°F",
    "timestamp": "2026-03-21T20:00:00.000Z"
  }
}
```

## 🔧 Quick Customizations

### Add Validation
```javascript
// In Merge Data node
if (!newEntry.location || !newEntry.data) {
  throw new Error('Missing required fields');
}
```

### Limit Entries
```javascript
// Keep only last 50 entries
const allData = [...existingData, newEntry].slice(-50);
```

### Change Color
```javascript
const embed = {
  color: 0xff0000,  // Red
  // or
  color: 0x00ff00,  // Green
  // or
  color: 0x0000ff,  // Blue
};
```

## ⚡ Common Issues

| Problem | Solution |
|---------|----------|
| Bot won't post | Check permissions & channel ID |
| Can't delete messages | Bot needs "Manage Messages" |
| Rate limit errors | Add Wait node (1-2 sec delay) |
| Data not persisting | Check _data field in embed |
| Webhook timeout | Check n8n execution logs |

## 📁 File Summary

| File | Purpose |
|------|---------|
| `workflow.json` | Import this into n8n |
| `SETUP.md` | Detailed setup guide |
| `test-scripts.py` | Python test suite |
| `test.sh` | Bash test script |
| `README.md` | Full documentation |

## 🎯 Best Practices

✅ **DO**:
- Use environment variables for secrets
- Add rate limiting (Wait nodes)
- Validate input data
- Monitor execution logs
- Test with small datasets first

❌ **DON'T**:
- Expose webhook URL publicly
- Send updates more than 1/second
- Store sensitive data unencrypted
- Exceed 1000 characters per field
- Use for production-critical data

## 🔐 Security Checklist

- [ ] Webhook URL not public
- [ ] API key authentication added
- [ ] Bot token stored securely
- [ ] Channel permissions restricted
- [ ] Rate limiting enabled
- [ ] Input validation in place
- [ ] Error logging configured

## 📈 Scale Guidelines

| Dataset Size | Recommendation |
|--------------|----------------|
| < 10 entries | Current approach |
| 10-50 entries | Add entry limit |
| 50-100 entries | Consider threads |
| > 100 entries | Use database + Discord mirror |

## 🆘 Emergency Reset

If things go wrong, manually delete the latest message in the Discord channel to reset the database.

```javascript
// Or via Discord API
await discord.deleteMessage(channelId, messageId);
```

---

**Need help?** Check SETUP.md or README.md for detailed guides.
