# IPv6 Dynamic DNS Bot

A robust Python-based bot that automatically updates IPv6 DNS records using the Cloudflare API when your server's public IPv6 address changes. This project was built following the requirements in `premise.md` to solve the problem of dynamic IPv6 prefix changes affecting server accessibility.

## 🚀 Features

- **Automatic IPv6 Detection**: Uses multiple fallback methods to detect your server's public IPv6 address
- **Cloudflare Integration**: Seamlessly updates DNS records via Cloudflare API
- **Multiple Deployment Options**: Supports systemd services, cron jobs, and user services
- **Comprehensive Testing**: Full test suite with unit tests, integration tests, and mocks (78% coverage)
- **Secure Configuration**: Environment-based configuration with sensitive data protection
- **Robust Error Handling**: Graceful error handling and logging
- **Modular Design**: Clean, maintainable, and extensible codebase
- **Production Ready**: Includes installation scripts, service files, and monitoring

## Requirements

- Python 3.8 or higher
- Cloudflare API key with DNS edit permissions
- Linux/Unix system (for deployment scripts)

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd ipv6-ddns-bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configuration

**Option A: Use the installation script (recommended)**
```bash
./scripts/install_generic.sh
```

**Option B: Manual setup**
```bash
cp env.example .env
nano .env
```

Configure your Cloudflare settings:

```env
CLOUDFLARE_API_KEY=your_api_key_here
CLOUDFLARE_ZONE_ID=your_zone_id_here
CLOUDFLARE_RECORD_ID=your_record_id_here  # Optional
SUBDOMAIN=subdomain
DOMAIN=example.com
CHECK_INTERVAL=60
LOG_LEVEL=INFO
```

### 3. Run Tests

```bash
make test
# or
python -m pytest tests/ -v
```

### 4. Run the Bot

```bash
# Run once
make run-once

# Run continuously
make run
```

## Installation

### Quick Installation (Recommended)

Use the generic installation script that works from any directory:

```bash
./scripts/install_generic.sh
```

### Development Installation

```bash
make install-dev
```

### System Installation

For production deployment:

```bash
sudo make install
```

### Cron Setup

For easy cron job setup:

```bash
./scripts/setup_cron.sh
```

This will:
- Install the bot to `/opt/ipv6-ddns-bot`
- Create a system user `ddns-bot`
- Set up configuration in `/etc/ipv6-ddns-bot/`
- Create systemd service, cron job, and user service
- Configure logging in `/var/log/ipv6-ddns-bot/`

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `CLOUDFLARE_API_KEY` | Yes | - | Your Cloudflare API key |
| `CLOUDFLARE_ZONE_ID` | Yes | - | Zone ID for your domain |
| `CLOUDFLARE_RECORD_ID` | No | - | Specific record ID to update |
| `SUBDOMAIN` | No | `placebo` | Subdomain to update |
| `DOMAIN` | No | `tuxforums.com` | Domain name |
| `CHECK_INTERVAL` | No | `60` | Check interval in seconds |
| `LOG_LEVEL` | No | `INFO` | Logging level |
| `TIMEOUT` | No | `30` | Request timeout in seconds |

### Getting Cloudflare Credentials

1. **API Key**: Go to [Cloudflare Dashboard](https://dash.cloudflare.com/profile/api-tokens)
   - Create a custom token with "Zone:Edit" permissions for your domain
   - Or use the Global API Key (less secure)

2. **Zone ID**: Found in your domain's overview page in Cloudflare Dashboard

3. **Record ID** (Optional): Found in the DNS records section, or let the bot find it automatically

## Deployment Options

### 1. Systemd Service (Recommended)

```bash
# Enable and start the service
sudo systemctl enable ipv6-ddns-bot
sudo systemctl start ipv6-ddns-bot

# Check status
sudo systemctl status ipv6-ddns-bot

# View logs
sudo journalctl -u ipv6-ddns-bot -f
```

### 2. Cron Job

The installation script automatically sets up a cron job that runs every minute:

```bash
# Check cron logs
tail -f /var/log/ipv6-ddns-bot/cron.log

# Manual cron run
sudo -u ddns-bot /opt/ipv6-ddns-bot/run_cron.sh
```

### 3. User Service

For running as a regular user:

```bash
# Enable and start user service
systemctl --user enable ipv6-ddns-bot
systemctl --user start ipv6-ddns-bot

# Check status
systemctl --user status ipv6-ddns-bot
```

## Usage

### Command Line Options

```bash
python -m src.main [OPTIONS]

Options:
  --once              Run the DDNS update once and exit
  --continuous        Run the DDNS bot continuously (default)
  --config PATH       Path to configuration file (.env format)
  --log-level LEVEL   Override log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
  --version           Show version information
  --help              Show help message
```

### Examples

```bash
# Run once with debug logging
python -m src.main --once --log-level DEBUG

# Run continuously with custom config
python -m src.main --continuous --config /path/to/.env

# Run with specific log level
python -m src.main --log-level WARNING
```

## Architecture

### Core Components

1. **IPv6Detector**: Detects public IPv6 addresses using multiple methods
2. **CloudflareClient**: Handles all Cloudflare API interactions
3. **Config**: Manages configuration and environment variables
4. **DDNSBot**: Main orchestrator implementing the core algorithm

### Algorithm

1. Detect server's public IPv6 address
2. Get current IPv6 address from Cloudflare DNS
3. Compare addresses and update if different
4. Repeat at configured intervals

### IPv6 Detection Methods

The bot uses multiple fallback methods for IPv6 detection:

1. **External Services**: 
   - `api64.ipify.org`
   - `ipv6.icanhazip.com`
   - `v6.ident.me`
   - `ipv6.whatismyip.akamai.com`

2. **Local Detection**: Socket-based local interface detection

## Testing

### Running Tests

```bash
# All tests
make test

# Unit tests only
make test-unit

# Integration tests only
make test-integration

# With coverage report
make test-coverage
```

### Test Structure

- `tests/unit/`: Unit tests for individual modules
- `tests/integration/`: Integration tests for complete workflows
- `tests/conftest.py`: Shared fixtures and test configuration

### Mock Testing

The test suite includes comprehensive mocking for:
- HTTP requests to IPv6 detection services
- Cloudflare API calls
- Socket operations
- Environment variables

## Development

### Setup Development Environment

```bash
# Create virtual environment
make venv

# Install development dependencies
make install-venv

# Run tests
make test-venv
```

### Code Quality

```bash
# Format code
make format

# Run linting
make lint

# Clean build artifacts
make clean
```

### Building Package

```bash
# Build package
make build

# Install locally
make install-local
```

## Security Considerations

- API keys are stored in environment variables, not in code
- Configuration files have restricted permissions (600)
- Service runs with minimal privileges
- No sensitive data in logs
- Input validation and sanitization

## Troubleshooting

### Common Issues

1. **IPv6 Detection Fails**
   - Check internet connectivity
   - Verify IPv6 is enabled on your system
   - Check firewall settings

2. **Cloudflare API Errors**
   - Verify API key permissions
   - Check zone ID is correct
   - Ensure domain is managed by Cloudflare

3. **Permission Errors**
   - Check file permissions
   - Verify service user has correct access
   - Check log directory permissions

### Debugging

```bash
# Enable debug logging
python -m src.main --log-level DEBUG

# Check service logs
sudo journalctl -u ipv6-ddns-bot -f

# Test configuration
python -c "from src.config import Config; print(Config.from_env())"
```

### Logs

- **System Service**: `journalctl -u ipv6-ddns-bot`
- **Cron Job**: `/var/log/ipv6-ddns-bot/cron.log`
- **User Service**: `journalctl --user -u ipv6-ddns-bot`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📚 Documentation

### Core Documentation
- **[Architecture](docs/ARCHITECTURE.md)** - System design and component overview
- **[API Reference](docs/API_REFERENCE.md)** - Complete API documentation
- **[Quick Reference](docs/QUICK_REFERENCE.md)** - Quick commands and current status

### Setup & Deployment
- **[Installation Guide](docs/INSTALLATION.md)** - Detailed installation instructions
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Production deployment methods
- **[Examples](docs/EXAMPLES.md)** - Usage examples and best practices

### Development & Support
- **[Development Guide](docs/DEVELOPMENT.md)** - Development setup and contributing
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[System Diagrams](docs/diagrams/system-architecture.md)** - Visual architecture diagrams
- **[Changelog](CHANGELOG.md)** - Version history and changes

## 🆘 Support

For issues and questions:
1. Check the [troubleshooting guide](docs/TROUBLESHOOTING.md)
2. Review the [examples](docs/EXAMPLES.md)
3. Check the [API reference](docs/API_REFERENCE.md)
4. Create an issue with detailed information

## 📋 Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history and changes.

### Version 1.0.0
- Initial release
- IPv6 detection with multiple fallback methods
- Cloudflare API integration
- Multiple deployment options
- Comprehensive test suite (78% coverage)
- Security best practices
- Complete documentation
