# Form Integrations & Examples

## Popular Form Builders

### Typeform Integration

**Typeform → n8n → Discord**

1. **Create Typeform** with fields:
   - Location (Short Text)
   - Data (Long Text)
   - Source (Short Text, Optional)
   - Priority (Dropdown, Optional)

2. **In n8n**, create a new workflow:
   - Trigger: Typeform
   - Node: Discord (Send Message)

3. **Map Typeform fields to Discord embed**:

```javascript
// In Function node
const answers = $input.item.json.form_response.answers;

const payload = {
  location: answers.find(a => a.field.type === 'short_text').text,
  data: answers.find(a => a.field.type === 'long_text').text,
  metadata: {
    source: 'Typeform',
    submitted_at: new Date().toISOString()
  }
};

// Send to your existing Discord database webhook
return { json: payload };
```

### Google Forms Integration

**Google Forms → n8n → Discord**

1. **Create Google Form** with:
   - Location (required)
   - Data (required)
   - Source (optional)
   - Priority (optional)

2. **In n8n**:
   - Trigger: Google Sheets (Watch for new rows)
   - Node: Function (Transform data)
   - Node: HTTP Request (Send to your webhook)

```javascript
// Transform Google Sheets data
const row = $input.item.json;

const payload = {
  location: row['Location'],
  data: row['Data'],
  metadata: {
    source: row['Source'] || 'Google Forms',
    priority: row['Priority'] || undefined
  }
};

return {
  url: 'YOUR_WEBHOOK_URL',
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(payload)
};
```

### JotForm Integration

**JotForm → Webhook → n8n → Discord**

1. **Create JotForm** with your fields

2. **Add webhook notification**:
   - Settings → Integrations → Webhooks
   - URL: `YOUR_WEBHOOK_URL`

3. **Map JotForm fields** (in n8n Function node):

```javascript
const formData = $input.item.json;

const payload = {
  location: formData.location,
  data: formData.data,
  metadata: {
    source: 'JotForm',
    submission_id: formData.submissionID
  }
};

return { json: payload };
```

### Airtable Form Integration

**Airtable → n8n → Discord**

1. **Create Airtable base** with:
   - Location field (Single line text)
   - Data field (Long text)
   - Source field (Single line text)
   - Priority field (Single select)

2. **In n8n**:
   - Trigger: Airtable (Watch new records)
   - Node: Function (Transform)
   - Node: HTTP Request (Send to webhook)

```javascript
const record = $input.item.json;

const payload = {
  location: record.fields.Location,
  data: record.fields.Data,
  metadata: {
    source: record.fields.Source || 'Airtable',
    priority: record.fields.Priority || undefined,
    airtable_id: record.id
  }
};

return {
  url: 'YOUR_WEBHOOK_URL',
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(payload)
};
```

## Framework Examples

### Next.js App Router

**app/submit/page.js**:

```javascript
'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';

const WEBHOOK_URL = process.env.NEXT_PUBLIC_WEBHOOK_URL;

export default function SubmitPage() {
  const [formData, setFormData] = useState({
    location: '',
    data: '',
    source: '',
    priority: ''
  });
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await fetch(WEBHOOK_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          location: formData.location,
          data: formData.data,
          metadata: {
            source: formData.source,
            priority: formData.priority
          }
        })
      });

      const result = await response.json();

      if (result.success) {
        setMessage({ type: 'success', text: 'Entry added!' });
        setFormData({ location: '', data: '', source: '', priority: '' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: error.message });
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="max-w-md mx-auto p-6">
      <h1 className="text-2xl font-bold mb-4">Submit Entry</h1>

      <input
        type="text"
        placeholder="Location"
        value={formData.location}
        onChange={(e) => setFormData({...formData, location: e.target.value})}
        className="w-full p-2 border rounded mb-4"
        required
      />

      <textarea
        placeholder="Data"
        value={formData.data}
        onChange={(e) => setFormData({...formData, data: e.target.value})}
        className="w-full p-2 border rounded mb-4"
        required
      />

      <input
        type="text"
        placeholder="Source (optional)"
        value={formData.source}
        onChange={(e) => setFormData({...formData, source: e.target.value})}
        className="w-full p-2 border rounded mb-4"
      />

      <select
        value={formData.priority}
        onChange={(e) => setFormData({...formData, priority: e.target.value})}
        className="w-full p-2 border rounded mb-4"
      >
        <option value="">No Priority</option>
        <option value="low">Low</option>
        <option value="normal">Normal</option>
        <option value="high">High</option>
        <option value="critical">Critical</option>
      </select>

      <button
        type="submit"
        disabled={loading}
        className="w-full bg-blue-500 text-white p-2 rounded hover:bg-blue-600"
      >
        {loading ? 'Submitting...' : 'Submit'}
      </button>

      {message && (
        <div className={`mt-4 p-2 rounded ${message.type === 'success' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
          {message.text}
        </div>
      )}
    </form>
  );
}
```

### Vue 3 Composition API

**components/DiscordForm.vue**:

```vue
<template>
  <form @submit.prevent="submit" class="discord-form">
    <h1>📊 Submit Entry</h1>

    <input
      v-model="formData.location"
      type="text"
      placeholder="Location"
      required
    />

    <textarea
      v-model="formData.data"
      placeholder="Data"
      required
    ></textarea>

    <input
      v-model="formData.source"
      type="text"
      placeholder="Source (optional)"
    />

    <select v-model="formData.priority">
      <option value="">No Priority</option>
      <option value="low">Low</option>
      <option value="normal">Normal</option>
      <option value="high">High</option>
      <option value="critical">Critical</option>
    </select>

    <button type="submit" :disabled="loading">
      {{ loading ? '⏳ Submitting...' : '📤 Submit' }}
    </button>

    <div v-if="message" :class="['message', message.type]">
      {{ message.text }}
    </div>
  </form>
</template>

<script setup>
import { reactive, ref } from 'vue';

const WEBHOOK_URL = import.meta.env.VITE_WEBHOOK_URL;

const formData = reactive({
  location: '',
  data: '',
  source: '',
  priority: ''
});

const loading = ref(false);
const message = ref(null);

const submit = async () => {
  loading.value = true;
  message.value = null;

  try {
    const response = await fetch(WEBHOOK_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        location: formData.location,
        data: formData.data,
        metadata: {
          source: formData.source,
          priority: formData.priority
        }
      })
    });

    const result = await response.json();

    if (result.success) {
      message.value = { type: 'success', text: 'Entry added!' };
      Object.assign(formData, { location: '', data: '', source: '', priority: '' });
    }
  } catch (error) {
    message.value = { type: 'error', text: error.message };
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
.discord-form {
  max-width: 500px;
  margin: 0 auto;
  padding: 20px;
}

input, textarea, select {
  width: 100%;
  padding: 12px;
  margin-bottom: 15px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
}

button {
  width: 100%;
  padding: 15px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: bold;
  cursor: pointer;
}

button:disabled {
  background: #ccc;
}

.message {
  padding: 15px;
  margin-top: 15px;
  border-radius: 8px;
}

.message.success {
  background: #d4edda;
  color: #155724;
}

.message.error {
  background: #f8d7da;
  color: #721c24;
}
</style>
```

### Svelte

**DiscordForm.svelte**:

```svelte
<script>
  import { browser } from '$app/environment';

  const WEBHOOK_URL = browser ? import.meta.env.VITE_WEBHOOK_URL : '';

  let formData = {
    location: '',
    data: '',
    source: '',
    priority: ''
  };

  let loading = false;
  let message = null;

  async function submit() {
    loading = true;
    message = null;

    try {
      const response = await fetch(WEBHOOK_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          location: formData.location,
          data: formData.data,
          metadata: {
            source: formData.source,
            priority: formData.priority
          }
        })
      });

      const result = await response.json();

      if (result.success) {
        message = { type: 'success', text: 'Entry added!' };
        formData = { location: '', data: '', source: '', priority: '' };
      }
    } catch (error) {
      message = { type: 'error', text: error.message };
    } finally {
      loading = false;
    }
  }
</script>

<form on:submit={submit} class="discord-form">
  <h1>📊 Submit Entry</h1>

  <input
    bind:value={formData.location}
    type="text"
    placeholder="Location"
    required
  />

  <textarea
    bind:value={formData.data}
    placeholder="Data"
    required
  ></textarea>

  <input
    bind:value={formData.source}
    type="text"
    placeholder="Source (optional)"
  />

  <select bind:value={formData.priority}>
    <option value="">No Priority</option>
    <option value="low">Low</option>
    <option value="normal">Normal</option>
    <option value="high">High</option>
    <option value="critical">Critical</option>
  </select>

  <button type="submit" disabled={loading}>
    {loading ? '⏳ Submitting...' : '📤 Submit'}
  </button>

  {#if message}
    <div class="message {message.type}">
      {message.text}
    </div>
  {/if}
</form>

<style>
  .discord-form {
    max-width: 500px;
    margin: 0 auto;
    padding: 20px;
  }

  input, textarea, select {
    width: 100%;
    padding: 12px;
    margin-bottom: 15px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
  }

  button {
    width: 100%;
    padding: 15px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: bold;
    cursor: pointer;
  }

  button:disabled {
    background: #ccc;
  }

  .message {
    padding: 15px;
    margin-top: 15px;
    border-radius: 8px;
  }

  .message.success {
    background: #d4edda;
    color: #155724;
  }

  .message.error {
    background: #f8d7da;
    color: #721c24;
  }
</style>
```

## WordPress Integration

Using a custom plugin or Contact Form 7:

```php
// In your theme's functions.php or custom plugin

add_action('wpcf7_before_send_mail', function($contact_form) {
  $submission = WPCF7_Submission::get_instance();

  if ($submission) {
    $posted_data = $submission->get_posted_data();

    $webhook_url = 'YOUR_WEBHOOK_URL';

    $payload = [
      'location' => $posted_data['location'],
      'data' => $posted_data['data'],
      'metadata' => [
        'source' => 'WordPress',
        'form_id' => $posted_data['_wpcf7_unit_tag']
      ]
    ];

    wp_remote_post($webhook_url, [
      'body' => json_encode($payload),
      'headers' => ['Content-Type' => 'application/json']
    ]);
  }
});
```

---

Choose the integration that matches your tech stack and needs!
