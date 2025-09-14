# Quick Reference Guide

## Current Deployment Status

✅ **ACTIVE**: Crontab deployment running every minute
- **Cron Entry**: `* * * * * {PROJECT_DIR}/run_cron.sh`
- **Logs**: `{PROJECT_DIR}/cron.log`
- **Configuration**: `{PROJECT_DIR}/.env`

## Quick Commands

### Check Status
```bash
# View recent logs
tail -f {PROJECT_DIR}/cron.log

# Check cron job
crontab -l

# Test manually
cd {PROJECT_DIR} && source venv/bin/activate && python -m src.main --once
```

### Management
```bash
# Stop cron job
crontab -r

# Restart cron job
echo "* * * * * {PROJECT_DIR}/run_cron.sh" | crontab -

# Edit configuration
nano {PROJECT_DIR}/.env
```

### Monitoring
```bash
# Check for errors
grep ERROR {PROJECT_DIR}/cron.log

# Check last run time
stat {PROJECT_DIR}/cron.log

# Monitor in real-time
tail -f {PROJECT_DIR}/cron.log
```

## Configuration

### Current Settings
- **Domain**: `{SUBDOMAIN}.{DOMAIN}`
- **Check Interval**: Every minute
- **Log Level**: INFO
- **API**: Cloudflare (configured)

### Environment Variables
```bash
CLOUDFLARE_API_KEY=your_cloudflare_api_key_here
CLOUDFLARE_ZONE_ID=your_zone_id_here
CLOUDFLARE_RECORD_ID=your_record_id_here
SUBDOMAIN=subdomain
DOMAIN=example.com
CHECK_INTERVAL=60
LOG_LEVEL=INFO
```

## Troubleshooting

### Common Issues
1. **No logs**: Check cron service with `sudo systemctl status cron`
2. **Permission denied**: Run `chmod +x {PROJECT_DIR}/run_cron.sh`
3. **Configuration error**: Test with `python -c "from src.config import Config; print(Config.from_env())"`
4. **API error**: Check API key and permissions in Cloudflare dashboard

### Debug Mode
```bash
cd {PROJECT_DIR}
source venv/bin/activate
python -m src.main --once --log-level DEBUG
```

## File Locations

- **Project**: `{PROJECT_DIR}/`
- **Cron Script**: `{PROJECT_DIR}/run_cron.sh`
- **Logs**: `{PROJECT_DIR}/cron.log`
- **Config**: `{PROJECT_DIR}/.env`
- **Virtual Env**: `{PROJECT_DIR}/venv/`

## Documentation

- **Architecture**: `docs/ARCHITECTURE.md`
- **Deployment**: `docs/DEPLOYMENT.md`
- **API Reference**: `docs/API_REFERENCE.md`
- **Troubleshooting**: `docs/TROUBLESHOOTING.md`
- **Examples**: `docs/EXAMPLES.md`
- **Diagrams**: `docs/diagrams/system-architecture.md`
