# Architecture Documentation

## System Overview

The IPv6 DDNS Bot is a Python-based application that automatically updates IPv6 DNS records using the Cloudflare API when a server's public IPv6 address changes. The system is designed to be robust, secure, and production-ready.

## Core Components

### 1. IPv6Detector (`src/ipv6_detector.py`)

**Purpose**: Detects the server's public IPv6 address using multiple fallback methods.

**Key Features**:
- Multiple external service fallbacks for reliability
- Local interface detection as backup
- IPv6 address validation
- Comprehensive error handling

**Detection Methods**:
1. **External Services** (in order of preference):
   - `https://api64.ipify.org`
   - `https://ipv6.icanhazip.com`
   - `https://v6.ident.me`
   - `https://ipv6.whatismyip.akamai.com`

2. **Local Interface Detection**:
   - Socket-based detection using Google's IPv6 DNS
   - Fallback when external services fail

**Class Structure**:
```python
class IPv6Detector:
    def __init__(self, timeout: int = 10)
    def get_public_ipv6(self) -> Optional[str]
    def get_all_ipv6_addresses(self) -> List[str]
    def _get_ipv6_from_service(self, service_url: str) -> Optional[str]
    def _get_local_ipv6(self) -> Optional[str]
    def _is_valid_ipv6(self, ip: str) -> bool
```

### 2. CloudflareClient (`src/cloudflare_client.py`)

**Purpose**: Handles all interactions with the Cloudflare DNS API.

**Key Features**:
- Complete CRUD operations for DNS records
- Proper error handling and logging
- Full record format preservation for updates
- Connection testing and validation

**API Operations**:
- `get_dns_records()` - List DNS records
- `get_dns_record_by_id()` - Get specific record
- `update_dns_record()` - Update existing record
- `create_dns_record()` - Create new record
- `delete_dns_record()` - Delete record
- `test_connection()` - Test API connectivity

**Data Models**:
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

### 3. Config (`src/config.py`)

**Purpose**: Manages configuration and environment variables.

**Key Features**:
- Environment-based configuration loading
- Configuration validation
- Logging setup
- Support for `@` symbol for root domain

**Configuration Sources**:
1. Environment variables (`.env` file)
2. Default values
3. Command-line overrides

**Configuration Fields**:
- `CLOUDFLARE_API_KEY` - Cloudflare API key (required)
- `CLOUDFLARE_ZONE_ID` - Zone ID (required)
- `CLOUDFLARE_RECORD_ID` - Record ID (optional)
- `SUBDOMAIN` - Subdomain name (default: "subdomain")
- `DOMAIN` - Domain name (default: "example.com")
- `CHECK_INTERVAL` - Update interval in seconds (default: 60)
- `LOG_LEVEL` - Logging level (default: "INFO")
- `TIMEOUT` - Request timeout (default: 30)

### 4. DDNSBot (`src/ddns_bot.py`)

**Purpose**: Main orchestrator that implements the core algorithm.

**Core Algorithm**:
1. Detect server's public IPv6 address
2. Get current IPv6 address from Cloudflare DNS
3. Compare addresses and update if different
4. Repeat at configured intervals

**Key Features**:
- Single-run and continuous modes
- Automatic DNS record discovery
- Comprehensive error handling
- Status reporting and monitoring

**Class Structure**:
```python
class DDNSBot:
    def __init__(self, config: Config)
    def initialize(self) -> bool
    def run_once(self) -> bool
    def run_continuous(self) -> None
    def stop(self) -> None
    def get_status(self) -> dict
```

### 5. Main Entry Point (`src/main.py`)

**Purpose**: Command-line interface and application entry point.

**Features**:
- Argument parsing
- Configuration loading
- Logging setup
- Error handling

**Command Line Options**:
- `--once` - Run once and exit
- `--continuous` - Run continuously (default)
- `--config` - Custom config file
- `--log-level` - Override log level
- `--version` - Show version

## Data Flow

### 1. Initialization Flow

```
Start → Load Config → Validate Config → Test Cloudflare Connection → Setup DNS Record → Ready
```

### 2. Update Cycle Flow

```
Start Cycle → Detect IPv6 → Get Current DNS Record → Compare Addresses → Update if Different → Wait → Repeat
```

### 3. Error Handling Flow

```
Error → Log Error → Retry/Continue → Fallback Method → Success/Failure
```

## Security Design

### 1. Credential Management
- API keys stored in environment variables only
- No hardcoded credentials in source code
- Configuration files have restricted permissions (600)

### 2. Input Validation
- All inputs validated and sanitized
- IPv6 address format validation
- Configuration parameter validation

### 3. Error Handling
- No sensitive data exposed in error messages
- Comprehensive logging without credential exposure
- Graceful degradation on failures

### 4. Network Security
- HTTPS-only communication
- Request timeouts and retry logic
- Connection pooling for efficiency

## Deployment Architecture

### 1. Development Mode
- Virtual environment
- Direct Python execution
- Debug logging enabled

### 2. Production Mode
- Systemd service
- Dedicated user account
- Restricted file permissions
- Automatic restart on failure

### 3. Cron Mode
- Scheduled execution
- Log file rotation
- Error notification

## Monitoring and Logging

### 1. Log Levels
- `DEBUG` - Detailed debugging information
- `INFO` - General operational information
- `WARNING` - Non-critical issues
- `ERROR` - Failed operations
- `CRITICAL` - Critical failures

### 2. Log Sources
- IPv6 detection operations
- Cloudflare API interactions
- Configuration validation
- Error conditions

### 3. Status Reporting
- Current IPv6 address
- DNS record status
- Last update time
- Service health

## Performance Considerations

### 1. IPv6 Detection
- Multiple fallback services for reliability
- Caching of successful detections
- Timeout handling for slow services

### 2. Cloudflare API
- Connection pooling
- Request batching where possible
- Rate limiting compliance

### 3. Resource Usage
- Minimal memory footprint
- Efficient data structures
- Cleanup of resources

## Error Recovery

### 1. Network Failures
- Retry logic with exponential backoff
- Fallback to alternative services
- Graceful degradation

### 2. API Failures
- Detailed error logging
- Retry on transient errors
- Fallback to manual intervention

### 3. Configuration Errors
- Validation before execution
- Clear error messages
- Fallback to defaults where appropriate

## Testing Architecture

### 1. Unit Tests
- Individual component testing
- Mock external dependencies
- Edge case coverage

### 2. Integration Tests
- End-to-end workflow testing
- Real API interactions (with test data)
- Configuration validation

### 3. Mock Testing
- HTTP request mocking
- Cloudflare API simulation
- Error condition simulation

## Future Extensibility

### 1. Additional DNS Providers
- Abstract provider interface
- Plugin architecture
- Configuration-based provider selection

### 2. IPv4 Support
- Dual-stack detection
- Separate record management
- Configuration options

### 3. Monitoring Integration
- Metrics collection
- Health check endpoints
- Alerting integration

### 4. Web Interface
- Status dashboard
- Configuration management
- Manual controls
