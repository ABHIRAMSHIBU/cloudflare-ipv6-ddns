# API Reference

This document provides detailed information about the IPv6 DDNS Bot's modules and their APIs.

## Core Modules

### IPv6Detector

The `IPv6Detector` class handles detection of the server's public IPv6 address.

#### Constructor

```python
IPv6Detector(timeout: int = 10)
```

**Parameters:**
- `timeout` (int): Request timeout in seconds (default: 10)

#### Methods

##### `get_public_ipv6() -> Optional[str]`

Detects the public IPv6 address using multiple fallback methods.

**Returns:**
- `str`: IPv6 address if successful
- `None`: If detection fails

**Example:**
```python
from src.ipv6_detector import IPv6Detector

detector = IPv6Detector(timeout=15)
ipv6 = detector.get_public_ipv6()
if ipv6:
    print(f"Detected IPv6: {ipv6}")
```

##### `get_all_ipv6_addresses() -> List[str]`

Gets all available IPv6 addresses from the system.

**Returns:**
- `List[str]`: List of all valid IPv6 addresses found

##### `_is_valid_ipv6(ip: str) -> bool`

Validates if a string is a valid IPv6 address.

**Parameters:**
- `ip` (str): IP address string to validate

**Returns:**
- `bool`: True if valid IPv6, False otherwise

### CloudflareClient

The `CloudflareClient` class handles all interactions with the Cloudflare API.

#### Constructor

```python
CloudflareClient(api_key: str, zone_id: str, timeout: int = 30)
```

**Parameters:**
- `api_key` (str): Cloudflare API key
- `zone_id` (str): Zone ID for the domain
- `timeout` (int): Request timeout in seconds (default: 30)

#### Methods

##### `get_dns_records(record_type: str = "AAAA", name: Optional[str] = None) -> List[DNSRecord]`

Retrieves DNS records for the zone.

**Parameters:**
- `record_type` (str): Type of DNS record (default: "AAAA")
- `name` (str, optional): Filter by record name

**Returns:**
- `List[DNSRecord]`: List of DNS records

**Raises:**
- `CloudflareAPIError`: If API request fails

##### `get_dns_record_by_id(record_id: str) -> Optional[DNSRecord]`

Gets a specific DNS record by ID.

**Parameters:**
- `record_id` (str): ID of the DNS record

**Returns:**
- `DNSRecord`: DNS record if found
- `None`: If record not found

**Raises:**
- `CloudflareAPIError`: If API request fails

##### `update_dns_record(record_id: str, content: str, ttl: int = 1) -> bool`

Updates a DNS record.

**Parameters:**
- `record_id` (str): ID of the DNS record to update
- `content` (str): New content for the record
- `ttl` (int): TTL value (default: 1)

**Returns:**
- `bool`: True if update successful

**Raises:**
- `CloudflareAPIError`: If API request fails

##### `create_dns_record(name: str, content: str, record_type: str = "AAAA", ttl: int = 1) -> Optional[str]`

Creates a new DNS record.

**Parameters:**
- `name` (str): Name of the DNS record
- `content` (str): Content of the record
- `record_type` (str): Type of record (default: "AAAA")
- `ttl` (int): TTL value (default: 1)

**Returns:**
- `str`: ID of the created record if successful
- `None`: If creation failed

**Raises:**
- `CloudflareAPIError`: If API request fails

##### `delete_dns_record(record_id: str) -> bool`

Deletes a DNS record.

**Parameters:**
- `record_id` (str): ID of the DNS record to delete

**Returns:**
- `bool`: True if deletion successful

**Raises:**
- `CloudflareAPIError`: If API request fails

##### `test_connection() -> bool`

Tests the connection to Cloudflare API.

**Returns:**
- `bool`: True if connection successful

### Config

The `Config` class manages configuration and environment variables.

#### Constructor

```python
Config(
    cloudflare_api_key: str,
    cloudflare_zone_id: str,
    cloudflare_record_id: Optional[str] = None,
    subdomain: str = "placebo",
    domain: str = "tuxforums.com",
    check_interval: int = 60,
    log_level: str = "INFO",
    timeout: int = 30
)
```

#### Class Methods

##### `from_env() -> Config`

Creates configuration from environment variables.

**Returns:**
- `Config`: Configuration object

**Raises:**
- `ValueError`: If required environment variables are missing

#### Methods

##### `validate() -> bool`

Validates the configuration.

**Returns:**
- `bool`: True if configuration is valid

##### `setup_logging() -> None`

Sets up logging configuration.

##### `full_domain() -> str`

Gets the full domain name (subdomain.domain).

**Returns:**
- `str`: Full domain name

### DDNSBot

The `DDNSBot` class is the main orchestrator that implements the core algorithm.

#### Constructor

```python
DDNSBot(config: Config)
```

**Parameters:**
- `config` (Config): Configuration object

#### Methods

##### `initialize() -> bool`

Initializes the bot and verifies configuration.

**Returns:**
- `bool`: True if initialization successful

##### `run_once() -> bool`

Runs the DDNS update process once.

**Returns:**
- `bool`: True if update successful or no update needed

##### `run_continuous() -> None`

Runs the DDNS bot continuously with the configured interval.

##### `stop() -> None`

Stops the continuous running mode.

##### `get_status() -> dict`

Gets the current status of the bot.

**Returns:**
- `dict`: Dictionary containing bot status information

## Data Classes

### DNSRecord

Represents a DNS record.

```python
@dataclass
class DNSRecord:
    id: str
    name: str
    content: str
    type: str
    ttl: int
    proxied: bool = False
```

## Exceptions

### CloudflareAPIError

Exception raised for Cloudflare API errors.

```python
class CloudflareAPIError(Exception):
    pass
```

## Usage Examples

### Basic Usage

```python
from src.config import Config
from src.ddns_bot import DDNSBot

# Load configuration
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

# Validate configuration
if config.validate():
    bot = DDNSBot(config)
    bot.run_continuous()
```

### IPv6 Detection Only

```python
from src.ipv6_detector import IPv6Detector

detector = IPv6Detector(timeout=15)
ipv6 = detector.get_public_ipv6()

if ipv6:
    print(f"Public IPv6: {ipv6}")
else:
    print("Failed to detect IPv6")
```

### Cloudflare API Only

```python
from src.cloudflare_client import CloudflareClient

client = CloudflareClient("api_key", "zone_id")

# Test connection
if client.test_connection():
    print("Connected to Cloudflare")
    
    # Get all AAAA records
    records = client.get_dns_records("AAAA")
    for record in records:
        print(f"{record.name} -> {record.content}")
```

## Error Handling

All methods that interact with external services (IPv6 detection, Cloudflare API) include proper error handling:

- Network errors are caught and logged
- API errors raise `CloudflareAPIError` with details
- Invalid configurations raise `ValueError`
- All exceptions are logged with appropriate levels

## Logging

The bot uses Python's standard logging module with configurable levels:

- `DEBUG`: Detailed information for debugging
- `INFO`: General information about operations
- `WARNING`: Warning messages for non-critical issues
- `ERROR`: Error messages for failed operations
- `CRITICAL`: Critical errors that may cause the bot to stop

Log messages include timestamps, module names, and log levels for easy debugging and monitoring.
