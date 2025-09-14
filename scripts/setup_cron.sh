#!/bin/bash
# Generic cron setup script for IPv6 DDNS Bot

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo -e "${BLUE}IPv6 DDNS Bot - Cron Setup${NC}"
echo "============================="
echo ""

# Check if .env file exists
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo -e "${RED}Configuration file not found: $PROJECT_DIR/.env${NC}"
    echo "Please run the installation script first or create the .env file manually."
    exit 1
fi

# Test the bot before setting up cron
echo -e "${YELLOW}Testing bot configuration...${NC}"
cd "$PROJECT_DIR"
source venv/bin/activate
python -c "from src.config import Config; print('Configuration test passed')" 2>/dev/null || {
    echo -e "${RED}Configuration test failed. Please check your .env file.${NC}"
    exit 1
}

# Test the cron script
echo -e "${YELLOW}Testing cron script...${NC}"
"$PROJECT_DIR/run_cron.sh" > /dev/null 2>&1 || {
    echo -e "${RED}Cron script test failed. Please check the installation.${NC}"
    exit 1
}

echo -e "${GREEN}✓ Bot configuration and cron script are working${NC}"

# Get cron schedule from user
echo ""
echo "Cron Schedule Options:"
echo "1. Every minute (recommended for testing)"
echo "2. Every 5 minutes"
echo "3. Every 10 minutes"
echo "4. Every 15 minutes"
echo "5. Every 30 minutes"
echo "6. Every hour"
echo "7. Custom schedule"
echo ""

read -p "Select schedule (1-7): " choice

case $choice in
    1)
        CRON_SCHEDULE="* * * * *"
        DESCRIPTION="every minute"
        ;;
    2)
        CRON_SCHEDULE="*/5 * * * *"
        DESCRIPTION="every 5 minutes"
        ;;
    3)
        CRON_SCHEDULE="*/10 * * * *"
        DESCRIPTION="every 10 minutes"
        ;;
    4)
        CRON_SCHEDULE="*/15 * * * *"
        DESCRIPTION="every 15 minutes"
        ;;
    5)
        CRON_SCHEDULE="*/30 * * * *"
        DESCRIPTION="every 30 minutes"
        ;;
    6)
        CRON_SCHEDULE="0 * * * *"
        DESCRIPTION="every hour"
        ;;
    7)
        echo "Enter custom cron schedule (e.g., '*/5 * * * *' for every 5 minutes):"
        read -p "Schedule: " CRON_SCHEDULE
        DESCRIPTION="custom schedule: $CRON_SCHEDULE"
        ;;
    *)
        echo -e "${RED}Invalid choice. Using default: every minute${NC}"
        CRON_SCHEDULE="* * * * *"
        DESCRIPTION="every minute"
        ;;
esac

# Create cron entry
CRON_ENTRY="$CRON_SCHEDULE $PROJECT_DIR/run_cron.sh"

echo ""
echo -e "${YELLOW}Setting up cron job...${NC}"
echo "Schedule: $DESCRIPTION"
echo "Command: $CRON_ENTRY"
echo ""

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "$PROJECT_DIR/run_cron.sh"; then
    echo -e "${YELLOW}Existing cron job found. Updating...${NC}"
    # Remove existing entry
    crontab -l 2>/dev/null | grep -v "$PROJECT_DIR/run_cron.sh" | crontab -
fi

# Add new cron entry
(crontab -l 2>/dev/null; echo "# IPv6 DDNS Bot - runs $DESCRIPTION"; echo "$CRON_ENTRY") | crontab -

echo -e "${GREEN}✓ Cron job installed successfully${NC}"

# Show current crontab
echo ""
echo "Current crontab entries:"
echo "======================="
crontab -l

echo ""
echo -e "${GREEN}Setup completed!${NC}"
echo ""
echo "The bot will now run $DESCRIPTION."
echo ""
echo "Useful commands:"
echo "- View logs: tail -f $PROJECT_DIR/cron.log"
echo "- Check cron status: crontab -l"
echo "- Test manually: cd $PROJECT_DIR && source venv/bin/activate && python -m src.main --once"
echo "- Remove cron job: crontab -e (then delete the IPv6 DDNS Bot line)"
echo ""
echo "Log file: $PROJECT_DIR/cron.log"
