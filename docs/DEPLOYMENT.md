# Deployment Guide

This guide covers different deployment methods for the IPv6 DDNS Bot.

## Current Deployment Status

✅ **Crontab Deployment - ACTIVE**
- **Schedule**: Every minute (`* * * * *`)
- **Script**: `{PROJECT_DIR}/run_cron.sh`
- **Logs**: `{PROJECT_DIR}/cron.log`
- **User**: `{USERNAME}`

## Deployment Methods

### 1. Crontab Deployment (Current - Active)

**Status**: ✅ Currently Active

**Configuration**:
```bash
# Current crontab entry
* * * * * {PROJECT_DIR}/run_cron.sh
```

**Management Commands**:
```bash
# View current crontab
crontab -l

# Edit crontab
crontab -e

# Remove crontab
crontab -r

# Check cron service status
sudo systemctl status cron
```

**Log Monitoring**:
```bash
# View recent logs
tail -f {PROJECT_DIR}/cron.log

# View all logs
cat {PROJECT_DIR}/cron.log

# Search for errors
grep ERROR {PROJECT_DIR}/cron.log
```

**Cron Script Details**:
- **Location**: `{PROJECT_DIR}/run_cron.sh`
- **Function**: Runs the bot once and logs output
- **Environment**: Activates virtual environment automatically
- **Logging**: Redirects all output to `cron.log`

### 2. Systemd Service Deployment (Alternative)

**Status**: Available but not active

**Setup**:
```bash
# Run installation script as root
sudo ./scripts/install.sh

# Enable and start service
sudo systemctl enable ipv6-ddns-bot
sudo systemctl start ipv6-ddns-bot

# Check status
sudo systemctl status ipv6-ddns-bot
```

**Management**:
```bash
# Start service
sudo systemctl start ipv6-ddns-bot

# Stop service
sudo systemctl stop ipv6-ddns-bot

# Restart service
sudo systemctl restart ipv6-ddns-bot

# View logs
sudo journalctl -u ipv6-ddns-bot -f
```

### 3. User Service Deployment (Alternative)

**Status**: Available but not active

**Setup**:
```bash
# Create user service directory
mkdir -p ~/.config/systemd/user

# Create service file
cat > ~/.config/systemd/user/ipv6-ddns-bot.service << 'EOF'
[Unit]
Description=IPv6 Dynamic DNS Bot (User Service)
After=network.target
Wants=network.target

[Service]
Type=simple
WorkingDirectory={PROJECT_DIR}
Environment=PYTHONPATH={PROJECT_DIR}
ExecStart={PROJECT_DIR}/venv/bin/python -m src.main --continuous
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=default.target
EOF

# Enable and start
systemctl --user daemon-reload
systemctl --user enable ipv6-ddns-bot
systemctl --user start ipv6-ddns-bot
```

**Management**:
```bash
# Start service
systemctl --user start ipv6-ddns-bot

# Stop service
systemctl --user stop ipv6-ddns-bot

# View logs
journalctl --user -u ipv6-ddns-bot -f
```

## Current Configuration

### Environment Variables
```bash
# Example .env configuration
CLOUDFLARE_API_KEY=your_cloudflare_api_key_here
CLOUDFLARE_ZONE_ID=your_zone_id_here
CLOUDFLARE_RECORD_ID=your_record_id_here
SUBDOMAIN=subdomain
DOMAIN=example.com
CHECK_INTERVAL=60
LOG_LEVEL=INFO
```

### File Structure
```
{PROJECT_DIR}/
├── src/                    # Source code
├── venv/                   # Virtual environment
├── .env                    # Configuration file
├── run_cron.sh            # Cron execution script
├── cron.log               # Cron execution logs
├── requirements.txt       # Dependencies
└── docs/                  # Documentation
```

## Monitoring and Maintenance

### 1. Log Monitoring

**Cron Logs**:
```bash
# Real-time monitoring
tail -f {PROJECT_DIR}/cron.log

# Check for errors
grep -i error {PROJECT_DIR}/cron.log

# Check recent activity
tail -n 50 {PROJECT_DIR}/cron.log
```

**Log Rotation** (Optional):
```bash
# Create logrotate configuration
sudo tee /etc/logrotate.d/ipv6-ddns-bot << 'EOF'
{PROJECT_DIR}/cron.log {
    daily
    missingok
    rotate 7
    compress
    notifempty
    create 644 {USER} {USER}
}
EOF
```

### 2. Health Checks

**Manual Testing**:
```bash
# Test bot manually
cd {PROJECT_DIR}
source venv/bin/activate
python -m src.main --once --log-level DEBUG

# Test configuration
python -c "from src.config import Config; print(Config.from_env())"

# Test IPv6 detection
python -c "from src.ipv6_detector import IPv6Detector; print(IPv6Detector().get_public_ipv6())"
```

**Automated Health Check Script**:
```bash
# Create health check script
cat > {PROJECT_DIR}/health_check.sh << 'EOF'
#!/bin/bash
# Health check for IPv6 DDNS Bot

LOG_FILE="{PROJECT_DIR}/cron.log"
PROJECT_DIR="{PROJECT_DIR}"

# Check if log file exists and is recent
if [ ! -f "$LOG_FILE" ]; then
    echo "ERROR: Log file not found"
    exit 1
fi

# Check if last run was within last 5 minutes
LAST_RUN=$(stat -c %Y "$LOG_FILE" 2>/dev/null || echo 0)
CURRENT_TIME=$(date +%s)
DIFF=$((CURRENT_TIME - LAST_RUN))

if [ $DIFF -gt 300 ]; then
    echo "WARNING: Last run was $((DIFF/60)) minutes ago"
fi

# Check for recent errors
ERROR_COUNT=$(grep -c "ERROR" "$LOG_FILE" 2>/dev/null || echo 0)
if [ $ERROR_COUNT -gt 0 ]; then
    echo "WARNING: $ERROR_COUNT errors found in logs"
fi

# Check if bot is working
cd "$PROJECT_DIR"
source venv/bin/activate
python -c "from src.config import Config; config = Config.from_env(); print('Config OK')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "ERROR: Configuration test failed"
    exit 1
fi

echo "Health check passed"
EOF

chmod +x {PROJECT_DIR}/health_check.sh
```

### 3. Maintenance Tasks

**Regular Maintenance**:
```bash
# Check cron job status
crontab -l

# Monitor disk usage
du -sh {PROJECT_DIR}/

# Check log file size
ls -lh {PROJECT_DIR}/cron.log

# Update dependencies (if needed)
cd {PROJECT_DIR}
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

**Log Cleanup**:
```bash
# Archive old logs
mv {PROJECT_DIR}/cron.log {PROJECT_DIR}/cron.log.$(date +%Y%m%d)

# Or truncate if too large
> {PROJECT_DIR}/cron.log
```

## Troubleshooting

### Common Issues

1. **Cron Job Not Running**:
   ```bash
   # Check cron service
   sudo systemctl status cron
   
   # Check cron logs
   sudo journalctl -u cron
   
   # Test cron script manually
   {PROJECT_DIR}/run_cron.sh
   ```

2. **Permission Issues**:
   ```bash
   # Check file permissions
   ls -la {PROJECT_DIR}/run_cron.sh
   
   # Fix permissions if needed
   chmod +x {PROJECT_DIR}/run_cron.sh
   ```

3. **Configuration Issues**:
   ```bash
   # Test configuration
   cd {PROJECT_DIR}
   source venv/bin/activate
   python -c "from src.config import Config; print(Config.from_env())"
   ```

4. **Network Issues**:
   ```bash
   # Test IPv6 connectivity
   ping6 2001:4860:4860::8888
   
   # Test Cloudflare API
   curl -H "Authorization: Bearer YOUR_API_KEY" \
        "https://api.cloudflare.com/client/v4/user/tokens/verify"
   ```

## Performance Monitoring

### Resource Usage
```bash
# Check memory usage
ps aux | grep python | grep ddns

# Check CPU usage
top -p $(pgrep -f "src.main")

# Check disk I/O
iotop -p $(pgrep -f "src.main")
```

### Network Monitoring
```bash
# Check network connections
netstat -tulpn | grep python

# Monitor DNS queries
tcpdump -i any port 53

# Check IPv6 connectivity
ip -6 route show
```

## Backup and Recovery

### Backup Configuration
```bash
# Backup configuration
cp {PROJECT_DIR}/.env {PROJECT_DIR}/.env.backup

# Backup entire project
tar -czf {PROJECT_DIR}-backup-$(date +%Y%m%d).tar.gz \
    -C {PROJECT_DIR} .
```

### Recovery
```bash
# Restore from backup
tar -xzf {PROJECT_DIR}-backup-YYYYMMDD.tar.gz -C {PROJECT_DIR}/

# Restore configuration
cp {PROJECT_DIR}/.env.backup {PROJECT_DIR}/.env
```

## Security Considerations

### File Permissions
```bash
# Set proper permissions
chmod 600 {PROJECT_DIR}/.env
chmod 755 {PROJECT_DIR}/run_cron.sh
chmod 644 {PROJECT_DIR}/cron.log
```

### API Key Security
- Never commit `.env` file to version control
- Regularly rotate API keys
- Monitor API usage in Cloudflare dashboard
- Use minimal required permissions

### Log Security
- Logs don't contain sensitive information
- Regular log rotation prevents disk space issues
- Monitor logs for suspicious activity
