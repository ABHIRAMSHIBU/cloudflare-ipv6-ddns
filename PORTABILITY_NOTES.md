# Portability and Generic Configuration Notes

## Overview

This project has been made completely portable and generic. All hardcoded paths, usernames, and specific domain configurations have been removed or made configurable.

## Changes Made

### 1. Configuration Files

**env.example**
- Changed from `SUBDOMAIN=placebo` to `SUBDOMAIN=subdomain`
- Changed from `DOMAIN=tuxforums.com` to `DOMAIN=example.com`

**src/config.py**
- Updated default values to use generic examples
- `subdomain: str = "subdomain"`
- `domain: str = "example.com"`

### 2. Scripts Made Generic

**run_cron.sh**
- Now uses `SCRIPT_DIR` variable to determine project location
- No hardcoded paths to `/home/abhiram/projects/ddns`
- Works from any directory

**scripts/install_generic.sh**
- New generic installation script
- Automatically detects project directory
- Works from any location
- No hardcoded paths or usernames

**scripts/setup_cron.sh**
- New generic cron setup script
- Interactive cron schedule selection
- No hardcoded paths

### 3. Documentation Updated

**All documentation files** now use placeholders:
- `{PROJECT_DIR}` instead of `/home/abhiram/projects/ddns`
- `{USER}` instead of `abhiram`
- `{SUBDOMAIN}` and `{DOMAIN}` instead of specific values

**Files updated:**
- `docs/DEPLOYMENT.md`
- `docs/QUICK_REFERENCE.md`
- `docs/ARCHITECTURE.md`
- `README.md`

### 4. Test Files Updated

**tests/unit/test_config.py**
- Updated to expect generic default values
- `subdomain == "subdomain"`
- `domain == "example.com"`

## Usage Instructions

### For New Users

1. **Clone the repository anywhere:**
   ```bash
   git clone <repository-url>
   cd ipv6-ddns-bot
   ```

2. **Run the generic installation:**
   ```bash
   ./scripts/install_generic.sh
   ```

3. **Configure your settings:**
   ```bash
   nano .env
   # Edit with your actual Cloudflare credentials and domain
   ```

4. **Set up cron job:**
   ```bash
   ./scripts/setup_cron.sh
   ```

### For Existing Users

If you have an existing installation with hardcoded paths:

1. **Update your cron job:**
   ```bash
   # Remove old cron job
   crontab -r
   
   # Set up new generic cron job
   ./scripts/setup_cron.sh
   ```

2. **Update any scripts or documentation** that reference the old hardcoded paths.

## File Structure

The project now works with this structure:
```
{PROJECT_DIR}/
├── src/                    # Source code
├── venv/                   # Virtual environment
├── .env                    # Configuration file
├── run_cron.sh            # Generic cron script
├── cron.log               # Log file
├── requirements.txt       # Dependencies
├── scripts/
│   ├── install_generic.sh # Generic installation
│   ├── setup_cron.sh     # Generic cron setup
│   └── get_cloudflare_info.py
└── docs/                  # Documentation
```

## Benefits

1. **Portable**: Can be installed in any directory
2. **User-agnostic**: No hardcoded usernames
3. **Domain-agnostic**: No hardcoded domains
4. **Easy setup**: Generic installation scripts
5. **Maintainable**: No need to update paths when moving

## Migration from Hardcoded Setup

If you're migrating from a setup with hardcoded paths:

1. **Backup your configuration:**
   ```bash
   cp .env .env.backup
   ```

2. **Update cron job:**
   ```bash
   # Remove old cron job
   crontab -r
   
   # Set up new generic cron job
   ./scripts/setup_cron.sh
   ```

3. **Test the new setup:**
   ```bash
   python -m src.main --once
   ```

## Notes

- The project directory is automatically detected by scripts
- All paths are relative to the project directory
- No system-specific configurations are hardcoded
- Documentation uses placeholders for clarity
- Installation scripts work from any location
