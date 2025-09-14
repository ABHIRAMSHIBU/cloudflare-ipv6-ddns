"""Integration tests for the IPv6 DDNS bot."""

import pytest
import os
import tempfile
from unittest.mock import patch, Mock
from src.config import Config
from src.ddns_bot import DDNSBot
from src.cloudflare_client import CloudflareAPIError


class TestIntegration:
    """Integration test cases."""
    
    @pytest.fixture
    def temp_env_file(self):
        """Create a temporary .env file for testing."""
        env_content = """
CLOUDFLARE_API_KEY=test_api_key_12345
CLOUDFLARE_ZONE_ID=test_zone_id_67890
CLOUDFLARE_RECORD_ID=test_record_id_abcdef
SUBDOMAIN=test
DOMAIN=example.com
CHECK_INTERVAL=30
LOG_LEVEL=DEBUG
TIMEOUT=10
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
            f.write(env_content)
            f.flush()
            yield f.name
        os.unlink(f.name)
    
    @patch.dict(os.environ, {
        'CLOUDFLARE_API_KEY': 'test_api_key',
        'CLOUDFLARE_ZONE_ID': 'test_zone_id'
    })
    def test_config_from_env_integration(self):
        """Test configuration loading from environment variables."""
        config = Config.from_env()
        
        assert config.cloudflare_api_key == "test_api_key"
        assert config.cloudflare_zone_id == "test_zone_id"
        assert config.validate() == True
    
    @patch('src.ddns_bot.IPv6Detector')
    @patch('src.ddns_bot.CloudflareClient')
    def test_bot_initialization_integration(self, mock_client_class, mock_detector_class):
        """Test complete bot initialization flow."""
        # Setup mocks
        mock_client = Mock()
        mock_client.test_connection.return_value = True
        mock_record = Mock()
        mock_record.name = "test.example.com"
        mock_client.get_dns_record_by_id.return_value = mock_record
        mock_client_class.return_value = mock_client
        
        mock_detector = Mock()
        mock_detector_class.return_value = mock_detector
        
        # Create config
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            cloudflare_record_id="test_record",
            subdomain="test",
            domain="example.com"
        )
        
        # Initialize bot
        bot = DDNSBot(config)
        result = bot.initialize()
        
        assert result == True
        mock_client.test_connection.assert_called_once()
        mock_client.get_dns_record_by_id.assert_called_once_with("test_record")
    
    @patch('src.ddns_bot.IPv6Detector')
    @patch('src.ddns_bot.CloudflareClient')
    def test_complete_update_cycle_integration(self, mock_client_class, mock_detector_class):
        """Test complete update cycle with all components."""
        # Setup mocks
        mock_client = Mock()
        mock_client.test_connection.return_value = True
        mock_client.get_dns_record_by_id.return_value = Mock(
            name="test.example.com",
            content="2001:db8::1"
        )
        mock_client.update_dns_record.return_value = True
        mock_client_class.return_value = mock_client
        
        mock_detector = Mock()
        mock_detector.get_public_ipv6.return_value = "2001:db8::2"
        mock_detector_class.return_value = mock_detector
        
        # Create config
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            cloudflare_record_id="test_record",
            subdomain="test",
            domain="example.com"
        )
        
        # Initialize and run bot
        bot = DDNSBot(config)
        bot.record_id = "test_record"
        
        result = bot.run_once()
        
        assert result == True
        assert bot.current_ipv6 == "2001:db8::2"
        mock_detector.get_public_ipv6.assert_called_once()
        mock_client.update_dns_record.assert_called_once_with(
            record_id="test_record",
            content="2001:db8::2"
        )
    
    @patch('src.ddns_bot.IPv6Detector')
    @patch('src.ddns_bot.CloudflareClient')
    def test_new_record_creation_integration(self, mock_client_class, mock_detector_class):
        """Test creating a new DNS record when none exists."""
        # Setup mocks
        mock_client = Mock()
        mock_client.test_connection.return_value = True
        mock_client.get_dns_record_by_id.return_value = None
        mock_client.get_dns_records.return_value = []
        mock_client.create_dns_record.return_value = "new_record_id"
        mock_client_class.return_value = mock_client
        
        mock_detector = Mock()
        mock_detector.get_public_ipv6.return_value = "2001:db8::1"
        mock_detector_class.return_value = mock_detector
        
        # Create config
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com"
        )
        
        # Initialize and run bot
        bot = DDNSBot(config)
        bot.record_id = None
        
        # Setup DNS record first
        bot._setup_dns_record()
        
        result = bot.run_once()
        
        assert result == True
        assert bot.current_ipv6 == "2001:db8::1"
        assert bot.record_id == "new_record_id"
        mock_client.create_dns_record.assert_called_once_with(
            name="test.example.com",
            content="2001:db8::1",
            record_type="AAAA"
        )
    
    @patch('src.ddns_bot.IPv6Detector')
    @patch('src.ddns_bot.CloudflareClient')
    def test_error_handling_integration(self, mock_client_class, mock_detector_class):
        """Test error handling across components."""
        # Setup mocks
        mock_client = Mock()
        mock_client.test_connection.return_value = True
        mock_client.get_dns_record_by_id.side_effect = CloudflareAPIError("API Error")
        mock_client_class.return_value = mock_client
        
        mock_detector = Mock()
        mock_detector_class.return_value = mock_detector
        
        # Create config
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            cloudflare_record_id="test_record",
            subdomain="test",
            domain="example.com"
        )
        
        # Initialize bot
        bot = DDNSBot(config)
        result = bot.initialize()
        
        assert result == False  # Should fail due to API error
    
    def test_config_validation_integration(self):
        """Test configuration validation with various scenarios."""
        # Valid config
        valid_config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com"
        )
        assert valid_config.validate() == True
        
        # Invalid config - missing API key
        invalid_config = Config(
            cloudflare_api_key="",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com"
        )
        assert invalid_config.validate() == False
        
        # Invalid config - invalid check interval
        invalid_interval_config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com",
            check_interval=0
        )
        assert invalid_interval_config.validate() == False
