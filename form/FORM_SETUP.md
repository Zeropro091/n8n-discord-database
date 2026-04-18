# Form Setup Guide

## 📋 Overview

Three beautiful form options for submitting data to your Discord database:

1. **index.html** - Simple, clean form (recommended for beginners)
2. **advanced.html** - Feature-rich form with templates and stats
3. **DiscordDatabaseForm.jsx** - React component (for React apps)

## 🚀 Quick Start

### Option 1: Simple HTML Form (Easiest)

1. **Open `form/index.html` in a text editor**
2. **Find line 247** (the WEBHOOK_URL configuration)
3. **Replace with your n8n webhook URL**:

```javascript
// Change this:
const WEBHOOK_URL = 'YOUR_WEBHOOK_URL_HERE';

// To this:
const WEBHOOK_URL = 'https://your-n8n-instance.com/webhook/discord-db-add';
```

4. **Open the file in your browser** - Done!

### Option 2: Advanced Form (Recommended)

The advanced form includes:
- ✅ Pre-built templates (Server Status, Alerts, Performance, etc.)
- ✅ Quick stats display
- ✅ Better UI/UX
- ✅ Tips and guidance

**Setup** (same as above):
1. Open `form/advanced.html`
2. Find line 285 (WEBHOOK_URL)
3. Replace with your webhook URL
4. Open in browser

### Option 3: React Component

For React/Next.js applications:

1. **Copy files to your project**:
```bash
cp DiscordDatabaseForm.jsx src/components/
cp DiscordDatabaseForm.css src/components/
```

2. **Edit WEBHOOK_URL** in the JSX file (line 5)

3. **Use in your app**:
```jsx
import DiscordDatabaseForm from './components/DiscordDatabaseForm';

function App() {
  return (
    <div>
      <DiscordDatabaseForm />
    </div>
  );
}

export default App;
```

## 🌐 Hosting Options

### Option A: Local Testing

Just open the HTML file in your browser:
```bash
# On Windows
start form/index.html

# On Mac
open form/index.html

# On Linux
xdg-open form/index.html
```

### Option B: Web Server (Python)

```bash
# Navigate to form directory
cd form/

# Start simple HTTP server
python -m http.server 8000

# Open http://localhost:8000
```

### Option C: n8n Static File Serve

If you're using n8n with file serving:
1. Place `index.html` in your n8n public folder
2. Access via: `https://your-n8n-instance.com/form/`

### Option D: GitHub Pages (Free Hosting)

1. **Create a GitHub repository**
2. **Upload the form files**
3. **Enable GitHub Pages**:
   - Go to Settings → Pages
   - Source: Deploy from a branch
   - Branch: main / root
4. **Access at**: `https://yourusername.github.io/repository-name/`

### Option E: Netlify Drop (Easiest)

1. **Go to**: https://app.netlify.com/drop
2. **Drag and drop the `form/` folder**
3. **Get instant URL** - Done!

### Option F: Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
cd form/
vercel
```

## 🔒 Security Considerations

### Problem: Public Webhook URL

Your webhook URL is exposed in the form code - anyone can see it!

### Solutions

#### 1. Add API Key Authentication (Recommended)

**Step 1: Add authentication to n8n workflow**

After the Webhook node, add a Function node:

```javascript
// Check for API key
const apiKey = $input.item.json.headers['x-api-key'];

if (apiKey !== 'your-secret-api-key-here') {
  throw new Error('Unauthorized: Invalid API key');
}

// Continue with workflow...
```

**Step 2: Update the form to send the API key**

```javascript
const response = await fetch(WEBHOOK_URL, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-API-Key': 'your-secret-api-key-here'  // Add this line
  },
  body: JSON.stringify(payload)
});
```

#### 2. Use Environment Variables

Store the webhook URL and API key in environment variables:

```javascript
// In production
const WEBHOOK_URL = process.env.NEXT_PUBLIC_WEBHOOK_URL;
const API_KEY = process.env.NEXT_PUBLIC_API_KEY;
```

#### 3. Add Rate Limiting

In n8n, add a "Wait" node or use an external rate limiting service.

#### 4. Use a Proxy Server

Create a small server that:
1. Receives form submissions
2. Validates and authenticates
3. Forwards to n8n webhook

Example (Node.js/Express):
```javascript
const express = require('express');
const fetch = require('node-fetch');
const app = express();

app.use(express.json());

app.post('/api/submit', async (req, res) => {
  // Validate API key
  if (req.headers['x-api-key'] !== 'your-secret-key') {
    return res.status(401).json({ error: 'Unauthorized' });
  }

  // Forward to n8n
  const response = await fetch('YOUR_WEBHOOK_URL', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req.body)
  });

  const data = await response.json();
  res.json(data);
});

app.listen(3000);
```

## 🎨 Customization

### Change Colors

Edit the CSS in any form:

```css
/* Primary gradient */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

/* Change to your colors */
background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
```

### Add More Fields

**In HTML**:
```html
<div class="form-group">
  <label for="customField">Custom Field</label>
  <input type="text" id="customField" name="customField">
</div>
```

**In JavaScript payload**:
```javascript
const payload = {
  location: formData.get('location'),
  data: formData.get('data'),
  customField: formData.get('customField'),  // Add this
  metadata: metadata
};
```

### Add Validation

```javascript
// Before submitting
if (formData.data.length > 1000) {
  showMessage('error', 'Data too long (max 1000 characters)');
  return;
}

if (!formData.location.match(/^[a-zA-Z0-9\s]+$/)) {
  showMessage('error', 'Invalid location format');
  return;
}
```

### Custom Templates

**In advanced.html**, add to the templates object:

```javascript
const templates = {
  // ... existing templates

  custom: {
    location: 'Custom Location',
    data: 'Custom data template',
    source: 'custom-source',
    priority: 'high',
    category: 'custom',
    tags: 'custom, template'
  }
};
```

Then add the button:
```html
<button class="template-btn" data-template="custom">
  ⭐ Custom Template
</button>
```

## 📱 Mobile Responsiveness

All forms are mobile-responsive by default! They work on:
- ✅ Desktop (1200px+)
- ✅ Tablet (768px - 1199px)
- ✅ Mobile (< 768px)

## 🧪 Testing

### Test the Form Locally

1. Open the form in your browser
2. Fill in the fields
3. Click "Submit"
4. Check your Discord channel

### Test with cURL

```bash
curl -X POST YOUR_WEBHOOK_URL \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Test",
    "data": "Testing form submission",
    "metadata": {"source": "form"}
  }'
```

### Test with Python

```python
import requests

url = "YOUR_WEBHOOK_URL"
data = {
    "location": "Test",
    "data": "Testing form submission",
    "metadata": {"source": "form"}
}

response = requests.post(url, json=data)
print(response.json())
```

## 🐛 Troubleshooting

### "Please configure webhook URL" error

**Problem**: WEBHOOK_URL is still set to placeholder

**Solution**:
1. Open the form file
2. Search for `YOUR_WEBHOOK_URL_HERE`
3. Replace with your actual webhook URL
4. Save and reload

### Form submits but no message in Discord

**Checklist**:
- [ ] n8n workflow is active (green toggle)
- [ ] Webhook URL is correct
- [ ] Bot has permissions in Discord
- [ ] Channel ID is correct
- [ ] Check browser console for errors (F12)

### CORS error

**Problem**: Browser blocks request due to CORS

**Solution**: Your n8n instance must allow CORS

If self-hosting n8n, set environment variables:
```bash
N8N_EDITOR_BASE_URL=https://your-n8n-instance.com
WEBHOOK_URL=https://your-n8n-instance.com
```

Or use a proxy server (see Security section above).

### Form looks broken

**Solution**:
- Make sure CSS file is in the same directory (React version)
- Check browser console (F12) for errors
- Try a different browser

## 📚 Next Steps

1. ✅ Choose your form type (simple/advanced/React)
2. ✅ Configure webhook URL
3. ✅ Test locally
4. ✅ Deploy to hosting
5. ✅ Add authentication (security!)
6. ✅ Share with team

## 🎯 Quick Reference

| Task | File | Line |
|------|------|------|
| Configure webhook | All forms | Varies |
| Change colors | CSS files | Various |
| Add templates | advanced.html | ~250 |
| Add validation | JavaScript | Before fetch |
| Setup proxy | Create new file | - |

---

**Need help?** Check the main README.md or SETUP.md in the parent directory!
