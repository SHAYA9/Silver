# Silver Tier AI Employee - Quick Start Guide

**Setup Time:** 15 minutes
**Running Time:** Continuous (24/7 capable)

---

## Prerequisites

- Python 3.13+
- Node.js v24+ LTS (for Playwright MCP)
- Obsidian (already set up)
- Claude Code CLI

---

## Step 1: Install Dependencies

```bash
# Install Python packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install

# Verify installation
python --version
node --version
```

---

## Step 2: Configure Environment

Create/verify `.env` file:

```bash
# Vault
VAULT_PATH=./AI_Employee_Vault

# WhatsApp
WHATSAPP_SESSION_PATH=./whatsapp_session

# LinkedIn
LINKEDIN_SESSION_PATH=./linkedin_session

# File drop folder
DROP_FOLDER=./drop

# Notifications
NOTIFICATION_PATH=./notifications

# Development mode
DRY_RUN=false
```

---

## Step 3: Start the System

### Option A: Start Everything (Recommended)

```bash
# Start orchestrator (manages all watchers)
python orchestrator.py
```

This will automatically start:
- ✅ Notification Watcher
- ✅ WhatsApp Watcher
- ✅ File System Watcher
- ✅ Health monitoring

### Option B: Start Individual Watchers

```bash
# Terminal 1: Notification Watcher
python watchers/notification_watcher.py

# Terminal 2: WhatsApp Watcher
python watchers/whatsapp_watcher.py

# Terminal 3: File System Watcher
python watchers/filesystem_watcher.py
```

---

## Step 4: Set Up Scheduling

```bash
# Windows
python scheduler.py

# Linux/Mac
python scheduler.py
```

This creates scheduled tasks for:
- Daily morning briefing (8:00 AM)
- Weekly audit (Sunday 7:00 PM)
- Hourly inbox processing
- Hourly health checks

---

## Step 5: Test the System

### Test 1: Create a Notification

```bash
# Create notifications folder if it doesn't exist
mkdir notifications

# Create a test notification
cat > notifications/test.notification << 'EOF'
{
  "title": "Test Alert",
  "message": "This is a test notification",
  "priority": "high",
  "source": "test"
}
EOF
```

**Expected Result:**
- File appears in `/Needs_Action/NOTIFICATION_Test_Alert_*.md`

### Test 2: Process Items

```bash
# Run Claude Code to process items
claude code "Process all items in /Needs_Action and create plans"
```

**Expected Result:**
- Plan files created in `/Plans/`
- Items analyzed and categorized

### Test 3: Approval Workflow

```bash
# Check pending approvals
ls AI_Employee_Vault/Pending_Approval/

# Move to approved
mv AI_Employee_Vault/Pending_Approval/ACTION_*.md AI_Employee_Vault/Approved/
```

**Expected Result:**
- Approved items processed
- Files moved to `/Done/`

### Test 4: Health Check

```bash
python health_check.py
```

**Expected Result:**
```
Health Status: healthy
```

---

## Step 6: Monitor Dashboard

```bash
# View real-time status
cat AI_Employee_Vault/Dashboard.md

# Or open in Obsidian
# File → Open vault → AI_Employee_Vault
# Click Dashboard.md
```

---

## Daily Operations

### Morning

1. Open Obsidian vault
2. Check Dashboard.md for overnight activity
3. Review /Pending_Approval/ for items needing approval
4. Move approved items to /Approved/

### Throughout Day

1. Watchers automatically detect new items
2. Claude processes and creates plans
3. Review and approve as needed
4. System executes approved actions

### Evening

1. Review /Done/ folder for completed tasks
2. Check logs for any errors
3. Archive completed items if needed

---

## Common Tasks

### Add a New Notification

```bash
cat > notifications/urgent.notification << 'EOF'
{
  "title": "Client Follow-up",
  "message": "Client A needs invoice for February",
  "priority": "high",
  "source": "manual"
}
EOF
```

### Process WhatsApp Messages

1. WhatsApp Watcher automatically detects urgent messages
2. Creates action files in /Needs_Action/
3. Claude processes and creates plans
4. You approve and execute

### Generate Reports

```bash
# Morning briefing
python claude_briefing.py

# Weekly audit
python weekly_audit.py
```

### Check System Health

```bash
python health_check.py
```

---

## Troubleshooting

### Watchers Not Starting

```bash
# Check if processes are running
ps aux | grep watcher

# Check logs
tail -f AI_Employee_Vault/Logs/health_check.json

# Restart orchestrator
python orchestrator.py
```

### WhatsApp Watcher Issues

```bash
# First run requires QR code scan
# Run with headless=False to see browser
python watchers/whatsapp_watcher.py
# Scan QR code in browser
# Session saved to ./whatsapp_session
```

### Notification Files Not Processing

```bash
# Verify notification format
cat notifications/test.notification

# Check vault permissions
ls -la AI_Employee_Vault/Needs_Action/

# Manually trigger processing
python process_inbox.py
```

### Scheduling Not Working

```bash
# Windows: Run as Administrator
# Linux/Mac: Check crontab
crontab -l

# Verify Python path
which python3
```

---

## Security Reminders

⚠️ **IMPORTANT:**

1. **Never commit .env file** - Contains sensitive paths
2. **Rotate credentials monthly** - Keep tokens fresh
3. **Review logs weekly** - Check for unusual activity
4. **Approve all sensitive actions** - Don't auto-approve payments
5. **Keep dependencies updated** - Run `pip install --upgrade -r requirements.txt`

---

## Stopping the System

```bash
# Graceful shutdown
# Press Ctrl+C in orchestrator terminal

# Or kill processes
pkill -f orchestrator.py
pkill -f watcher
```

---

## Next Steps

### To Enhance Your System

1. **Add More Watchers**
   - Slack watcher
   - Calendar watcher
   - Database watcher

2. **Enable LinkedIn Posting** (with approval)
   - Uncomment in linkedin_poster.py
   - Ensure all posts require approval

3. **Add Custom MCP Servers**
   - Payment processing
   - Calendar integration
   - Slack integration

4. **Implement Ralph Wiggum Loop**
   - For autonomous multi-step tasks
   - See hackathon document for details

---

## Support

### Documentation
- README.md - Complete setup guide
- SILVER_TIER_SECURE_COMPLETE.md - This system's status
- Company_Handbook.md - Rules and guidelines
- Business_Goals.md - Objectives and metrics

### Logs
- AI_Employee_Vault/Logs/ - All audit logs
- health_check.json - System health history

### Debugging
- Check orchestrator output for errors
- Review watcher logs
- Verify file permissions
- Check network connectivity

---

## System Architecture

```
Watchers (Perception)
    ↓
Obsidian Vault (Memory)
    ↓
Claude Code (Reasoning)
    ↓
Approval Workflow (Safety)
    ↓
MCP Servers (Action)
    ↓
External Systems (Gmail, WhatsApp, etc.)
```

---

## Performance Tips

1. **Reduce check intervals** for faster response
   - Default: 60 seconds
   - Minimum: 10 seconds (uses more CPU)

2. **Archive old items** to keep vault fast
   - Move completed items to archive
   - Keep /Done/ folder clean

3. **Monitor disk space**
   - Logs grow over time
   - Archive old logs monthly

4. **Use process manager** for reliability
   - PM2: `pm2 start orchestrator.py`
   - Supervisord: Configure in supervisord.conf

---

## Success Indicators

✅ System is working if:
- Orchestrator starts without errors
- All watchers show "Starting..." messages
- New notifications create action files
- Claude Code processes items
- Approval workflow functions
- Health check shows "healthy"
- Dashboard updates regularly

---

## Ready to Go!

Your Silver Tier AI Employee is now ready to:
- ✅ Monitor multiple sources
- ✅ Process items autonomously
- ✅ Create action plans
- ✅ Request approvals
- ✅ Execute approved actions
- ✅ Generate reports
- ✅ Maintain audit logs

**Start with:** `python orchestrator.py`

**Monitor with:** Open `AI_Employee_Vault/Dashboard.md` in Obsidian

**Approve with:** Move files from `/Pending_Approval/` to `/Approved/`

---

**Status: 🟢 READY TO RUN**

Enjoy your AI Employee! 🚀
