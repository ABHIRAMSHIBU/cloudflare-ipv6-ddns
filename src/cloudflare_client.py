"""Cloudflare API client for managing DNS records."""

import logging
import requests
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class DNSRecord:
    """Represents a DNS record."""
    id: str
    name: str
    content: str
    type: str
    ttl: int
    proxied: bool = False


class CloudflareAPIError(Exception):
    """Exception raised for Cloudflare API errors."""
    pass


class CloudflareClient:
    """Client for interacting with Cloudflare API."""
    
    BASE_URL = "https://api.cloudflare.com/client/v4"
    
    def __init__(self, api_key: str, zone_id: str, timeout: int = 30):
        """Initialize the Cloudflare client.
        
        Args:
            api_key: Cloudflare API key
            zone_id: Zone ID for the domain
            timeout: Request timeout in seconds
        """
        self.api_key = api_key
        self.zone_id = zone_id
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })
    
    def get_dns_records(self, record_type: str = "AAAA", name: Optional[str] = None) -> List[DNSRecord]:
        """Get DNS records for the zone.
        
        Args:
            record_type: Type of DNS record (e.g., "AAAA" for IPv6)
            name: Filter by record name (optional)
            
        Returns:
            List of DNS records
            
        Raises:
            CloudflareAPIError: If API request fails
        """
        url = f"{self.BASE_URL}/zones/{self.zone_id}/dns_records"
        params = {"type": record_type}
        
        if name:
            params["name"] = name
        
        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if not data.get("success", False):
                error_messages = data.get("errors", [])
                raise CloudflareAPIError(f"API error: {error_messages}")
            
            records = []
            for record_data in data.get("result", []):
                record = DNSRecord(
                    id=record_data["id"],
                    name=record_data["name"],
                    content=record_data["content"],
                    type=record_data["type"],
                    ttl=record_data["ttl"],
                    proxied=record_data.get("proxied", False)
                )
                records.append(record)
            
            logger.info(f"Retrieved {len(records)} DNS records of type {record_type}")
            return records
            
        except requests.RequestException as e:
            raise CloudflareAPIError(f"Request failed: {e}")
    
    def get_dns_record_by_id(self, record_id: str) -> Optional[DNSRecord]:
        """Get a specific DNS record by ID.
        
        Args:
            record_id: ID of the DNS record
            
        Returns:
            DNS record or None if not found
            
        Raises:
            CloudflareAPIError: If API request fails
        """
        url = f"{self.BASE_URL}/zones/{self.zone_id}/dns_records/{record_id}"
        
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if not data.get("success", False):
                error_messages = data.get("errors", [])
                raise CloudflareAPIError(f"API error: {error_messages}")
            
            record_data = data.get("result")
            if not record_data:
                return None
            
            record = DNSRecord(
                id=record_data["id"],
                name=record_data["name"],
                content=record_data["content"],
                type=record_data["type"],
                ttl=record_data["ttl"],
                proxied=record_data.get("proxied", False)
            )
            
            logger.info(f"Retrieved DNS record: {record.name} -> {record.content}")
            return record
            
        except requests.RequestException as e:
            raise CloudflareAPIError(f"Request failed: {e}")
    
    def update_dns_record(self, record_id: str, content: str, ttl: int = 1) -> bool:
        """Update a DNS record.
        
        Args:
            record_id: ID of the DNS record to update
            content: New content for the record
            ttl: TTL value (1 = auto, 120-86400 for specific values)
            
        Returns:
            True if update successful, False otherwise
            
        Raises:
            CloudflareAPIError: If API request fails
        """
        url = f"{self.BASE_URL}/zones/{self.zone_id}/dns_records/{record_id}"
        
        # First get the current record to preserve all fields
        try:
            current_record = self.get_dns_record_by_id(record_id)
            if not current_record:
                raise CloudflareAPIError("Record not found")
        except Exception as e:
            raise CloudflareAPIError(f"Failed to get current record: {e}")
        
        payload = {
            "type": current_record.type,
            "name": current_record.name,
            "content": content,
            "ttl": ttl,
            "proxied": current_record.proxied
        }
        
        try:
            response = self.session.put(url, json=payload, timeout=self.timeout)
            
            # Always try to get the response data for better error messages
            try:
                data = response.json()
            except:
                data = {"success": False, "errors": [{"message": "Invalid JSON response"}]}
            
            if not response.ok:
                error_messages = data.get("errors", [{"message": f"HTTP {response.status_code}: {response.text}"}])
                raise CloudflareAPIError(f"API error: {error_messages}")
            
            if not data.get("success", False):
                error_messages = data.get("errors", [])
                raise CloudflareAPIError(f"API error: {error_messages}")
            
            logger.info(f"Successfully updated DNS record {record_id} to {content}")
            return True
            
        except requests.RequestException as e:
            raise CloudflareAPIError(f"Request failed: {e}")
    
    def create_dns_record(self, name: str, content: str, record_type: str = "AAAA", ttl: int = 1) -> Optional[str]:
        """Create a new DNS record.
        
        Args:
            name: Name of the DNS record
            content: Content of the record
            record_type: Type of record (default: AAAA for IPv6)
            ttl: TTL value (1 = auto, 120-86400 for specific values)
            
        Returns:
            ID of the created record, or None if creation failed
            
        Raises:
            CloudflareAPIError: If API request fails
        """
        url = f"{self.BASE_URL}/zones/{self.zone_id}/dns_records"
        
        payload = {
            "name": name,
            "content": content,
            "type": record_type,
            "ttl": ttl
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if not data.get("success", False):
                error_messages = data.get("errors", [])
                raise CloudflareAPIError(f"API error: {error_messages}")
            
            record_id = data.get("result", {}).get("id")
            if record_id:
                logger.info(f"Successfully created DNS record {name} -> {content} with ID {record_id}")
            
            return record_id
            
        except requests.RequestException as e:
            raise CloudflareAPIError(f"Request failed: {e}")
    
    def delete_dns_record(self, record_id: str) -> bool:
        """Delete a DNS record.
        
        Args:
            record_id: ID of the DNS record to delete
            
        Returns:
            True if deletion successful, False otherwise
            
        Raises:
            CloudflareAPIError: If API request fails
        """
        url = f"{self.BASE_URL}/zones/{self.zone_id}/dns_records/{record_id}"
        
        try:
            response = self.session.delete(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if not data.get("success", False):
                error_messages = data.get("errors", [])
                raise CloudflareAPIError(f"API error: {error_messages}")
            
            logger.info(f"Successfully deleted DNS record {record_id}")
            return True
            
        except requests.RequestException as e:
            raise CloudflareAPIError(f"Request failed: {e}")
    
    def test_connection(self) -> bool:
        """Test the connection to Cloudflare API.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            url = f"{self.BASE_URL}/zones/{self.zone_id}"
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            return data.get("success", False)
            
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
