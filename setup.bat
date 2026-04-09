@echo off
REM Setup script for Silver Tier AI Employee (Windows)

echo.
echo 🚀 Setting up Silver Tier AI Employee...
echo.

REM Create directories
echo 📁 Creating directory structure...
if not exist "AI_Employee_Vault" mkdir AI_Employee_Vault
if not exist "AI_Employee_Vault\Needs_Action" mkdir AI_Employee_Vault\Needs_Action
if not exist "AI_Employee_Vault\Plans" mkdir AI_Employee_Vault\Plans
if not exist "AI_Employee_Vault\Done" mkdir AI_Employee_Vault\Done
if not exist "AI_Employee_Vault\Pending_Approval" mkdir AI_Employee_Vault\Pending_Approval
if not exist "AI_Employee_Vault\Approved" mkdir AI_Employee_Vault\Approved
if not exist "AI_Employee_Vault\Rejected" mkdir AI_Employee_Vault\Rejected
if not exist "AI_Employee_Vault\Logs" mkdir AI_Employee_Vault\Logs
if not exist "AI_Employee_Vault\Accounting" mkdir AI_Employee_Vault\Accounting
if not exist "AI_Employee_Vault\Briefings" mkdir AI_Employee_Vault\Briefings
if not exist "AI_Employee_Vault\Active_Projects" mkdir AI_Employee_Vault\Active_Projects
if not exist "AI_Employee_Vault\In_Progress" mkdir AI_Employee_Vault\In_Progress
if not exist "watchers" mkdir watchers
if not exist "mcp_servers" mkdir mcp_servers
if not exist "drop" mkdir drop

REM Install Python dependencies
echo.
echo 📦 Installing Python dependencies...
pip install -r requirements.txt

REM Install Playwright browsers
echo.
echo 🌐 Installing Playwright browsers...
playwright install

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo.
    echo ⚙️  Creating .env file...
    (
        echo # Gmail API
        echo GMAIL_CREDENTIALS_PATH=./credentials.json
        echo.
        echo # Vault
        echo VAULT_PATH=./AI_Employee_Vault
        echo.
        echo # WhatsApp
        echo WHATSAPP_SESSION_PATH=./whatsapp_session
        echo.
        echo # LinkedIn
        echo LINKEDIN_SESSION_PATH=./linkedin_session
        echo.
        echo # File drop folder
        echo DROP_FOLDER=./drop
    ) > .env
    echo ✓ .env file created. Update with your credentials.
)

REM Add .env to .gitignore
if exist ".gitignore" (
    findstr /M ".env" .gitignore >nul
    if errorlevel 1 (
        echo .env >> .gitignore
    )
) else (
    echo .env > .gitignore
)

echo.
echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Update .env with your Gmail credentials path
echo 2. Run: python orchestrator.py
echo 3. Or set up scheduling: python scheduler.py
echo.
echo For more info, see README.md
echo.
pause
