# Usage Examples

This document provides practical examples of how to use the IPv6 DDNS Bot in different scenarios.

## Basic Usage

### Running Once

Update DNS record once and exit:

```bash
# Run with default configuration
python -m src.main --once

# Run with debug logging
python -m src.main --once --log-level DEBUG

# Run with custom config file
python -m src.main --once --config /path/to/.env
```

### Running Continuously

Run the bot continuously with automatic updates:

```bash
# Run continuously (default)
python -m src.main --continuous

# Run with custom log level
python -m src.main --continuous --log-level INFO

# Run with custom config
python -m src.main --continuous --config /custom/.env
```

## Configuration Examples

### Basic Configuration

Minimal configuration file (`.env`):

```env
CLOUDFLARE_API_KEY=your_api_key_here
CLOUDFLARE_ZONE_ID=your_zone_id_here
```

### Complete Configuration

Full configuration with all options:

```env
# Cloudflare API Configuration
CLOUDFLARE_API_KEY=your_api_key_here
CLOUDFLARE_ZONE_ID=your_zone_id_here
CLOUDFLARE_RECORD_ID=your_record_id_here

# DNS Configuration
SUBDOMAIN=myserver
DOMAIN=example.com

# Application Configuration
CHECK_INTERVAL=120
LOG_LEVEL=INFO
TIMEOUT=30
```

### Multiple Environments

#### Development Environment

```env
# Development settings
CLOUDFLARE_API_KEY=dev_api_key
CLOUDFLARE_ZONE_ID=dev_zone_id
SUBDOMAIN=dev-server
DOMAIN=example.com
CHECK_INTERVAL=300
LOG_LEVEL=DEBUG
```

#### Production Environment

```env
# Production settings
CLOUDFLARE_API_KEY=prod_api_key
CLOUDFLARE_ZONE_ID=prod_zone_id
SUBDOMAIN=server
DOMAIN=example.com
CHECK_INTERVAL=60
LOG_LEVEL=INFO
```

## Programmatic Usage

### Basic Bot Usage

```python
from src.config import Config
from src.ddns_bot import DDNSBot

# Load configuration from environment
config = Config.from_env()

# Create and initialize bot
bot = DDNSBot(config)
if bot.initialize():
    # Run once
    success = bot.run_once()
    if success:
        print("DNS update successful")
    else:
        print("DNS update failed")
```

### Custom Configuration

```python
from src.config import Config
from src.ddns_bot import DDNSBot

# Create custom configuration
config = Config(
    cloudflare_api_key="your_api_key",
    cloudflare_zone_id="your_zone_id",
    subdomain="myserver",
    domain="example.com",
    check_interval=120,
    log_level="DEBUG"
)

# Validate and use
if config.validate():
    bot = DDNSBot(config)
    bot.run_continuous()
```

### IPv6 Detection Only

```python
from src.ipv6_detector import IPv6Detector

# Create detector
detector = IPv6Detector(timeout=15)

# Get public IPv6
ipv6 = detector.get_public_ipv6()
if ipv6:
    print(f"Public IPv6: {ipv6}")
else:
    print("Failed to detect IPv6")

# Get all available IPv6 addresses
all_addresses = detector.get_all_ipv6_addresses()
print(f"All IPv6 addresses: {all_addresses}")
```

### Cloudflare API Only

```python
from src.cloudflare_client import CloudflareClient

# Create client
client = CloudflareClient("api_key", "zone_id")

# Test connection
if client.test_connection():
    print("Connected to Cloudflare")
    
    # Get all AAAA records
    records = client.get_dns_records("AAAA")
    for record in records:
        print(f"{record.name} -> {record.content}")
    
    # Update specific record
    success = client.update_dns_record("record_id", "2001:db8::1")
    if success:
        print("Record updated successfully")
```

## Deployment Examples

### Systemd Service

Create systemd service file:

```ini
[Unit]
Description=IPv6 Dynamic DNS Bot
After=network.target
Wants=network.target

[Service]
Type=simple
User=ddns-bot
Group=ddns-bot
WorkingDirectory=/opt/ipv6-ddns-bot
Environment=PYTHONPATH=/opt/ipv6-ddns-bot
ExecStart=/usr/bin/python3 -m src.main --continuous
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable ipv6-ddns-bot
sudo systemctl start ipv6-ddns-bot
sudo systemctl status ipv6-ddns-bot
```

### Cron Job

Create cron script:

```bash
#!/bin/bash
cd /opt/ipv6-ddns-bot
export PYTHONPATH=/opt/ipv6-ddns-bot
/usr/bin/python3 -m src.main --once >> /var/log/ipv6-ddns-bot/cron.log 2>&1
```

Add to crontab:

```bash
# Run every minute
* * * * * /opt/ipv6-ddns-bot/run_cron.sh

# Run every 5 minutes
*/5 * * * * /opt/ipv6-ddns-bot/run_cron.sh
```

### Docker Container

Dockerfile:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY src/ ./src/
COPY env.example .env

CMD ["python", "-m", "src.main", "--continuous"]
```

Docker Compose:

```yaml
version: '3.8'
services:
  ddns-bot:
    build: .
    environment:
      - CLOUDFLARE_API_KEY=${CLOUDFLARE_API_KEY}
      - CLOUDFLARE_ZONE_ID=${CLOUDFLARE_ZONE_ID}
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
```

## Monitoring Examples

### Log Monitoring

Monitor logs in real-time:

```bash
# System service logs
sudo journalctl -u ipv6-ddns-bot -f

# Cron job logs
tail -f /var/log/ipv6-ddns-bot/cron.log

# User service logs
journalctl --user -u ipv6-ddns-bot -f
```

### Status Checking

Check bot status:

```python
from src.ddns_bot import DDNSBot
from src.config import Config

config = Config.from_env()
bot = DDNSBot(config)

status = bot.get_status()
print(f"Running: {status['running']}")
print(f"Current IPv6: {status['current_ipv6']}")
print(f"Record ID: {status['record_id']}")
print(f"Full Domain: {status['full_domain']}")
```

### Health Check Script

```bash
#!/bin/bash
# health_check.sh

# Check if service is running
if systemctl is-active --quiet ipv6-ddns-bot; then
    echo "Service is running"
else
    echo "Service is not running"
    exit 1
fi

# Check recent logs for errors
if journalctl -u ipv6-ddns-bot --since "5 minutes ago" | grep -q "ERROR"; then
    echo "Recent errors found in logs"
    exit 1
fi

# Check DNS record
current_ip=$(dig +short AAAA placebo.tuxforums.com)
if [ -z "$current_ip" ]; then
    echo "DNS record not found"
    exit 1
fi

echo "Health check passed"
```

## Advanced Examples

### Custom IPv6 Detection

```python
from src.ipv6_detector import IPv6Detector

class CustomIPv6Detector(IPv6Detector):
    def __init__(self, custom_services=None):
        super().__init__()
        if custom_services:
            self.ipv6_services = custom_services
    
    def get_public_ipv6(self):
        # Add custom logic before calling parent method
        print("Using custom IPv6 detection")
        return super().get_public_ipv6()

# Use custom detector
detector = CustomIPv6Detector([
    "https://api64.ipify.org",
    "https://custom-service.com/ipv6"
])
ipv6 = detector.get_public_ipv6()
```

### Custom Error Handling

```python
import logging
from src.ddns_bot import DDNSBot
from src.config import Config

# Setup custom logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/ipv6-ddns-bot/custom.log'),
        logging.StreamHandler()
    ]
)

config = Config.from_env()
bot = DDNSBot(config)

try:
    if bot.initialize():
        bot.run_continuous()
except KeyboardInterrupt:
    logging.info("Bot stopped by user")
except Exception as e:
    logging.error(f"Bot failed: {e}")
    # Send alert or notification
```

### Multiple Domains

```python
from src.config import Config
from src.ddns_bot import DDNSBot

# Configuration for multiple domains
domains = [
    {"subdomain": "server1", "domain": "example.com"},
    {"subdomain": "server2", "domain": "example.com"},
    {"subdomain": "api", "domain": "mydomain.com"}
]

for domain_config in domains:
    config = Config(
        cloudflare_api_key="your_api_key",
        cloudflare_zone_id="your_zone_id",
        subdomain=domain_config["subdomain"],
        domain=domain_config["domain"]
    )
    
    bot = DDNSBot(config)
    if bot.initialize():
        success = bot.run_once()
        print(f"Updated {domain_config['subdomain']}.{domain_config['domain']}: {success}")
```

### Scheduled Updates

```python
import schedule
import time
from src.ddns_bot import DDNSBot
from src.config import Config

config = Config.from_env()
bot = DDNSBot(config)

def update_dns():
    if bot.initialize():
        success = bot.run_once()
        print(f"DNS update: {'Success' if success else 'Failed'}")

# Schedule updates
schedule.every(5).minutes.do(update_dns)

# Run scheduler
while True:
    schedule.run_pending()
    time.sleep(1)
```

## Testing Examples

### Unit Test Example

```python
import pytest
from unittest.mock import Mock, patch
from src.ipv6_detector import IPv6Detector

def test_ipv6_detection():
    detector = IPv6Detector()
    
    with patch('requests.get') as mock_get:
        mock_response = Mock()
        mock_response.text = "2001:db8::1\n"
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = detector.get_public_ipv6()
        assert result == "2001:db8::1"
```

### Integration Test Example

```python
import pytest
from unittest.mock import Mock, patch
from src.ddns_bot import DDNSBot
from src.config import Config

def test_complete_workflow():
    config = Config(
        cloudflare_api_key="test_key",
        cloudflare_zone_id="test_zone",
        subdomain="test",
        domain="example.com"
    )
    
    with patch('src.ddns_bot.CloudflareClient') as mock_client_class:
        mock_client = Mock()
        mock_client.test_connection.return_value = True
        mock_client.get_dns_record_by_id.return_value = Mock(
            name="test.example.com",
            content="2001:db8::1"
        )
        mock_client.update_dns_record.return_value = True
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(config)
        result = bot.run_once()
        assert result == True
```

## Troubleshooting Examples

### Debug Configuration

```python
from src.config import Config

try:
    config = Config.from_env()
    print("Configuration loaded successfully")
    print(f"Subdomain: {config.subdomain}")
    print(f"Domain: {config.domain}")
    print(f"Full domain: {config.full_domain}")
    print(f"Check interval: {config.check_interval}")
except Exception as e:
    print(f"Configuration error: {e}")
```

### Test IPv6 Detection

```python
from src.ipv6_detector import IPv6Detector

detector = IPv6Detector()

# Test individual services
for service in detector.ipv6_services:
    try:
        result = detector._get_ipv6_from_service(service)
        print(f"{service}: {result}")
    except Exception as e:
        print(f"{service}: Error - {e}")

# Test overall detection
ipv6 = detector.get_public_ipv6()
print(f"Final result: {ipv6}")
```

### Test Cloudflare Connection

```python
from src.cloudflare_client import CloudflareClient
from src.config import Config

config = Config.from_env()
client = CloudflareClient(config.cloudflare_api_key, config.cloudflare_zone_id)

# Test connection
if client.test_connection():
    print("Cloudflare connection successful")
    
    # Test getting records
    records = client.get_dns_records("AAAA")
    print(f"Found {len(records)} AAAA records")
    for record in records:
        print(f"  {record.name} -> {record.content}")
else:
    print("Cloudflare connection failed")
```
