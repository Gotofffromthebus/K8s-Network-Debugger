"""
Unit tests for PerformanceTester
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
import asyncio
from backend.services.performance_tester import PerformanceTester


class TestPerformanceTester:
    """Test cases for PerformanceTester"""

    def setup_method(self):
        """Setup for each test method"""
        self.tester = PerformanceTester()

    def test_init(self):
        """Test PerformanceTester initialization"""
        # Assert
        assert self.tester.timeout == 10
        assert self.tester.max_retries == 3

    @pytest.mark.asyncio
    async def test_ping_test_success(self):
        """Test successful ping test"""
        # Arrange
        target_ip = "8.8.8.8"
        
        with patch('asyncio.create_subprocess_exec') as mock_subprocess:
            mock_process = Mock()
            mock_process.returncode = 0
            mock_process.communicate.return_value = (
                b"3 packets transmitted, 3 received, 0% packet loss, time 2001ms\nrtt min/avg/max/mdev = 1.234/1.456/1.678/0.222 ms",
                b""
            )
            mock_subprocess.return_value = mock_process

            # Act
            result = await self.tester.ping_test(target_ip)

            # Assert
            assert result["status"] == "success"
            assert "latency_ms" in result
            assert "packet_loss" in result
            assert result["packet_loss"] == 0

    @pytest.mark.asyncio
    async def test_ping_test_failure(self):
        """Test failed ping test"""
        # Arrange
        target_ip = "192.168.1.999"  # Invalid IP
        
        with patch('asyncio.create_subprocess_exec') as mock_subprocess:
            mock_process = Mock()
            mock_process.returncode = 1
            mock_process.communicate.return_value = (b"", b"ping: cannot resolve 192.168.1.999")
            mock_subprocess.return_value = mock_process

            # Act
            result = await self.tester.ping_test(target_ip)

            # Assert
            assert result["status"] == "error"
            assert "error" in result

    @pytest.mark.asyncio
    async def test_ping_test_timeout(self):
        """Test ping test timeout"""
        # Arrange
        target_ip = "8.8.8.8"
        
        with patch('asyncio.create_subprocess_exec') as mock_subprocess:
            mock_process = Mock()
            mock_process.communicate.side_effect = asyncio.TimeoutError()
            mock_subprocess.return_value = mock_process

            # Act
            result = await self.tester.ping_test(target_ip)

            # Assert
            assert result["status"] == "error"
            assert "timeout" in result["error"].lower()

    @pytest.mark.asyncio
    async def test_http_test_success(self):
        """Test successful HTTP test"""
        # Arrange
        target_url = "http://httpbin.org/get"
        
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_response = Mock()
            mock_response.status = 200
            mock_response.headers = {"content-type": "application/json"}
            mock_response.text.return_value = '{"test": "data"}'
            mock_get.return_value.__aenter__.return_value = mock_response

            # Act
            result = await self.tester.http_test(target_url)

            # Assert
            assert result["status"] == "success"
            assert result["status_code"] == 200
            assert "response_time_ms" in result

    @pytest.mark.asyncio
    async def test_http_test_failure(self):
        """Test failed HTTP test"""
        # Arrange
        target_url = "http://invalid-url-that-does-not-exist.com"
        
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_get.side_effect = Exception("Connection failed")

            # Act
            result = await self.tester.http_test(target_url)

            # Assert
            assert result["status"] == "error"
            assert "error" in result

    @pytest.mark.asyncio
    async def test_http_test_timeout(self):
        """Test HTTP test timeout"""
        # Arrange
        target_url = "http://httpbin.org/delay/10"
        
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_get.side_effect = asyncio.TimeoutError()

            # Act
            result = await self.tester.http_test(target_url)

            # Assert
            assert result["status"] == "error"
            assert "timeout" in result["error"].lower()

    @pytest.mark.asyncio
    async def test_dns_test_success(self):
        """Test successful DNS test"""
        # Arrange
        target_hostname = "google.com"
        
        with patch('asyncio.create_subprocess_exec') as mock_subprocess:
            mock_process = Mock()
            mock_process.returncode = 0
            mock_process.communicate.return_value = (
                b"google.com. 300 IN A 142.250.191.14",
                b""
            )
            mock_subprocess.return_value = mock_process

            # Act
            result = await self.tester.dns_test(target_hostname)

            # Assert
            assert result["status"] == "success"
            assert "resolution_time_ms" in result
            assert "resolved_ips" in result

    @pytest.mark.asyncio
    async def test_dns_test_failure(self):
        """Test failed DNS test"""
        # Arrange
        target_hostname = "invalid-hostname-that-does-not-exist.com"
        
        with patch('asyncio.create_subprocess_exec') as mock_subprocess:
            mock_process = Mock()
            mock_process.returncode = 1
            mock_process.communicate.return_value = (b"", b"Host not found")
            mock_subprocess.return_value = mock_process

            # Act
            result = await self.tester.dns_test(target_hostname)

            # Assert
            assert result["status"] == "error"
            assert "error" in result

    @pytest.mark.asyncio
    async def test_bandwidth_test_success(self):
        """Test successful bandwidth test"""
        # Arrange
        target_url = "http://httpbin.org/bytes/1024"
        
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_response = Mock()
            mock_response.status = 200
            mock_response.headers = {"content-length": "1024"}
            mock_response.read.return_value = b"x" * 1024
            mock_get.return_value.__aenter__.return_value = mock_response

            # Act
            result = await self.tester.bandwidth_test(target_url)

            # Assert
            assert result["status"] == "success"
            assert "bandwidth_mbps" in result
            assert "bytes_transferred" in result

    @pytest.mark.asyncio
    async def test_bandwidth_test_failure(self):
        """Test failed bandwidth test"""
        # Arrange
        target_url = "http://invalid-url.com"
        
        with patch('aiohttp.ClientSession.get') as mock_get:
            mock_get.side_effect = Exception("Connection failed")

            # Act
            result = await self.tester.bandwidth_test(target_url)

            # Assert
            assert result["status"] == "error"
            assert "error" in result

    @pytest.mark.asyncio
    async def test_batch_test_connectivity_success(self):
        """Test successful batch connectivity test"""
        # Arrange
        targets = [
            {"ip": "8.8.8.8", "name": "Google DNS"},
            {"ip": "1.1.1.1", "name": "Cloudflare DNS"}
        ]
        
        with patch.object(self.tester, 'ping_test') as mock_ping:
            mock_ping.return_value = {
                "status": "success",
                "latency_ms": 1.5,
                "packet_loss": 0
            }

            # Act
            result = await self.tester.batch_test_connectivity(targets)

            # Assert
            assert "ping" in result
            assert result["ping"]["status"] == "success"
            assert len(result["ping"]["results"]) == 2

    @pytest.mark.asyncio
    async def test_batch_test_connectivity_partial_failure(self):
        """Test batch connectivity test with partial failures"""
        # Arrange
        targets = [
            {"ip": "8.8.8.8", "name": "Google DNS"},
            {"ip": "192.168.1.999", "name": "Invalid IP"}
        ]
        
        def mock_ping_side_effect(target_ip):
            if target_ip == "8.8.8.8":
                return {
                    "status": "success",
                    "latency_ms": 1.5,
                    "packet_loss": 0
                }
            else:
                return {
                    "status": "error",
                    "error": "Invalid IP"
                }
        
        with patch.object(self.tester, 'ping_test') as mock_ping:
            mock_ping.side_effect = mock_ping_side_effect

            # Act
            result = await self.tester.batch_test_connectivity(targets)

            # Assert
            assert "ping" in result
            assert len(result["ping"]["results"]) == 2
            assert result["ping"]["results"][0]["status"] == "success"
            assert result["ping"]["results"][1]["status"] == "error"

    @pytest.mark.asyncio
    async def test_comprehensive_test_success(self):
        """Test successful comprehensive test"""
        # Arrange
        target_ip = "8.8.8.8"
        target_url = "http://httpbin.org/get"
        target_hostname = "google.com"
        
        with patch.object(self.tester, 'ping_test') as mock_ping, \
             patch.object(self.tester, 'http_test') as mock_http, \
             patch.object(self.tester, 'dns_test') as mock_dns:
            
            mock_ping.return_value = {
                "status": "success",
                "latency_ms": 1.5,
                "packet_loss": 0
            }
            mock_http.return_value = {
                "status": "success",
                "response_time_ms": 50,
                "status_code": 200
            }
            mock_dns.return_value = {
                "status": "success",
                "resolution_time_ms": 10,
                "resolved_ips": ["8.8.8.8"]
            }

            # Act
            result = await self.tester.comprehensive_test(target_ip, target_url, target_hostname)

            # Assert
            assert "ping" in result
            assert "http" in result
            assert "dns" in result
            assert result["ping"]["status"] == "success"
            assert result["http"]["status"] == "success"
            assert result["dns"]["status"] == "success"

    def test_parse_ping_output_success(self):
        """Test successful ping output parsing"""
        # Arrange
        ping_output = "3 packets transmitted, 3 received, 0% packet loss, time 2001ms\nrtt min/avg/max/mdev = 1.234/1.456/1.678/0.222 ms"

        # Act
        result = self.tester._parse_ping_output(ping_output)

        # Assert
        assert result["latency_ms"] == 1.456
        assert result["packet_loss"] == 0

    def test_parse_ping_output_with_loss(self):
        """Test ping output parsing with packet loss"""
        # Arrange
        ping_output = "3 packets transmitted, 2 received, 33% packet loss, time 2001ms\nrtt min/avg/max/mdev = 1.234/1.456/1.678/0.222 ms"

        # Act
        result = self.tester._parse_ping_output(ping_output)

        # Assert
        assert result["latency_ms"] == 1.456
        assert result["packet_loss"] == 33

    def test_parse_ping_output_invalid(self):
        """Test ping output parsing with invalid output"""
        # Arrange
        ping_output = "invalid ping output"

        # Act
        result = self.tester._parse_ping_output(ping_output)

        # Assert
        assert result["latency_ms"] == 0
        assert result["packet_loss"] == 100

    def test_parse_dns_output_success(self):
        """Test successful DNS output parsing"""
        # Arrange
        dns_output = "google.com. 300 IN A 142.250.191.14\ngoogle.com. 300 IN A 142.250.191.15"

        # Act
        result = self.tester._parse_dns_output(dns_output)

        # Assert
        assert "142.250.191.14" in result["resolved_ips"]
        assert "142.250.191.15" in result["resolved_ips"]

    def test_parse_dns_output_no_results(self):
        """Test DNS output parsing with no results"""
        # Arrange
        dns_output = ""

        # Act
        result = self.tester._parse_dns_output(dns_output)

        # Assert
        assert result["resolved_ips"] == []

    def test_calculate_bandwidth_mbps(self):
        """Test bandwidth calculation"""
        # Arrange
        bytes_transferred = 1024 * 1024  # 1 MB
        time_seconds = 1.0

        # Act
        bandwidth = self.tester._calculate_bandwidth_mbps(bytes_transferred, time_seconds)

        # Assert
        assert bandwidth == 8.0  # 1 MB/s = 8 Mbps

    def test_calculate_bandwidth_mbps_zero_time(self):
        """Test bandwidth calculation with zero time"""
        # Arrange
        bytes_transferred = 1024
        time_seconds = 0.0

        # Act
        bandwidth = self.tester._calculate_bandwidth_mbps(bytes_transferred, time_seconds)

        # Assert
        assert bandwidth == 0.0

    def test_validate_target_ip_valid(self):
        """Test IP validation with valid IP"""
        # Arrange
        valid_ips = ["8.8.8.8", "1.1.1.1", "192.168.1.1", "10.0.0.1"]

        # Act & Assert
        for ip in valid_ips:
            assert self.tester._validate_target_ip(ip) is True

    def test_validate_target_ip_invalid(self):
        """Test IP validation with invalid IP"""
        # Arrange
        invalid_ips = ["256.256.256.256", "192.168.1.999", "invalid-ip", ""]

        # Act & Assert
        for ip in invalid_ips:
            assert self.tester._validate_target_ip(ip) is False

    def test_validate_target_url_valid(self):
        """Test URL validation with valid URL"""
        # Arrange
        valid_urls = [
            "http://example.com",
            "https://example.com",
            "http://192.168.1.1:8080",
            "https://api.example.com/v1/test"
        ]

        # Act & Assert
        for url in valid_urls:
            assert self.tester._validate_target_url(url) is True

    def test_validate_target_url_invalid(self):
        """Test URL validation with invalid URL"""
        # Arrange
        invalid_urls = ["invalid-url", "ftp://example.com", "", "not-a-url"]

        # Act & Assert
        for url in invalid_urls:
            assert self.tester._validate_target_url(url) is False

    def test_validate_target_hostname_valid(self):
        """Test hostname validation with valid hostname"""
        # Arrange
        valid_hostnames = [
            "google.com",
            "api.example.com",
            "test-service.default.svc.cluster.local",
            "localhost"
        ]

        # Act & Assert
        for hostname in valid_hostnames:
            assert self.tester._validate_target_hostname(hostname) is True

    def test_validate_target_hostname_invalid(self):
        """Test hostname validation with invalid hostname"""
        # Arrange
        invalid_hostnames = ["", "invalid hostname with spaces", "192.168.1.1"]

        # Act & Assert
        for hostname in invalid_hostnames:
            assert self.tester._validate_target_hostname(hostname) is False
