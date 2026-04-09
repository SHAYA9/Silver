#!/bin/bash
# Setup script for Silver Tier AI Employee

echo "🚀 Setting up Silver Tier AI Employee..."

# Create directories
echo "📁 Creating directory structure..."
mkdir -p AI_Employee_Vault/{Needs_Action,Plans,Done,Pending_Approval,Approved,Rejected,Logs,Accounting,Briefings,Active_Projects,In_Progress}
mkdir -p watchers
mkdir -p mcp_servers
mkdir -p drop

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "⚙️  Creating .env file..."
    cat > .env << EOF
# Gmail API
GMAIL_CREDENTIALS_PATH=./credentials.json

# Vault
VAULT_PATH=./AI_Employee_Vault

# WhatsApp
WHATSAPP_SESSION_PATH=./whatsapp_session

# LinkedIn
LINKEDIN_SESSION_PATH=./linkedin_session

# File drop folder
DROP_FOLDER=./drop
EOF
    echo "✓ .env file created. Update with your credentials."
fi

# Add .env to .gitignore
if [ -f .gitignore ]; then
    if ! grep -q ".env" .gitignore; then
        echo ".env" >> .gitignore
    fi
else
    echo ".env" > .gitignore
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update .env with your Gmail credentials path"
echo "2. Run: python orchestrator.py"
echo "3. Or set up scheduling: python scheduler.py"
echo ""
echo "For more info, see README.md"
