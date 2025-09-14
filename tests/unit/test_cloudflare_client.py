"""Unit tests for Cloudflare client module."""

import pytest
import requests
from unittest.mock import Mock, patch
from src.cloudflare_client import CloudflareClient, CloudflareAPIError, DNSRecord


class TestCloudflareClient:
    """Test cases for CloudflareClient class."""
    
    def test_init(self):
        """Test CloudflareClient initialization."""
        client = CloudflareClient("test_key", "test_zone", timeout=15)
        
        assert client.api_key == "test_key"
        assert client.zone_id == "test_zone"
        assert client.timeout == 15
        assert "Authorization" in client.session.headers
        assert client.session.headers["Authorization"] == "Bearer test_key"
    
    @patch('requests.Session.get')
    def test_get_dns_records_success(self, mock_get):
        """Test successful DNS records retrieval."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = {
            "success": True,
            "result": [
                {
                    "id": "record1",
                    "name": "test.example.com",
                    "content": "2001:db8::1",
                    "type": "AAAA",
                    "ttl": 1,
                    "proxied": False
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        records = client.get_dns_records("AAAA", "test.example.com")
        
        assert len(records) == 1
        assert records[0].id == "record1"
        assert records[0].name == "test.example.com"
        assert records[0].content == "2001:db8::1"
        assert records[0].type == "AAAA"
        assert records[0].ttl == 1
        assert records[0].proxied == False
    
    @patch('requests.Session.get')
    def test_get_dns_records_api_error(self, mock_get):
        """Test DNS records retrieval with API error."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock API error response
        mock_response = Mock()
        mock_response.json.return_value = {
            "success": False,
            "errors": [{"code": 1009, "message": "Invalid API key"}]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        with pytest.raises(CloudflareAPIError) as exc_info:
            client.get_dns_records()
        
        assert "Invalid API key" in str(exc_info.value)
    
    @patch('requests.Session.get')
    def test_get_dns_records_request_exception(self, mock_get):
        """Test DNS records retrieval with request exception."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock request exception
        mock_get.side_effect = requests.RequestException("Connection error")
        
        with pytest.raises(CloudflareAPIError) as exc_info:
            client.get_dns_records()
        
        assert "Connection error" in str(exc_info.value)
    
    @patch('requests.Session.get')
    def test_get_dns_record_by_id_success(self, mock_get):
        """Test successful DNS record retrieval by ID."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = {
            "success": True,
            "result": {
                "id": "record1",
                "name": "test.example.com",
                "content": "2001:db8::1",
                "type": "AAAA",
                "ttl": 1,
                "proxied": False
            }
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        record = client.get_dns_record_by_id("record1")
        
        assert record is not None
        assert record.id == "record1"
        assert record.name == "test.example.com"
        assert record.content == "2001:db8::1"
    
    @patch('requests.Session.get')
    def test_get_dns_record_by_id_not_found(self, mock_get):
        """Test DNS record retrieval when record not found."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock response with no result
        mock_response = Mock()
        mock_response.json.return_value = {
            "success": True,
            "result": None
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        record = client.get_dns_record_by_id("nonexistent")
        
        assert record is None
    
    @patch('requests.Session.put')
    def test_update_dns_record_success(self, mock_put):
        """Test successful DNS record update."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = {"success": True}
        mock_response.raise_for_status.return_value = None
        mock_put.return_value = mock_response
        
        result = client.update_dns_record("record1", "2001:db8::2")
        
        assert result == True
        mock_put.assert_called_once()
        call_args = mock_put.call_args
        assert call_args[1]["json"]["content"] == "2001:db8::2"
        assert call_args[1]["json"]["ttl"] == 1
    
    @patch('requests.Session.put')
    def test_update_dns_record_api_error(self, mock_put):
        """Test DNS record update with API error."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock API error response
        mock_response = Mock()
        mock_response.json.return_value = {
            "success": False,
            "errors": [{"code": 1004, "message": "Record not found"}]
        }
        mock_response.raise_for_status.return_value = None
        mock_put.return_value = mock_response
        
        with pytest.raises(CloudflareAPIError) as exc_info:
            client.update_dns_record("record1", "2001:db8::2")
        
        assert "Record not found" in str(exc_info.value)
    
    @patch('requests.Session.post')
    def test_create_dns_record_success(self, mock_post):
        """Test successful DNS record creation."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = {
            "success": True,
            "result": {"id": "new_record_id"}
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        record_id = client.create_dns_record("test.example.com", "2001:db8::1")
        
        assert record_id == "new_record_id"
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        assert call_args[1]["json"]["name"] == "test.example.com"
        assert call_args[1]["json"]["content"] == "2001:db8::1"
        assert call_args[1]["json"]["type"] == "AAAA"
    
    @patch('requests.Session.post')
    def test_create_dns_record_api_error(self, mock_post):
        """Test DNS record creation with API error."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock API error response
        mock_response = Mock()
        mock_response.json.return_value = {
            "success": False,
            "errors": [{"code": 1009, "message": "Invalid API key"}]
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        with pytest.raises(CloudflareAPIError) as exc_info:
            client.create_dns_record("test.example.com", "2001:db8::1")
        
        assert "Invalid API key" in str(exc_info.value)
    
    @patch('requests.Session.delete')
    def test_delete_dns_record_success(self, mock_delete):
        """Test successful DNS record deletion."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = {"success": True}
        mock_response.raise_for_status.return_value = None
        mock_delete.return_value = mock_response
        
        result = client.delete_dns_record("record1")
        
        assert result == True
        mock_delete.assert_called_once()
    
    @patch('requests.Session.get')
    def test_test_connection_success(self, mock_get):
        """Test successful connection test."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = {"success": True}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = client.test_connection()
        
        assert result == True
    
    @patch('requests.Session.get')
    def test_test_connection_failure(self, mock_get):
        """Test connection test failure."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock failure response
        mock_response = Mock()
        mock_response.json.return_value = {"success": False}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = client.test_connection()
        
        assert result == False
    
    @patch('requests.Session.get')
    def test_test_connection_exception(self, mock_get):
        """Test connection test with exception."""
        client = CloudflareClient("test_key", "test_zone")
        
        # Mock exception
        mock_get.side_effect = Exception("Connection error")
        
        result = client.test_connection()
        
        assert result == False


class TestDNSRecord:
    """Test cases for DNSRecord dataclass."""
    
    def test_dns_record_creation(self):
        """Test DNSRecord creation."""
        record = DNSRecord(
            id="test_id",
            name="test.example.com",
            content="2001:db8::1",
            type="AAAA",
            ttl=1,
            proxied=False
        )
        
        assert record.id == "test_id"
        assert record.name == "test.example.com"
        assert record.content == "2001:db8::1"
        assert record.type == "AAAA"
        assert record.ttl == 1
        assert record.proxied == False
    
    def test_dns_record_defaults(self):
        """Test DNSRecord with default values."""
        record = DNSRecord(
            id="test_id",
            name="test.example.com",
            content="2001:db8::1",
            type="AAAA",
            ttl=1
        )
        
        assert record.proxied == False  # Default value
