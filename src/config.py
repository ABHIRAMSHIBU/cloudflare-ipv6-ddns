"""Configuration management for the IPv6 DDNS bot."""

import os
import logging
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)


@dataclass
class Config:
    """Configuration class for the IPv6 DDNS bot."""
    
    # Cloudflare API Configuration
    cloudflare_api_key: str
    cloudflare_zone_id: str
    cloudflare_record_id: Optional[str] = None
    
    # DNS Configuration
    subdomain: str = "subdomain"
    domain: str = "example.com"
    
    # Application Configuration
    check_interval: int = 60  # seconds
    log_level: str = "INFO"
    timeout: int = 30
    
    @property
    def full_domain(self) -> str:
        """Get the full domain name (subdomain.domain)."""
        if self.subdomain == "@":
            return self.domain
        return f"{self.subdomain}.{self.domain}"
    
    @classmethod
    def from_env(cls) -> "Config":
        """Create configuration from environment variables.
        
        Returns:
            Config object with values from environment variables
            
        Raises:
            ValueError: If required environment variables are missing
        """
        # Required environment variables
        api_key = os.getenv("CLOUDFLARE_API_KEY")
        zone_id = os.getenv("CLOUDFLARE_ZONE_ID")
        
        if not api_key:
            raise ValueError("CLOUDFLARE_API_KEY environment variable is required")
        if not zone_id:
            raise ValueError("CLOUDFLARE_ZONE_ID environment variable is required")
        
        # Optional environment variables with defaults
        record_id = os.getenv("CLOUDFLARE_RECORD_ID")
        subdomain = os.getenv("SUBDOMAIN", "placebo")
        domain = os.getenv("DOMAIN", "tuxforums.com")
        
        # Parse check interval
        check_interval = 60
        try:
            check_interval = int(os.getenv("CHECK_INTERVAL", "60"))
        except ValueError:
            logger.warning("Invalid CHECK_INTERVAL value, using default 60 seconds")
        
        # Parse timeout
        timeout = 30
        try:
            timeout = int(os.getenv("TIMEOUT", "30"))
        except ValueError:
            logger.warning("Invalid TIMEOUT value, using default 30 seconds")
        
        log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        
        return cls(
            cloudflare_api_key=api_key,
            cloudflare_zone_id=zone_id,
            cloudflare_record_id=record_id,
            subdomain=subdomain,
            domain=domain,
            check_interval=check_interval,
            log_level=log_level,
            timeout=timeout
        )
    
    def validate(self) -> bool:
        """Validate the configuration.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        errors = []
        
        if not self.cloudflare_api_key:
            errors.append("Cloudflare API key is required")
        
        if not self.cloudflare_zone_id:
            errors.append("Cloudflare zone ID is required")
        
        if not self.subdomain:
            errors.append("Subdomain is required")
        
        if not self.domain:
            errors.append("Domain is required")
        
        if self.check_interval < 1:
            errors.append("Check interval must be at least 1 second")
        
        if self.timeout < 1:
            errors.append("Timeout must be at least 1 second")
        
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level not in valid_log_levels:
            errors.append(f"Log level must be one of: {', '.join(valid_log_levels)}")
        
        if errors:
            for error in errors:
                logger.error(f"Configuration error: {error}")
            return False
        
        return True
    
    def setup_logging(self) -> None:
        """Set up logging configuration."""
        log_level = getattr(logging, self.log_level.upper(), logging.INFO)
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Set specific loggers
        logging.getLogger("requests").setLevel(logging.WARNING)
        logging.getLogger("urllib3").setLevel(logging.WARNING)
        
        logger.info(f"Logging configured with level: {self.log_level}")
    
    def __str__(self) -> str:
        """String representation of configuration (without sensitive data)."""
        return (
            f"Config(subdomain='{self.subdomain}', domain='{self.domain}', "
            f"check_interval={self.check_interval}, log_level='{self.log_level}', "
            f"timeout={self.timeout}, zone_id='{self.cloudflare_zone_id[:8]}...')"
        )
