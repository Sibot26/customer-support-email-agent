# Web UI Guide

The Customer Support Email Agent includes a complete web-based testing and inbox management system.

## Overview

Two pages accessible via your browser:

1. **Mock Email Tester** (`/`) — Test the agent with sample or custom emails
2. **Inbox** (`/inbox.html`) — View all processed emails and agent outputs

## Mock Email Tester (`/`)

### Purpose
Quickly test how the agent classifies and responds to customer emails.

### Layout

**Left Panel: Email Form**
- Custom email form with three fields
- 5 quick-fill template buttons for common scenarios
- "Process Email" submit button

**Right Panel: Agent Response**
- Real-time display of classification and response
- Shows category, priority, and review flag
- Displays draft response and agent reasoning

### Features

#### Quick Templates

Click any template to auto-fill the form:

| Template | Use Case | Email Category |
|----------|----------|---|
| 💰 Billing | Duplicate charges, invoice issues | `billing` |
| 🔄 Refund | Product returns, refund requests | `refund` |
| 🔧 Technical | App crashes, performance issues | `technical` |
| 😡 Complaint | Service quality, poor support | `complaint` |
| ❓ General | Account questions, general inquiry | `general` |

#### Custom Form Fields

1. **Sender Email** (required)
   - Any email address (validated format)
   - Example: `customer@example.com`

2. **Subject** (required)
   - Email subject line (any text)
   - Example: "I was charged twice"

3. **Body** (required)
   - Email body/content (any length)
   - Can be multiple paragraphs

#### Processing

1. Fill form or select template
2. Click "Process Email" button
3. Spinning loader appears while processing
4. Results appear in right panel

#### Response Display

Once processed, see:

**Classification Section**
- **Category** (badge): Which category the email belongs to
  - `billing` (light blue)
  - `technical` (teal)
  - `refund` (green)
  - `complaint` (red)
  - `general` (gray)
  - `unknown` (default)

- **Priority** (badge): How urgent the email is
  - `low` (green)
  - `medium` (yellow)
  - `high` (red)
  - `urgent` (bright red)

- **Review Required** (badge): Does this need human review?
  - `yes` (red) — Urgent or complaint emails
  - `no` (green) — Can be auto-handled

**Draft Response Section**
- LLM-generated reply to the customer
- Takes classification and knowledge base context into account
- Professional and contextual

**Reasoning Section**
- Explains WHY the email was classified that way
- Shows which category matched and why
- Helps understand agent decision-making

#### Error Handling

If processing fails:
- Error message appears in red
- Specific error details shown
- Can retry after fixing form

#### Next Steps

After processing:
- Email automatically saved to database
- "View in Inbox" button to see it immediately
- All email history preserved

---

## Inbox (`/inbox.html`)

### Purpose
View all processed emails with complete agent outputs and manage email history.

### Layout

**Left Panel: Email List**
- Shows all emails sorted by newest first
- Each email item displays:
  - Sender name/email
  - Subject line
  - Category badge
  - Priority badge
  - Timestamp

**Right Panel: Email Details**
- Full email content
- Complete agent output
- All agent metadata (category, priority, reasoning, context)
- Delete functionality

### Features

#### Email List

**Viewing**
- Scroll through all processed emails
- Email count shown at top
- Automatically refreshes every 10 seconds
- Click any email to view details

**Email Item Display**
- **Sender**: Customer email address (bold)
- **Subject**: Email subject line (gray, truncated if long)
- **Date/Time**: When email was processed (small gray text)
- **Category Badge**: Color-coded category
- **Priority Badge**: Color-coded priority

**Empty State**
- "No emails yet" message if inbox is empty
- Link to tester page to create first email

#### Email Details

**Header**
- Full email subject
- Delete button (with confirmation)

**Metadata Section**
- **From**: Sender email address
- **Date**: Full timestamp of processing
- **Message ID**: Unique identifier (clickable to copy)

**Email Body**
- Full customer email content
- Plain text format
- Preserves line breaks and formatting

**Agent Output Section**

All results from the LLM agent:

1. **Classification**
   - Category (badge with color)
   - Priority (badge with color)
   - Review Required (yes/no badge)

2. **Draft Response**
   - Complete LLM-generated reply
   - Ready to send or review
   - Takes knowledge base context into account

3. **Reasoning**
   - Explanation of classification
   - Why this category/priority was chosen
   - Shows agent's decision logic

4. **Retrieved Context** (if available)
   - Document chunks from knowledge base
   - Used to generate response
   - Shows which KB documents were relevant

#### Interaction

**Selecting an Email**
- Click on an email in the list
- Email becomes highlighted
- Details appear in right panel
- Can select different emails to compare

**Deleting an Email**
- Click "Delete" button in email header
- Confirmation dialog appears
- On confirmation, email removed from database
- Inbox refreshes automatically

**Auto-Refresh**
- Page automatically updates every 10 seconds
- Useful if processing emails in background
- Shows new emails as they arrive

#### Status Indicators

**Processing Status**
- While agent processes email: "Processing agent response..."
- After processing: Full agent output shown
- If error: Error message with details

---

## Database Storage

### Location
`data/emails.db` — SQLite database created automatically on first run

### Tables

**emails**
- Stores all incoming emails
- Fields: id, message_id, sender, subject, body, created_at
- One record per email

**agent_outputs**
- Stores agent classification and response
- Fields: message_id, category, priority, draft_response, requires_human_review, reasoning, context
- One record per processed email

### Persistence
- Data persists across server restarts
- Can access historical data anytime
- Delete from UI removes from database

---

## API Endpoints

All API endpoints are automatically called by the UI, but you can use them directly:

### Email Processing
```
POST /api/v1/email/process

{
  "sender": "customer@example.com",
  "subject": "Issue with billing",
  "body": "I was charged twice...",
  "message_id": "optional-id"  // auto-generated if not provided
}

Response:
{
  "message_id": "msg-abc123...",
  "category": "billing",
  "priority": "high",
  "draft_response": "Dear customer...",
  "requires_human_review": false,
  "reasoning": "Duplicate charge..."
}
```

### Get Inbox
```
GET /api/v1/inbox

Response:
{
  "emails": [
    {
      "id": 1,
      "message_id": "msg-abc123...",
      "sender": "customer@example.com",
      "subject": "Issue with billing",
      "body": "...",
      "created_at": "2026-03-31T10:30:00",
      "category": "billing",
      "priority": "high",
      "requires_human_review": false,
      "reasoning": "..."
    },
    ...
  ],
  "total": 42
}
```

### Get Email Detail
```
GET /api/v1/inbox/{message_id}

Response:
{
  "id": 1,
  "message_id": "msg-abc123...",
  "sender": "customer@example.com",
  "subject": "Issue with billing",
  "body": "...",
  "created_at": "2026-03-31T10:30:00",
  "category": "billing",
  "priority": "high",
  "draft_response": "Dear customer...",
  "requires_human_review": false,
  "reasoning": "...",
  "context": "...",
  "processed_at": "2026-03-31T10:30:05"
}
```

### Delete Email
```
DELETE /api/v1/inbox/{message_id}

Response:
{
  "status": "deleted",
  "message_id": "msg-abc123..."
}
```

### Get Mock Emails
```
GET /api/v1/mock-emails/list

Response:
[
  {
    "id": "billing-duplicate",
    "label": "Billing: Duplicate Charge",
    "sender": "john.doe@example.com",
    "subject": "I was charged twice this month",
    "body": "Hello, I noticed two identical charges..."
  },
  ...
]
```

---

## Styling & Customization

### CSS File
`static/css/style.css` — All styles for both pages

### Color Scheme
- Primary: `#0066cc` (blue)
- Success: `#28a745` (green)
- Danger: `#dc3545` (red)
- Warning: `#ffc107` (yellow)
- Info: `#17a2b8` (cyan)

### Responsive Design
- Works on desktop and tablet
- Mobile view available (single column)
- Flexible layout adapts to screen size

### Customization Tips

To change theme colors, edit CSS variables in `static/css/style.css`:
```css
:root {
    --primary-color: #0066cc;      /* Change main color */
    --success-color: #28a745;      /* Change success color */
    --danger-color: #dc3545;       /* Change danger color */
    /* ... etc ... */
}
```

---

## Troubleshooting

### "Failed to load inbox"
- Check server is running
- Check browser console for errors
- Server logs will show API errors

### Email not appearing after processing
- Wait 1-2 seconds for processing
- Check if error message appeared
- Reload page to force refresh

### Can't find mock emails dropdown
- Refresh page to reload templates
- Check API endpoint returns data
- Check browser console for errors

### Database file grows too large
- Delete old emails from inbox
- Or manually clear `data/emails.db`
- Will be recreated on next run

### Slow page loads
- More emails = slower list rendering
- Archive old emails (delete from UI)
- Consider larger monitor for better layout

---

## Tips & Tricks

1. **Batch Testing**: Open tester in one tab, inbox in another for instant feedback
2. **Template Comparison**: Test same template multiple times to check consistency
3. **Quick Navigation**: Use keyboard to navigate between fields (Tab key)
4. **Copy Message ID**: Click the message ID in detail view to copy to clipboard
5. **Monitor in Real-Time**: Leave inbox open, it auto-refreshes every 10 seconds

---

## Browser Compatibility

- Chrome/Edge: Full support
- Firefox: Full support
- Safari: Full support
- Mobile browsers: Supported (single column layout)

Minimum browser versions:
- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 15+
