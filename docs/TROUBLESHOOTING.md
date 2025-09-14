# Troubleshooting Guide

This guide helps you diagnose and resolve common issues with the IPv6 DDNS Bot.

## Common Issues

### 1. IPv6 Detection Problems

#### Issue: "Failed to detect any valid IPv6 address"

**Symptoms:**
- Bot logs show "Failed to detect any valid IPv6 address"
- DNS records are not updated
- Bot exits with error

**Causes:**
- No IPv6 connectivity
- Firewall blocking outbound connections
- IPv6 services are down
- Network configuration issues

**Solutions:**

1. **Check IPv6 connectivity:**
   ```bash
   # Test IPv6 connectivity
   ping6 2001:4860:4860::8888
   
   # Check if IPv6 is enabled
   ip -6 addr show
   
   # Test with specific interface
   ping6 -I eth0 2001:4860:4860::8888
   ```

2. **Test IPv6 services manually:**
   ```bash
   # Test individual services
   curl -6 https://api64.ipify.org
   curl -6 https://ipv6.icanhazip.com
   curl -6 https://v6.ident.me
   ```

3. **Check firewall settings:**
   ```bash
   # Check if outbound connections are allowed
   iptables -L OUTPUT
   ip6tables -L OUTPUT
   
   # Allow outbound HTTPS (if needed)
   sudo iptables -A OUTPUT -p tcp --dport 443 -j ACCEPT
   sudo ip6tables -A OUTPUT -p tcp --dport 443 -j ACCEPT
   ```

4. **Debug IPv6 detection:**
   ```bash
   # Run with debug logging
   python -m src.main --once --log-level DEBUG
   ```

#### Issue: "IPv6 address is not valid"

**Symptoms:**
- Bot detects an address but considers it invalid
- Logs show "Invalid IPv6 address"

**Solutions:**

1. **Check address format:**
   ```bash
   # Test address validation
   python -c "
   from src.ipv6_detector import IPv6Detector
   detector = IPv6Detector()
   print(detector._is_valid_ipv6('2001:db8::1'))
   "
   ```

2. **Check for extra whitespace:**
   ```bash
   # Test with cleaned address
   python -c "
   addr = ' 2001:db8::1 \n'
   print(repr(addr.strip()))
   "
   ```

### 2. Cloudflare API Issues

#### Issue: "API error: Invalid API key"

**Symptoms:**
- Bot fails to connect to Cloudflare
- Logs show "Invalid API key"
- Initialization fails

**Solutions:**

1. **Verify API key:**
   ```bash
   # Test API key manually
   curl -X GET "https://api.cloudflare.com/client/v4/user/tokens/verify" \
        -H "Authorization: Bearer YOUR_API_KEY" \
        -H "Content-Type: application/json"
   ```

2. **Check API key permissions:**
   - Ensure the API key has "Zone:Edit" permissions
   - Verify the key is for the correct account
   - Check if the key has expired

3. **Test with different key:**
   ```bash
   # Create new API key in Cloudflare dashboard
   # Update .env file
   nano /etc/ipv6-ddns-bot/.env
   ```

#### Issue: "Zone not found"

**Symptoms:**
- Bot fails to find the zone
- Logs show "Zone not found"
- Connection test fails

**Solutions:**

1. **Verify zone ID:**
   ```bash
   # Get zone ID from Cloudflare dashboard
   # Check zone ID in configuration
   cat /etc/ipv6-ddns-bot/.env | grep ZONE_ID
   ```

2. **Test zone access:**
   ```bash
   # Test zone access with API
   curl -X GET "https://api.cloudflare.com/client/v4/zones/YOUR_ZONE_ID" \
        -H "Authorization: Bearer YOUR_API_KEY" \
        -H "Content-Type: application/json"
   ```

#### Issue: "Record not found"

**Symptoms:**
- Bot can't find the DNS record
- Logs show "Record not found"
- DNS record creation fails

**Solutions:**

1. **Check record exists:**
   ```bash
   # List all AAAA records
   curl -X GET "https://api.cloudflare.com/client/v4/zones/YOUR_ZONE_ID/dns_records?type=AAAA" \
        -H "Authorization: Bearer YOUR_API_KEY" \
        -H "Content-Type: application/json"
   ```

2. **Verify record name:**
   ```bash
   # Check full domain name
   python -c "
   from src.config import Config
   config = Config.from_env()
   print(f'Full domain: {config.full_domain}')
   "
   ```

3. **Create record manually:**
   - Go to Cloudflare DNS dashboard
   - Create AAAA record for your subdomain
   - Note the record ID

### 3. Configuration Issues

#### Issue: "Configuration validation failed"

**Symptoms:**
- Bot fails to start
- Logs show configuration errors
- Missing environment variables

**Solutions:**

1. **Check configuration file:**
   ```bash
   # Verify .env file exists
   ls -la /etc/ipv6-ddns-bot/.env
   
   # Check file permissions
   ls -la /etc/ipv6-ddns-bot/
   ```

2. **Validate configuration:**
   ```bash
   # Test configuration loading
   python -c "
   from src.config import Config
   try:
       config = Config.from_env()
       print('Configuration valid')
   except Exception as e:
       print(f'Configuration error: {e}')
   "
   ```

3. **Check required variables:**
   ```bash
   # Check environment variables
   cat /etc/ipv6-ddns-bot/.env | grep -E "API_KEY|ZONE_ID"
   ```

#### Issue: "Permission denied"

**Symptoms:**
- Bot can't read configuration
- Service fails to start
- File access errors

**Solutions:**

1. **Fix file permissions:**
   ```bash
   # Set correct ownership
   sudo chown ddns-bot:ddns-bot /etc/ipv6-ddns-bot/.env
   
   # Set correct permissions
   sudo chmod 600 /etc/ipv6-ddns-bot/.env
   ```

2. **Check service user:**
   ```bash
   # Verify user exists
   id ddns-bot
   
   # Check user groups
   groups ddns-bot
   ```

### 4. Service Issues

#### Issue: "Service failed to start"

**Symptoms:**
- systemd service fails
- Bot doesn't run automatically
- Service status shows "failed"

**Solutions:**

1. **Check service status:**
   ```bash
   # Check service status
   sudo systemctl status ipv6-ddns-bot
   
   # Check service logs
   sudo journalctl -u ipv6-ddns-bot --no-pager
   ```

2. **Test manual execution:**
   ```bash
   # Run as service user
   sudo -u ddns-bot python -m src.main --once
   ```

3. **Check service file:**
   ```bash
   # Verify service file
   cat /etc/systemd/system/ipv6-ddns-bot.service
   
   # Reload systemd
   sudo systemctl daemon-reload
   ```

#### Issue: "Cron job not running"

**Symptoms:**
- Cron job doesn't execute
- No log entries
- Manual execution works

**Solutions:**

1. **Check cron job:**
   ```bash
   # List cron jobs
   sudo crontab -u ddns-bot -l
   
   # Check cron logs
   tail -f /var/log/ipv6-ddns-bot/cron.log
   ```

2. **Test cron script:**
   ```bash
   # Test cron script manually
   sudo -u ddns-bot /opt/ipv6-ddns-bot/run_cron.sh
   ```

3. **Check cron service:**
   ```bash
   # Check if cron is running
   sudo systemctl status cron
   
   # Restart cron if needed
   sudo systemctl restart cron
   ```

### 5. DNS Update Issues

#### Issue: "DNS record not updating"

**Symptoms:**
- Bot runs but DNS doesn't change
- Old IPv6 address still in DNS
- No error messages

**Solutions:**

1. **Check DNS propagation:**
   ```bash
   # Check current DNS record
   nslookup placebo.tuxforums.com
   dig AAAA placebo.tuxforums.com
   
   # Check from different locations
   dig @8.8.8.8 AAAA placebo.tuxforums.com
   ```

2. **Verify record ID:**
   ```bash
   # Check if record ID is correct
   python -c "
   from src.cloudflare_client import CloudflareClient
   from src.config import Config
   config = Config.from_env()
   client = CloudflareClient(config.cloudflare_api_key, config.cloudflare_zone_id)
   records = client.get_dns_records('AAAA', config.full_domain)
   for record in records:
       print(f'ID: {record.id}, Name: {record.name}, Content: {record.content}')
   "
   ```

3. **Check TTL settings:**
   ```bash
   # Check TTL value
   dig AAAA placebo.tuxforums.com | grep TTL
   ```

#### Issue: "Update failed"

**Symptoms:**
- Bot logs show update failures
- Cloudflare API errors
- DNS record remains unchanged

**Solutions:**

1. **Check API limits:**
   - Verify API key has sufficient permissions
   - Check if rate limits are exceeded
   - Wait and retry

2. **Test API manually:**
   ```bash
   # Test record update
   curl -X PUT "https://api.cloudflare.com/client/v4/zones/YOUR_ZONE_ID/dns_records/YOUR_RECORD_ID" \
        -H "Authorization: Bearer YOUR_API_KEY" \
        -H "Content-Type: application/json" \
        -d '{"content":"2001:db8::1","ttl":1}'
   ```

3. **Check record type:**
   - Ensure record is AAAA type
   - Verify record is not proxied
   - Check if record is locked

## Debugging Commands

### General Debugging

```bash
# Run with debug logging
python -m src.main --once --log-level DEBUG

# Test configuration
python -c "from src.config import Config; print(Config.from_env())"

# Test IPv6 detection
python -c "from src.ipv6_detector import IPv6Detector; print(IPv6Detector().get_public_ipv6())"

# Test Cloudflare connection
python -c "from src.cloudflare_client import CloudflareClient; from src.config import Config; config = Config.from_env(); client = CloudflareClient(config.cloudflare_api_key, config.cloudflare_zone_id); print(client.test_connection())"
```

### Service Debugging

```bash
# Check service status
sudo systemctl status ipv6-ddns-bot

# View service logs
sudo journalctl -u ipv6-ddns-bot -f

# Check service configuration
sudo systemctl show ipv6-ddns-bot

# Test service manually
sudo -u ddns-bot python -m src.main --once
```

### Network Debugging

```bash
# Check IPv6 connectivity
ping6 2001:4860:4860::8888

# Check IPv6 routing
ip -6 route show

# Check IPv6 addresses
ip -6 addr show

# Test specific services
curl -6 https://api64.ipify.org
curl -6 https://ipv6.icanhazip.com
```

### DNS Debugging

```bash
# Check current DNS record
nslookup placebo.tuxforums.com
dig AAAA placebo.tuxforums.com

# Check from different DNS servers
dig @8.8.8.8 AAAA placebo.tuxforums.com
dig @1.1.1.1 AAAA placebo.tuxforums.com

# Check DNS propagation
dig +trace AAAA placebo.tuxforums.com
```

## Log Analysis

### Common Log Messages

**INFO Level:**
- "Successfully detected IPv6 address: 2001:db8::1"
- "Successfully updated DNS record to 2001:db8::1"
- "IPv6 address is up to date, no update needed"

**WARNING Level:**
- "Failed to get IPv6 from service: Connection timeout"
- "Using local IPv6 address: 2001:db8::1"
- "Update cycle took 65.2s, longer than interval 60s"

**ERROR Level:**
- "Failed to detect any valid IPv6 address"
- "Failed to connect to Cloudflare API"
- "Configuration validation failed"

### Log Locations

- **System Service:** `journalctl -u ipv6-ddns-bot`
- **Cron Job:** `/var/log/ipv6-ddns-bot/cron.log`
- **User Service:** `journalctl --user -u ipv6-ddns-bot`

## Performance Issues

### High CPU Usage

**Symptoms:**
- Bot uses excessive CPU
- System becomes slow
- High load average

**Solutions:**

1. **Increase check interval:**
   ```bash
   # Edit configuration
   nano /etc/ipv6-ddns-bot/.env
   # Set CHECK_INTERVAL=300  # 5 minutes
   ```

2. **Check for infinite loops:**
   - Review logs for repeated errors
   - Check if IPv6 detection is failing repeatedly
   - Verify Cloudflare API is responding

### Memory Issues

**Symptoms:**
- High memory usage
- Out of memory errors
- System swapping

**Solutions:**

1. **Check memory usage:**
   ```bash
   # Check bot memory usage
   ps aux | grep python
   
   # Check system memory
   free -h
   ```

2. **Restart service:**
   ```bash
   # Restart service
   sudo systemctl restart ipv6-ddns-bot
   ```

## Getting Help

### Before Asking for Help

1. Check this troubleshooting guide
2. Review the logs
3. Test the configuration
4. Verify network connectivity
5. Check Cloudflare API access

### Information to Provide

When asking for help, include:

1. **System Information:**
   - Operating system and version
   - Python version
   - Bot version

2. **Configuration:**
   - Relevant parts of .env file (without API keys)
   - Service configuration

3. **Logs:**
   - Relevant log entries
   - Error messages

4. **Steps Taken:**
   - What you've tried
   - What worked/didn't work

### Support Channels

- GitHub Issues: For bug reports and feature requests
- Documentation: Check the docs/ directory
- Community: For general questions and discussions
