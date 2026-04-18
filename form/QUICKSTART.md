# 🚀 Form Quick Start

## Choose Your Form

| Form | Best For | Features |
|------|----------|----------|
| **index.html** | Beginners, simple use | Clean, minimal, easy to customize |
| **advanced.html** | Power users | Templates, stats, better UI |
| **React Component** | React/Next.js apps | Reusable, component-based |

## ⚡ 2-Minute Setup (Simple Form)

### Step 1: Get Your Webhook URL

1. Open n8n
2. Find your "Discord Database" workflow
3. Click on the Webhook node
4. Copy the **Production URL**

### Step 2: Configure the Form

1. Open `form/index.html` in a text editor
2. Find line 247
3. Replace this:

```javascript
const WEBHOOK_URL = 'YOUR_WEBHOOK_URL_HERE';
```

With this:

```javascript
const WEBHOOK_URL = 'https://your-n8n-instance.com/webhook/discord-db-add';
```

### Step 3: Test It!

1. Open `form/index.html` in your browser
2. Fill in:
   - Location: `Test Server`
   - Data: `CPU: 50%, Memory: 60%`
3. Click "Submit to Database"
4. Check your Discord channel!

## ✅ Success!

You should see a beautiful embed in Discord:
```
📊 Database Entries (1)

Latest Entry
Location: Test Server
Data: CPU: 50%, Memory: 60%
Time: 3/21/2026, 9:00:00 PM
```

## 🎨 Want More Features?

Use **advanced.html** instead:
- ✅ Pre-built templates (Server Status, Alerts, etc.)
- ✅ Quick stats
- ✅ Better UI
- ✅ Tips and guidance

**Setup is identical** - just edit line 285 instead of 247!

## 🌐 Want to Host Online?

### Easiest: Netlify Drop
1. Go to https://app.netlify.com/drop
2. Drag and drop the `form/` folder
3. Get instant URL!

### Free: GitHub Pages
1. Create a GitHub repo
2. Upload the form files
3. Enable Pages in Settings
4. Get URL: `https://yourusername.github.io/repo/`

## 🔒 Security Tip

Your webhook URL is public! Add an API key:

**In n8n** (add Function node after Webhook):
```javascript
const apiKey = $input.item.json.headers['x-api-key'];
if (apiKey !== 'secret-key') {
  throw new Error('Unauthorized');
}
```

**In the form** (add header):
```javascript
headers: {
  'Content-Type': 'application/json',
  'X-API-Key': 'secret-key'  // Add this
}
```

## 📱 Need Mobile?

All forms are mobile-responsive! They work perfectly on phones and tablets.

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| "Please configure webhook URL" | Edit WEBHOOK_URL in the file |
| Form submits but no Discord message | Check n8n workflow is active |
| CORS error | Use n8n's production URL (not test URL) |
| Form looks broken | Check CSS file is in same folder |

## 📚 More Info

- **FORM_SETUP.md** - Detailed setup guide
- **integrations.md** - Typeform, Google Forms, React, Vue, etc.
- **README.md** (parent) - Full documentation

---

**Ready?** Open `form/index.html`, edit line 247, and you're done! 🎉
