"""Unit tests for configuration module."""

import pytest
import os
import tempfile
from unittest.mock import patch
from src.config import Config


class TestConfig:
    """Test cases for Config class."""
    
    def test_init(self):
        """Test Config initialization."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com"
        )
        
        assert config.cloudflare_api_key == "test_key"
        assert config.cloudflare_zone_id == "test_zone"
        assert config.subdomain == "test"
        assert config.domain == "example.com"
        assert config.check_interval == 60  # Default
        assert config.log_level == "INFO"  # Default
        assert config.timeout == 30  # Default
    
    def test_full_domain_property(self):
        """Test full_domain property."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com"
        )
        
        assert config.full_domain == "test.example.com"
    
    @patch.dict(os.environ, {
        'CLOUDFLARE_API_KEY': 'env_test_key',
        'CLOUDFLARE_ZONE_ID': 'env_test_zone',
        'SUBDOMAIN': 'env_test',
        'DOMAIN': 'env_example.com',
        'CHECK_INTERVAL': '120',
        'LOG_LEVEL': 'DEBUG',
        'TIMEOUT': '45'
    })
    def test_from_env_success(self):
        """Test successful configuration from environment variables."""
        config = Config.from_env()
        
        assert config.cloudflare_api_key == "env_test_key"
        assert config.cloudflare_zone_id == "env_test_zone"
        assert config.subdomain == "env_test"
        assert config.domain == "env_example.com"
        assert config.check_interval == 120
        assert config.log_level == "DEBUG"
        assert config.timeout == 45
    
    @patch.dict(os.environ, {
        'CLOUDFLARE_API_KEY': 'test_key',
        'CLOUDFLARE_ZONE_ID': 'test_zone'
    })
    def test_from_env_with_defaults(self):
        """Test configuration from environment with defaults."""
        config = Config.from_env()
        
        assert config.cloudflare_api_key == "test_key"
        assert config.cloudflare_zone_id == "test_zone"
        assert config.subdomain == "subdomain"  # Default
        assert config.domain == "example.com"  # Default
        assert config.check_interval == 60  # Default
        assert config.log_level == "INFO"  # Default
        assert config.timeout == 30  # Default
    
    @patch.dict(os.environ, {}, clear=True)
    def test_from_env_missing_required(self):
        """Test configuration from environment with missing required variables."""
        with pytest.raises(ValueError) as exc_info:
            Config.from_env()
        
        assert "CLOUDFLARE_API_KEY" in str(exc_info.value)
    
    @patch.dict(os.environ, {
        'CLOUDFLARE_API_KEY': 'test_key'
    }, clear=True)
    def test_from_env_missing_zone_id(self):
        """Test configuration from environment with missing zone ID."""
        with pytest.raises(ValueError) as exc_info:
            Config.from_env()
        
        assert "CLOUDFLARE_ZONE_ID" in str(exc_info.value)
    
    @patch.dict(os.environ, {
        'CLOUDFLARE_API_KEY': 'test_key',
        'CLOUDFLARE_ZONE_ID': 'test_zone',
        'CHECK_INTERVAL': 'invalid'
    })
    def test_from_env_invalid_check_interval(self):
        """Test configuration with invalid check interval."""
        config = Config.from_env()
        
        # Should fall back to default
        assert config.check_interval == 60
    
    @patch.dict(os.environ, {
        'CLOUDFLARE_API_KEY': 'test_key',
        'CLOUDFLARE_ZONE_ID': 'test_zone',
        'TIMEOUT': 'invalid'
    })
    def test_from_env_invalid_timeout(self):
        """Test configuration with invalid timeout."""
        config = Config.from_env()
        
        # Should fall back to default
        assert config.timeout == 30
    
    def test_validate_success(self):
        """Test successful configuration validation."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com",
            check_interval=60,
            log_level="INFO",
            timeout=30
        )
        
        assert config.validate() == True
    
    def test_validate_missing_api_key(self):
        """Test validation with missing API key."""
        config = Config(
            cloudflare_api_key="",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com"
        )
        
        assert config.validate() == False
    
    def test_validate_missing_zone_id(self):
        """Test validation with missing zone ID."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="",
            subdomain="test",
            domain="example.com"
        )
        
        assert config.validate() == False
    
    def test_validate_missing_subdomain(self):
        """Test validation with missing subdomain."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="",
            domain="example.com"
        )
        
        assert config.validate() == False
    
    def test_validate_missing_domain(self):
        """Test validation with missing domain."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain=""
        )
        
        assert config.validate() == False
    
    def test_validate_invalid_check_interval(self):
        """Test validation with invalid check interval."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com",
            check_interval=0
        )
        
        assert config.validate() == False
    
    def test_validate_invalid_timeout(self):
        """Test validation with invalid timeout."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com",
            timeout=0
        )
        
        assert config.validate() == False
    
    def test_validate_invalid_log_level(self):
        """Test validation with invalid log level."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com",
            log_level="INVALID"
        )
        
        assert config.validate() == False
    
    @patch('logging.basicConfig')
    def test_setup_logging(self, mock_basic_config):
        """Test logging setup."""
        config = Config(
            cloudflare_api_key="test_key",
            cloudflare_zone_id="test_zone",
            subdomain="test",
            domain="example.com",
            log_level="DEBUG"
        )
        
        config.setup_logging()
        
        mock_basic_config.assert_called_once()
        call_args = mock_basic_config.call_args
        assert call_args[1]['level'] == 10  # DEBUG level
        assert 'format' in call_args[1]
        assert 'datefmt' in call_args[1]
    
    def test_str_representation(self):
        """Test string representation of config."""
        config = Config(
            cloudflare_api_key="test_key_12345",
            cloudflare_zone_id="test_zone_67890",
            subdomain="test",
            domain="example.com",
            check_interval=60,
            log_level="INFO",
            timeout=30
        )
        
        str_repr = str(config)
        
        # Should not contain sensitive data
        assert "test_key_12345" not in str_repr
        assert "test_zone_67890" not in str_repr
        assert "test_zone_67890"[:8] in str_repr  # Partial zone ID should be visible
        assert "test" in str_repr
        assert "example.com" in str_repr
        assert "60" in str_repr
        assert "INFO" in str_repr
        assert "30" in str_repr
