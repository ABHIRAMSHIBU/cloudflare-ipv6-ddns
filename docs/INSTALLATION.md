# Installation Guide

This guide covers different installation methods for the IPv6 DDNS Bot.

## Prerequisites

- Python 3.8 or higher
- Linux/Unix system (for deployment scripts)
- Cloudflare account with API access
- Root or sudo access (for system installation)

## Installation Methods

### 1. Development Installation

For development and testing:

```bash
# Clone the repository
git clone <repository-url>
cd ddns

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Run tests
make test
```

### 2. System Installation (Recommended for Production)

For production deployment with automatic service management:

```bash
# Run the installation script as root
sudo ./scripts/install.sh
```

This will:
- Install the bot to `/opt/ipv6-ddns-bot`
- Create a system user `ddns-bot`
- Set up configuration in `/etc/ipv6-ddns-bot/`
- Create systemd service, cron job, and user service
- Configure logging in `/var/log/ipv6-ddns-bot/`

### 3. Manual Installation

For custom installations:

```bash
# Install Python dependencies
pip install requests python-dotenv

# Copy files to desired location
cp -r src/ /opt/ipv6-ddns-bot/
cp requirements.txt /opt/ipv6-ddns-bot/

# Create configuration directory
mkdir -p /etc/ipv6-ddns-bot
cp env.example /etc/ipv6-ddns-bot/.env

# Edit configuration
nano /etc/ipv6-ddns-bot/.env
```

## Configuration

### 1. Environment Variables

Create a `.env` file with your Cloudflare credentials:

```env
# Required
CLOUDFLARE_API_KEY=your_api_key_here
CLOUDFLARE_ZONE_ID=your_zone_id_here

# Optional
CLOUDFLARE_RECORD_ID=your_record_id_here
SUBDOMAIN=placebo
DOMAIN=tuxforums.com
CHECK_INTERVAL=60
LOG_LEVEL=INFO
TIMEOUT=30
```

### 2. Getting Cloudflare Credentials

#### API Key
1. Go to [Cloudflare Dashboard](https://dash.cloudflare.com/profile/api-tokens)
2. Create a custom token with "Zone:Edit" permissions for your domain
3. Or use the Global API Key (less secure)

#### Zone ID
1. Go to your domain's overview page in Cloudflare Dashboard
2. Find the Zone ID in the right sidebar

#### Record ID (Optional)
1. Go to DNS records section
2. Find your AAAA record and copy the ID
3. Or let the bot find it automatically

## Post-Installation

### 1. Configure the Bot

```bash
# Edit configuration
sudo nano /etc/ipv6-ddns-bot/.env

# Set proper permissions
sudo chown ddns-bot:ddns-bot /etc/ipv6-ddns-bot/.env
sudo chmod 600 /etc/ipv6-ddns-bot/.env
```

### 2. Test the Installation

```bash
# Test configuration
python -c "from src.config import Config; print(Config.from_env())"

# Run once to test
python -m src.main --once --log-level DEBUG
```

### 3. Start the Service

Choose one of the following deployment methods:

#### Systemd Service (Recommended)
```bash
sudo systemctl enable ipv6-ddns-bot
sudo systemctl start ipv6-ddns-bot
sudo systemctl status ipv6-ddns-bot
```

#### Cron Job
```bash
# Already configured by install script
# Runs every minute
tail -f /var/log/ipv6-ddns-bot/cron.log
```

#### User Service
```bash
systemctl --user enable ipv6-ddns-bot
systemctl --user start ipv6-ddns-bot
systemctl --user status ipv6-ddns-bot
```

## Verification

### 1. Check Service Status

```bash
# System service
sudo systemctl status ipv6-ddns-bot

# User service
systemctl --user status ipv6-ddns-bot

# Cron job
crontab -u ddns-bot -l
```

### 2. Check Logs

```bash
# System service logs
sudo journalctl -u ipv6-ddns-bot -f

# Cron job logs
tail -f /var/log/ipv6-ddns-bot/cron.log

# User service logs
journalctl --user -u ipv6-ddns-bot -f
```

### 3. Test DNS Resolution

```bash
# Check if DNS record is updated
nslookup placebo.tuxforums.com
dig AAAA placebo.tuxforums.com
```

## Troubleshooting

### Common Issues

1. **Permission Denied**
   ```bash
   sudo chown -R ddns-bot:ddns-bot /opt/ipv6-ddns-bot
   sudo chown ddns-bot:ddns-bot /etc/ipv6-ddns-bot/.env
   ```

2. **Configuration Not Found**
   ```bash
   # Check if .env file exists
   ls -la /etc/ipv6-ddns-bot/.env
   
   # Check permissions
   ls -la /etc/ipv6-ddns-bot/
   ```

3. **Service Won't Start**
   ```bash
   # Check service logs
   sudo journalctl -u ipv6-ddns-bot --no-pager
   
   # Test configuration
   sudo -u ddns-bot python -m src.main --once
   ```

4. **IPv6 Detection Fails**
   ```bash
   # Test IPv6 connectivity
   ping6 2001:4860:4860::8888
   
   # Check if IPv6 is enabled
   ip -6 addr show
   ```

### Debug Mode

Run in debug mode for detailed logging:

```bash
python -m src.main --once --log-level DEBUG
```

## Uninstallation

To remove the bot:

```bash
# Stop services
sudo systemctl stop ipv6-ddns-bot
sudo systemctl disable ipv6-ddns-bot

# Remove cron job
sudo crontab -u ddns-bot -r

# Remove files
sudo rm -rf /opt/ipv6-ddns-bot
sudo rm -rf /etc/ipv6-ddns-bot
sudo rm -rf /var/log/ipv6-ddns-bot

# Remove user
sudo userdel ddns-bot

# Remove systemd service
sudo rm /etc/systemd/system/ipv6-ddns-bot.service
sudo systemctl daemon-reload
```

## Security Considerations

- API keys are stored in environment variables, not in code
- Configuration files have restricted permissions (600)
- Service runs with minimal privileges
- No sensitive data in logs
- Input validation and sanitization
- Regular security updates recommended
