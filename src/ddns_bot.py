"""Main DDNS bot orchestrator that implements the core algorithm."""

import logging
import time
from typing import Optional
from .ipv6_detector import IPv6Detector
from .cloudflare_client import CloudflareClient, CloudflareAPIError, DNSRecord
from .config import Config

logger = logging.getLogger(__name__)


class DDNSBot:
    """Main DDNS bot that manages IPv6 address updates."""
    
    def __init__(self, config: Config):
        """Initialize the DDNS bot.
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.ipv6_detector = IPv6Detector(timeout=config.timeout)
        self.cloudflare_client = CloudflareClient(
            api_key=config.cloudflare_api_key,
            zone_id=config.cloudflare_zone_id,
            timeout=config.timeout
        )
        self.current_ipv6: Optional[str] = None
        self.record_id: Optional[str] = config.cloudflare_record_id
        self.running = False
    
    def initialize(self) -> bool:
        """Initialize the bot and verify configuration.
        
        Returns:
            True if initialization successful, False otherwise
        """
        logger.info("Initializing DDNS bot...")
        
        # Validate configuration
        if not self.config.validate():
            logger.error("Configuration validation failed")
            return False
        
        # Test Cloudflare connection
        if not self.cloudflare_client.test_connection():
            logger.error("Failed to connect to Cloudflare API")
            return False
        
        # Find or create DNS record
        if not self._setup_dns_record():
            logger.error("Failed to setup DNS record")
            return False
        
        logger.info("DDNS bot initialized successfully")
        return True
    
    def _setup_dns_record(self) -> bool:
        """Setup the DNS record for the subdomain.
        
        Returns:
            True if setup successful, False otherwise
        """
        try:
            # If record ID is provided, verify it exists
            if self.record_id:
                record = self.cloudflare_client.get_dns_record_by_id(self.record_id)
                if record and record.name == self.config.full_domain:
                    logger.info(f"Using existing DNS record: {record.name} (ID: {record.id})")
                    return True
                else:
                    logger.warning(f"Record ID {self.record_id} not found or doesn't match domain")
                    self.record_id = None
            
            # Find existing AAAA record for the subdomain
            records = self.cloudflare_client.get_dns_records(
                record_type="AAAA",
                name=self.config.full_domain
            )
            
            if records:
                # Use the first matching record
                record = records[0]
                self.record_id = record.id
                logger.info(f"Found existing DNS record: {record.name} (ID: {record.id})")
                return True
            else:
                # Create new record (will be populated on first run)
                logger.info(f"No existing AAAA record found for {self.config.full_domain}")
                logger.info("Record will be created when first IPv6 address is detected")
                return True
                
        except CloudflareAPIError as e:
            logger.error(f"Failed to setup DNS record: {e}")
            return False
    
    def run_once(self) -> bool:
        """Run the DDNS update process once.
        
        Returns:
            True if update was successful or no update needed, False if error occurred
        """
        try:
            logger.debug("Starting DDNS update cycle...")
            
            # Step 1: Find the server's public IPv6 address
            new_ipv6 = self.ipv6_detector.get_public_ipv6()
            if not new_ipv6:
                logger.error("Failed to detect public IPv6 address")
                return False
            
            logger.debug(f"Detected IPv6 address: {new_ipv6}")
            
            # Step 2: Get current IPv6 address from Cloudflare
            current_record = None
            if self.record_id:
                current_record = self.cloudflare_client.get_dns_record_by_id(self.record_id)
            
            # Step 3: Compare and update if necessary
            if current_record:
                if current_record.content == new_ipv6:
                    logger.debug("IPv6 address is up to date, no update needed")
                    self.current_ipv6 = new_ipv6
                    return True
                else:
                    logger.info(f"IPv6 address changed: {current_record.content} -> {new_ipv6}")
            else:
                logger.info(f"No existing record found, will create new record with: {new_ipv6}")
            
            # Update or create the DNS record
            if self.record_id:
                # Update existing record
                success = self.cloudflare_client.update_dns_record(
                    record_id=self.record_id,
                    content=new_ipv6
                )
                if success:
                    logger.info(f"Successfully updated DNS record to {new_ipv6}")
                    self.current_ipv6 = new_ipv6
                    return True
                else:
                    logger.error("Failed to update DNS record")
                    return False
            else:
                # Create new record
                new_record_id = self.cloudflare_client.create_dns_record(
                    name=self.config.full_domain,
                    content=new_ipv6,
                    record_type="AAAA"
                )
                if new_record_id:
                    self.record_id = new_record_id
                    self.current_ipv6 = new_ipv6
                    logger.info(f"Successfully created DNS record: {self.config.full_domain} -> {new_ipv6}")
                    return True
                else:
                    logger.error("Failed to create DNS record")
                    return False
                    
        except Exception as e:
            logger.error(f"Error during DDNS update: {e}")
            return False
    
    def run_continuous(self) -> None:
        """Run the DDNS bot continuously with the configured interval.
        
        This method runs indefinitely until interrupted.
        """
        if not self.initialize():
            logger.error("Failed to initialize DDNS bot")
            return
        
        self.running = True
        logger.info(f"Starting continuous DDNS updates (interval: {self.config.check_interval}s)")
        
        try:
            while self.running:
                start_time = time.time()
                
                success = self.run_once()
                if not success:
                    logger.warning("DDNS update cycle failed, will retry on next interval")
                
                # Calculate sleep time to maintain consistent interval
                elapsed = time.time() - start_time
                sleep_time = max(0, self.config.check_interval - elapsed)
                
                if sleep_time > 0:
                    logger.debug(f"Sleeping for {sleep_time:.1f} seconds")
                    time.sleep(sleep_time)
                else:
                    logger.warning(f"Update cycle took {elapsed:.1f}s, longer than interval {self.config.check_interval}s")
                
        except KeyboardInterrupt:
            logger.info("Received interrupt signal, stopping DDNS bot...")
        except Exception as e:
            logger.error(f"Unexpected error in continuous mode: {e}")
        finally:
            self.running = False
            logger.info("DDNS bot stopped")
    
    def stop(self) -> None:
        """Stop the continuous running mode."""
        self.running = False
        logger.info("Stop signal sent to DDNS bot")
    
    def get_status(self) -> dict:
        """Get the current status of the bot.
        
        Returns:
            Dictionary containing bot status information
        """
        return {
            "running": self.running,
            "current_ipv6": self.current_ipv6,
            "record_id": self.record_id,
            "full_domain": self.config.full_domain,
            "check_interval": self.config.check_interval,
            "last_update": getattr(self, '_last_update_time', None)
        }
