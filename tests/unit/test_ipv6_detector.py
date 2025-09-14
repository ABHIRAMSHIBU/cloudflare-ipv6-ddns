"""Unit tests for IPv6 detector module."""

import pytest
import socket
from unittest.mock import Mock, patch, MagicMock
from src.ipv6_detector import IPv6Detector


class TestIPv6Detector:
    """Test cases for IPv6Detector class."""
    
    def test_init(self):
        """Test IPv6Detector initialization."""
        detector = IPv6Detector(timeout=5)
        assert detector.timeout == 5
        assert len(detector.ipv6_services) > 0
    
    def test_is_valid_ipv6(self):
        """Test IPv6 address validation."""
        detector = IPv6Detector()
        
        # Valid IPv6 addresses
        assert detector._is_valid_ipv6("2001:db8::1") == True
        assert detector._is_valid_ipv6("::1") == True
        assert detector._is_valid_ipv6("2001:0db8:85a3:0000:0000:8a2e:0370:7334") == True
        assert detector._is_valid_ipv6("2001:db8:85a3::8a2e:370:7334") == True
        
        # Invalid IPv6 addresses
        assert detector._is_valid_ipv6("192.168.1.1") == False  # IPv4
        assert detector._is_valid_ipv6("invalid") == False
        assert detector._is_valid_ipv6("") == False
        assert detector._is_valid_ipv6("2001:db8::gggg") == False  # Invalid hex
    
    @patch('requests.get')
    def test_get_ipv6_from_service_success(self, mock_get):
        """Test successful IPv6 detection from service."""
        detector = IPv6Detector()
        
        # Mock successful response
        mock_response = Mock()
        mock_response.text = "2001:db8::1\n"
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = detector._get_ipv6_from_service("https://api64.ipify.org")
        
        assert result == "2001:db8::1"
        mock_get.assert_called_once_with("https://api64.ipify.org", timeout=10)
    
    @patch('requests.get')
    def test_get_ipv6_from_service_multiple_ips(self, mock_get):
        """Test IPv6 detection with multiple IPs in response."""
        detector = IPv6Detector()
        
        # Mock response with multiple IPs
        mock_response = Mock()
        mock_response.text = "192.168.1.1\n2001:db8::1\n10.0.0.1"
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = detector._get_ipv6_from_service("https://api64.ipify.org")
        
        assert result == "2001:db8::1"  # Should return the first IPv6
    
    @patch('requests.get')
    def test_get_ipv6_from_service_request_exception(self, mock_get):
        """Test IPv6 detection with request exception."""
        detector = IPv6Detector()
        
        # Mock request exception
        mock_get.side_effect = Exception("Connection error")
        
        # The method should catch the exception and return None
        result = detector._get_ipv6_from_service("https://api64.ipify.org")
        
        assert result is None
    
    @patch('socket.socket')
    def test_get_local_ipv6_success(self, mock_socket):
        """Test successful local IPv6 detection."""
        detector = IPv6Detector()
        
        # Mock socket
        mock_sock = Mock()
        mock_sock.getsockname.return_value = ("2001:db8::1", 80)
        mock_socket.return_value.__enter__.return_value = mock_sock
        
        result = detector._get_local_ipv6()
        
        assert result == "2001:db8::1"
    
    @patch('socket.socket')
    def test_get_local_ipv6_exception(self, mock_socket):
        """Test local IPv6 detection with exception."""
        detector = IPv6Detector()
        
        # Mock socket exception
        mock_socket.side_effect = Exception("Socket error")
        
        result = detector._get_local_ipv6()
        
        assert result is None
    
    @patch('src.ipv6_detector.IPv6Detector._get_ipv6_from_service')
    def test_get_public_ipv6_success(self, mock_get_service):
        """Test successful public IPv6 detection."""
        detector = IPv6Detector()
        
        # Mock successful service response
        mock_get_service.return_value = "2001:db8::1"
        
        result = detector.get_public_ipv6()
        
        assert result == "2001:db8::1"
        assert mock_get_service.call_count > 0
    
    @patch('src.ipv6_detector.IPv6Detector._get_ipv6_from_service')
    @patch('src.ipv6_detector.IPv6Detector._get_local_ipv6')
    def test_get_public_ipv6_fallback_to_local(self, mock_local, mock_service):
        """Test fallback to local IPv6 when services fail."""
        detector = IPv6Detector()
        
        # Mock service failures
        mock_service.return_value = None
        
        # Mock successful local detection
        mock_local.return_value = "2001:db8::2"
        
        result = detector.get_public_ipv6()
        
        assert result == "2001:db8::2"
        assert mock_local.called
    
    @patch('src.ipv6_detector.IPv6Detector._get_ipv6_from_service')
    @patch('src.ipv6_detector.IPv6Detector._get_local_ipv6')
    def test_get_public_ipv6_all_fail(self, mock_local, mock_service):
        """Test when all detection methods fail."""
        detector = IPv6Detector()
        
        # Mock all failures
        mock_service.return_value = None
        mock_local.return_value = None
        
        result = detector.get_public_ipv6()
        
        assert result is None
    
    @patch('src.ipv6_detector.IPv6Detector._get_ipv6_from_service')
    @patch('src.ipv6_detector.IPv6Detector._get_local_ipv6')
    def test_get_all_ipv6_addresses(self, mock_local, mock_service):
        """Test getting all available IPv6 addresses."""
        detector = IPv6Detector()
        
        # Mock multiple addresses
        mock_service.return_value = "2001:db8::1"
        mock_local.return_value = "2001:db8::2"
        
        result = detector.get_all_ipv6_addresses()
        
        assert len(result) >= 1
        assert "2001:db8::1" in result or "2001:db8::2" in result
    
    def test_ipv6_services_configured(self):
        """Test that IPv6 services are properly configured."""
        detector = IPv6Detector()
        
        assert len(detector.ipv6_services) > 0
        for service in detector.ipv6_services:
            assert service.startswith("https://")
    
    @patch('requests.get')
    def test_get_ipv6_from_service_http_error(self, mock_get):
        """Test IPv6 detection with HTTP error."""
        detector = IPv6Detector()
        
        # Mock HTTP error
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = Exception("HTTP 500")
        mock_get.return_value = mock_response
        
        # The method should catch the exception and return None
        result = detector._get_ipv6_from_service("https://api64.ipify.org")
        
        assert result is None
