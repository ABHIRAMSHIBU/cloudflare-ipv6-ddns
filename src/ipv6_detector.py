"""IPv6 detection module for getting the public IPv6 address of the server."""

import logging
import socket
import requests
from typing import Optional, List
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


class IPv6Detector:
    """Detects the public IPv6 address of the server using multiple methods."""
    
    def __init__(self, timeout: int = 10):
        """Initialize the IPv6 detector.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.ipv6_services = [
            "https://api64.ipify.org",
            "https://ipv6.icanhazip.com",
            "https://v6.ident.me",
            "https://ipv6.whatismyip.akamai.com",
        ]
    
    def get_public_ipv6(self) -> Optional[str]:
        """Get the public IPv6 address using multiple fallback methods.
        
        Returns:
            The public IPv6 address as a string, or None if detection fails
        """
        # Try each service in order
        for service in self.ipv6_services:
            try:
                ipv6 = self._get_ipv6_from_service(service)
                if ipv6 and self._is_valid_ipv6(ipv6):
                    logger.info(f"Successfully detected IPv6 address: {ipv6} from {service}")
                    return ipv6
            except Exception as e:
                logger.warning(f"Failed to get IPv6 from {service}: {e}")
                continue
        
        # Fallback to local interface detection
        try:
            ipv6 = self._get_local_ipv6()
            if ipv6 and self._is_valid_ipv6(ipv6):
                logger.info(f"Using local IPv6 address: {ipv6}")
                return ipv6
        except Exception as e:
            logger.warning(f"Failed to get local IPv6: {e}")
        
        logger.error("Failed to detect any valid IPv6 address")
        return None
    
    def _get_ipv6_from_service(self, service_url: str) -> Optional[str]:
        """Get IPv6 address from a specific service.
        
        Args:
            service_url: URL of the IPv6 detection service
            
        Returns:
            IPv6 address as string, or None if failed
        """
        try:
            response = requests.get(service_url, timeout=self.timeout)
            response.raise_for_status()
            
            # Clean the response (remove whitespace, newlines)
            ipv6 = response.text.strip()
            
            # Some services return multiple IPs, take the first IPv6 one
            if '\n' in ipv6:
                ips = ipv6.split('\n')
                for ip in ips:
                    ip = ip.strip()
                    if self._is_valid_ipv6(ip):
                        return ip
            else:
                return ipv6
                
        except Exception as e:
            logger.debug(f"Request to {service_url} failed: {e}")
            return None
    
    def _get_local_ipv6(self) -> Optional[str]:
        """Get IPv6 address from local network interfaces.
        
        Returns:
            IPv6 address as string, or None if not found
        """
        try:
            # Connect to a remote address to determine local IP
            with socket.socket(socket.AF_INET6, socket.SOCK_DGRAM) as s:
                # Connect to a known IPv6 address (Google's public DNS)
                s.connect(("2001:4860:4860::8888", 80))
                local_ip = s.getsockname()[0]
                return local_ip
        except Exception as e:
            logger.debug(f"Failed to get local IPv6: {e}")
            return None
    
    def _is_valid_ipv6(self, ip: str) -> bool:
        """Check if the given string is a valid IPv6 address.
        
        Args:
            ip: IP address string to validate
            
        Returns:
            True if valid IPv6, False otherwise
        """
        try:
            socket.inet_pton(socket.AF_INET6, ip)
            return True
        except (socket.error, ValueError):
            return False
    
    def get_all_ipv6_addresses(self) -> List[str]:
        """Get all available IPv6 addresses from the system.
        
        Returns:
            List of all valid IPv6 addresses found
        """
        addresses = []
        
        # Get addresses from external services
        for service in self.ipv6_services:
            try:
                ipv6 = self._get_ipv6_from_service(service)
                if ipv6 and self._is_valid_ipv6(ipv6) and ipv6 not in addresses:
                    addresses.append(ipv6)
            except Exception:
                continue
        
        # Get local addresses
        try:
            local_ipv6 = self._get_local_ipv6()
            if local_ipv6 and self._is_valid_ipv6(local_ipv6) and local_ipv6 not in addresses:
                addresses.append(local_ipv6)
        except Exception:
            pass
        
        return addresses
