#!/bin/bash
# Generic installation script for IPv6 DDNS Bot
# This script can be run from any directory and will install the bot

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

echo -e "${BLUE}IPv6 DDNS Bot Installation Script${NC}"
echo "=================================="
echo ""

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   echo -e "${RED}This script should not be run as root for security reasons.${NC}"
   echo "Please run as a regular user. The script will use sudo when needed."
   exit 1
fi

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 is required but not installed.${NC}"
    echo "Please install Python 3.8 or higher and try again."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo -e "${RED}Python 3.8 or higher is required. Found: $PYTHON_VERSION${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"

# Check if virtual environment exists
if [ ! -d "$PROJECT_DIR/venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv "$PROJECT_DIR/venv"
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source "$PROJECT_DIR/venv/bin/activate"

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install --upgrade pip
pip install -r "$PROJECT_DIR/requirements.txt"
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Check if .env file exists
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    cp "$PROJECT_DIR/env.example" "$PROJECT_DIR/.env"
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}Please edit $PROJECT_DIR/.env with your configuration${NC}"
fi

# Make scripts executable
chmod +x "$PROJECT_DIR/run_cron.sh"
chmod +x "$PROJECT_DIR/scripts/get_cloudflare_info.py"

echo -e "${GREEN}✓ Scripts made executable${NC}"

# Test the installation
echo -e "${YELLOW}Testing installation...${NC}"
cd "$PROJECT_DIR"
python -c "from src.config import Config; print('Configuration test passed')" 2>/dev/null || {
    echo -e "${RED}Configuration test failed. Please check your .env file.${NC}"
    exit 1
}

echo -e "${GREEN}✓ Installation test passed${NC}"

echo ""
echo -e "${GREEN}Installation completed successfully!${NC}"
echo ""
echo "Next steps:"
echo "1. Edit $PROJECT_DIR/.env with your Cloudflare credentials"
echo "2. Run: python -m src.main --once (to test)"
echo "3. Set up cron job or systemd service for continuous operation"
echo ""
echo "For more information, see:"
echo "- docs/INSTALLATION.md - Detailed installation guide"
echo "- docs/QUICK_REFERENCE.md - Quick commands and status"
echo "- docs/DEPLOYMENT.md - Deployment options"
echo ""
echo "Project directory: $PROJECT_DIR"
