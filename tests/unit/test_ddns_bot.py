"""Unit tests for DDNS bot module."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.ddns_bot import DDNSBot
from src.config import Config
from src.cloudflare_client import CloudflareAPIError, DNSRecord


class TestDDNSBot:
    """Test cases for DDNSBot class."""
    
    @pytest.fixture
    def sample_config(self):
        """Create a sample configuration for testing."""
        return Config(
            cloudflare_api_key="test_api_key",
            cloudflare_zone_id="test_zone_id",
            cloudflare_record_id="test_record_id",
            subdomain="test",
            domain="example.com",
            check_interval=30,
            log_level="DEBUG",
            timeout=10
        )
    
    @pytest.fixture
    def mock_ipv6_detector(self):
        """Create a mock IPv6 detector."""
        detector = Mock()
        detector.get_public_ipv6.return_value = "2001:db8::1"
        return detector
    
    @pytest.fixture
    def mock_cloudflare_client(self):
        """Create a mock Cloudflare client."""
        client = Mock()
        client.test_connection.return_value = True
        return client
    
    def test_init(self, sample_config):
        """Test DDNSBot initialization."""
        bot = DDNSBot(sample_config)
        
        assert bot.config == sample_config
        assert bot.current_ipv6 is None
        assert bot.record_id == "test_record_id"
        assert bot.running == False
        assert bot.ipv6_detector is not None
        assert bot.cloudflare_client is not None
    
    @patch('src.ddns_bot.IPv6Detector')
    @patch('src.ddns_bot.CloudflareClient')
    def test_initialize_success(self, mock_client_class, mock_detector_class, sample_config):
        """Test successful bot initialization."""
        # Setup mocks
        mock_client = Mock()
        mock_client.test_connection.return_value = True
        mock_client_class.return_value = mock_client
        
        mock_detector = Mock()
        mock_detector_class.return_value = mock_detector
        
        bot = DDNSBot(sample_config)
        
        # Mock DNS record setup
        with patch.object(bot, '_setup_dns_record', return_value=True):
            result = bot.initialize()
        
        assert result == True
        mock_client.test_connection.assert_called_once()
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_initialize_connection_failure(self, mock_client_class, sample_config):
        """Test initialization with connection failure."""
        # Setup mock
        mock_client = Mock()
        mock_client.test_connection.return_value = False
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        
        result = bot.initialize()
        
        assert result == False
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_initialize_dns_setup_failure(self, mock_client_class, sample_config):
        """Test initialization with DNS setup failure."""
        # Setup mock
        mock_client = Mock()
        mock_client.test_connection.return_value = True
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        
        # Mock DNS record setup failure
        with patch.object(bot, '_setup_dns_record', return_value=False):
            result = bot.initialize()
        
        assert result == False
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_setup_dns_record_existing_id(self, mock_client_class, sample_config):
        """Test DNS record setup with existing record ID."""
        # Setup mock
        mock_client = Mock()
        mock_record = DNSRecord(
            id="test_record_id",
            name="test.example.com",
            content="2001:db8::1",
            type="AAAA",
            ttl=1
        )
        mock_client.get_dns_record_by_id.return_value = mock_record
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        
        result = bot._setup_dns_record()
        
        assert result == True
        assert bot.record_id == "test_record_id"
        mock_client.get_dns_record_by_id.assert_called_once_with("test_record_id")
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_setup_dns_record_find_existing(self, mock_client_class, sample_config):
        """Test DNS record setup finding existing record."""
        # Setup mock
        mock_client = Mock()
        mock_client.get_dns_record_by_id.return_value = None  # Record ID not found
        mock_record = DNSRecord(
            id="found_record_id",
            name="test.example.com",
            content="2001:db8::1",
            type="AAAA",
            ttl=1
        )
        mock_client.get_dns_records.return_value = [mock_record]
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        bot.record_id = None  # Clear record ID
        
        result = bot._setup_dns_record()
        
        assert result == True
        assert bot.record_id == "found_record_id"
        mock_client.get_dns_records.assert_called_once_with(
            record_type="AAAA",
            name="test.example.com"
        )
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_setup_dns_record_no_existing(self, mock_client_class, sample_config):
        """Test DNS record setup with no existing record."""
        # Setup mock
        mock_client = Mock()
        mock_client.get_dns_record_by_id.return_value = None
        mock_client.get_dns_records.return_value = []
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        bot.record_id = None  # Clear record ID
        
        result = bot._setup_dns_record()
        
        assert result == True
        assert bot.record_id is None  # Will be created later
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_setup_dns_record_api_error(self, mock_client_class, sample_config):
        """Test DNS record setup with API error."""
        # Setup mock
        mock_client = Mock()
        mock_client.get_dns_record_by_id.side_effect = CloudflareAPIError("API error")
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        
        result = bot._setup_dns_record()
        
        assert result == False
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_run_once_success_no_update_needed(self, mock_client_class, sample_config):
        """Test successful run with no update needed."""
        # Setup mocks
        mock_client = Mock()
        mock_record = DNSRecord(
            id="test_record_id",
            name="test.example.com",
            content="2001:db8::1",
            type="AAAA",
            ttl=1
        )
        mock_client.get_dns_record_by_id.return_value = mock_record
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        bot.record_id = "test_record_id"
        
        with patch.object(bot.ipv6_detector, 'get_public_ipv6', return_value="2001:db8::1"):
            result = bot.run_once()
        
        assert result == True
        assert bot.current_ipv6 == "2001:db8::1"
        mock_client.get_dns_record_by_id.assert_called_once_with("test_record_id")
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_run_once_success_update_needed(self, mock_client_class, sample_config):
        """Test successful run with update needed."""
        # Setup mocks
        mock_client = Mock()
        mock_record = DNSRecord(
            id="test_record_id",
            name="test.example.com",
            content="2001:db8::1",
            type="AAAA",
            ttl=1
        )
        mock_client.get_dns_record_by_id.return_value = mock_record
        mock_client.update_dns_record.return_value = True
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        bot.record_id = "test_record_id"
        
        with patch.object(bot.ipv6_detector, 'get_public_ipv6', return_value="2001:db8::2"):
            result = bot.run_once()
        
        assert result == True
        assert bot.current_ipv6 == "2001:db8::2"
        mock_client.update_dns_record.assert_called_once_with(
            record_id="test_record_id",
            content="2001:db8::2"
        )
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_run_once_success_create_new_record(self, mock_client_class, sample_config):
        """Test successful run creating new record."""
        # Setup mocks
        mock_client = Mock()
        mock_client.get_dns_record_by_id.return_value = None  # No existing record
        mock_client.create_dns_record.return_value = "new_record_id"
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        bot.record_id = None
        
        with patch.object(bot.ipv6_detector, 'get_public_ipv6', return_value="2001:db8::1"):
            result = bot.run_once()
        
        assert result == True
        assert bot.current_ipv6 == "2001:db8::1"
        assert bot.record_id == "new_record_id"
        mock_client.create_dns_record.assert_called_once_with(
            name="test.example.com",
            content="2001:db8::1",
            record_type="AAAA"
        )
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_run_once_ipv6_detection_failure(self, mock_client_class, sample_config):
        """Test run with IPv6 detection failure."""
        # Setup mocks
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        
        with patch.object(bot.ipv6_detector, 'get_public_ipv6', return_value=None):
            result = bot.run_once()
        
        assert result == False
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_run_once_update_failure(self, mock_client_class, sample_config):
        """Test run with update failure."""
        # Setup mocks
        mock_client = Mock()
        mock_record = DNSRecord(
            id="test_record_id",
            name="test.example.com",
            content="2001:db8::1",
            type="AAAA",
            ttl=1
        )
        mock_client.get_dns_record_by_id.return_value = mock_record
        mock_client.update_dns_record.return_value = False
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        bot.record_id = "test_record_id"
        
        with patch.object(bot.ipv6_detector, 'get_public_ipv6', return_value="2001:db8::2"):
            result = bot.run_once()
        
        assert result == False
    
    @patch('src.ddns_bot.CloudflareClient')
    def test_run_once_exception(self, mock_client_class, sample_config):
        """Test run with exception."""
        # Setup mocks
        mock_client = Mock()
        mock_client_class.return_value = mock_client
        
        bot = DDNSBot(sample_config)
        
        with patch.object(bot.ipv6_detector, 'get_public_ipv6', side_effect=Exception("Test error")):
            result = bot.run_once()
        
        assert result == False
    
    def test_stop(self, sample_config):
        """Test bot stop method."""
        bot = DDNSBot(sample_config)
        bot.running = True
        
        bot.stop()
        
        assert bot.running == False
    
    def test_get_status(self, sample_config):
        """Test get status method."""
        bot = DDNSBot(sample_config)
        bot.current_ipv6 = "2001:db8::1"
        bot.record_id = "test_record_id"
        bot.running = True
        
        status = bot.get_status()
        
        assert status["running"] == True
        assert status["current_ipv6"] == "2001:db8::1"
        assert status["record_id"] == "test_record_id"
        assert status["full_domain"] == "test.example.com"
        assert status["check_interval"] == 30
