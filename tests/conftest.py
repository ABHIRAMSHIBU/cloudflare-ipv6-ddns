"""Pytest configuration and shared fixtures."""

import pytest
import os
import tempfile
from unittest.mock import Mock, patch
from src.config import Config


@pytest.fixture
def sample_config():
    """Create a sample configuration for testing."""
    return Config(
        cloudflare_api_key="test_api_key_12345",
        cloudflare_zone_id="test_zone_id_67890",
        cloudflare_record_id="test_record_id_abcdef",
        subdomain="test",
        domain="example.com",
        check_interval=30,
        log_level="DEBUG",
        timeout=10
    )


@pytest.fixture
def temp_env_file():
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


@pytest.fixture
def mock_ipv6_response():
    """Mock response for IPv6 detection services."""
    return "2001:db8::1"


@pytest.fixture
def mock_cloudflare_response():
    """Mock response for Cloudflare API calls."""
    return {
        "success": True,
        "result": {
            "id": "test_record_id_abcdef",
            "name": "test.example.com",
            "content": "2001:db8::1",
            "type": "AAAA",
            "ttl": 1,
            "proxied": False
        }
    }


@pytest.fixture
def mock_cloudflare_list_response():
    """Mock response for Cloudflare API list calls."""
    return {
        "success": True,
        "result": [
            {
                "id": "test_record_id_abcdef",
                "name": "test.example.com",
                "content": "2001:db8::1",
                "type": "AAAA",
                "ttl": 1,
                "proxied": False
            }
        ]
    }


@pytest.fixture
def mock_requests_get():
    """Mock requests.get for testing HTTP calls."""
    with patch('requests.get') as mock_get:
        yield mock_get


@pytest.fixture
def mock_requests_post():
    """Mock requests.post for testing HTTP calls."""
    with patch('requests.post') as mock_post:
        yield mock_post


@pytest.fixture
def mock_requests_put():
    """Mock requests.put for testing HTTP calls."""
    with patch('requests.put') as mock_put:
        yield mock_put


@pytest.fixture
def mock_requests_delete():
    """Mock requests.delete for testing HTTP calls."""
    with patch('requests.delete') as mock_delete:
        yield mock_delete


@pytest.fixture
def mock_socket():
    """Mock socket for testing local IPv6 detection."""
    with patch('socket.socket') as mock_socket:
        mock_sock = Mock()
        mock_sock.getsockname.return_value = ("2001:db8::1", 80)
        mock_socket.return_value.__enter__.return_value = mock_sock
        yield mock_socket
