"""
Unit tests for SafePerformanceTester
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
import asyncio
from backend.services.safe_performance_tester import SafePerformanceTester


class TestSafePerformanceTester:
    """Test cases for SafePerformanceTester"""

    def setup_method(self):
        """Setup for each test method"""
        self.tester = SafePerformanceTester()

    def test_init(self):
        """Test SafePerformanceTester initialization"""
        # Assert
        assert self.tester.max_concurrent_tests == 5
        assert self.tester.rate_limit_delay == 1.0
        assert self.tester.circuit_breaker_threshold == 5
        assert self.tester.circuit_breaker_timeout == 60
        assert self.tester.cluster_load_threshold == 0.8

    @pytest.mark.asyncio
    async def test_ping_test_success(self):
        """Test successful ping test with safety checks"""
        # Arrange
        target_ip = "8.8.8.8"
        
        with patch.object(self.tester, '_check_cluster_load') as mock_load, \
             patch.object(self.tester, '_check_circuit_breaker') as mock_circuit, \
             patch.object(self.tester, '_rate_limit') as mock_rate, \
             patch('asyncio.create_subprocess_exec') as mock_subprocess:
            
            mock_load.return_value = True
            mock_circuit.return_value = True
            mock_rate.return_value = None
            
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
            mock_load.assert_called_once()
            mock_circuit.assert_called_once()
            mock_rate.assert_called_once()

    @pytest.mark.asyncio
    async def test_ping_test_cluster_load_high(self):
        """Test ping test with high cluster load"""
        # Arrange
        target_ip = "8.8.8.8"
        
        with patch.object(self.tester, '_check_cluster_load') as mock_load:
            mock_load.return_value = False  # High cluster load

            # Act
            result = await self.tester.ping_test(target_ip)

            # Assert
            assert result["status"] == "skipped"
            assert "cluster load" in result["reason"].lower()

    @pytest.mark.asyncio
    async def test_ping_test_circuit_breaker_open(self):
        """Test ping test with circuit breaker open"""
        # Arrange
        target_ip = "8.8.8.8"
        
        with patch.object(self.tester, '_check_cluster_load') as mock_load, \
             patch.object(self.tester, '_check_circuit_breaker') as mock_circuit:
            
            mock_load.return_value = True
            mock_circuit.return_value = False  # Circuit breaker open

            # Act
            result = await self.tester.ping_test(target_ip)

            # Assert
            assert result["status"] == "skipped"
            assert "circuit breaker" in result["reason"].lower()

    @pytest.mark.asyncio
    async def test_http_test_success(self):
        """Test successful HTTP test with safety checks"""
        # Arrange
        target_url = "http://httpbin.org/get"
        
        with patch.object(self.tester, '_check_cluster_load') as mock_load, \
             patch.object(self.tester, '_check_circuit_breaker') as mock_circuit, \
             patch.object(self.tester, '_rate_limit') as mock_rate, \
             patch('aiohttp.ClientSession.get') as mock_get:
            
            mock_load.return_value = True
            mock_circuit.return_value = True
            mock_rate.return_value = None
            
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
    async def test_dns_test_success(self):
        """Test successful DNS test with safety checks"""
        # Arrange
        target_hostname = "google.com"
        
        with patch.object(self.tester, '_check_cluster_load') as mock_load, \
             patch.object(self.tester, '_check_circuit_breaker') as mock_circuit, \
             patch.object(self.tester, '_rate_limit') as mock_rate, \
             patch('asyncio.create_subprocess_exec') as mock_subprocess:
            
            mock_load.return_value = True
            mock_circuit.return_value = True
            mock_rate.return_value = None
            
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
    async def test_batch_test_connectivity_with_concurrency_limit(self):
        """Test batch connectivity test with concurrency limit"""
        # Arrange
        targets = [{"ip": f"8.8.8.{i}", "name": f"Target {i}"} for i in range(10)]
        
        with patch.object(self.tester, '_check_cluster_load') as mock_load, \
             patch.object(self.tester, '_check_circuit_breaker') as mock_circuit, \
             patch.object(self.tester, '_rate_limit') as mock_rate, \
             patch('asyncio.create_subprocess_exec') as mock_subprocess:
            
            mock_load.return_value = True
            mock_circuit.return_value = True
            mock_rate.return_value = None
            
            mock_process = Mock()
            mock_process.returncode = 0
            mock_process.communicate.return_value = (
                b"3 packets transmitted, 3 received, 0% packet loss, time 2001ms\nrtt min/avg/max/mdev = 1.234/1.456/1.678/0.222 ms",
                b""
            )
            mock_subprocess.return_value = mock_process

            # Act
            result = await self.tester.batch_test_connectivity(targets)

            # Assert
            assert "ping" in result
            assert result["ping"]["status"] == "success"
            assert len(result["ping"]["results"]) == 10

    @pytest.mark.asyncio
    async def test_batch_test_connectivity_with_failures(self):
        """Test batch connectivity test with some failures"""
        # Arrange
        targets = [
            {"ip": "8.8.8.8", "name": "Valid IP"},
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
        
        with patch.object(self.tester, '_check_cluster_load') as mock_load, \
             patch.object(self.tester, '_check_circuit_breaker') as mock_circuit, \
             patch.object(self.tester, '_rate_limit') as mock_rate, \
             patch.object(self.tester, 'ping_test') as mock_ping:
            
            mock_load.return_value = True
            mock_circuit.return_value = True
            mock_rate.return_value = None
            mock_ping.side_effect = mock_ping_side_effect

            # Act
            result = await self.tester.batch_test_connectivity(targets)

            # Assert
            assert "ping" in result
            assert len(result["ping"]["results"]) == 2
            assert result["ping"]["results"][0]["status"] == "success"
            assert result["ping"]["results"][1]["status"] == "error"

    def test_check_cluster_load_low(self):
        """Test cluster load check with low load"""
        # Arrange
        with patch.object(self.tester, '_get_cluster_metrics') as mock_metrics:
            mock_metrics.return_value = {
                "cpu_usage": 0.3,
                "memory_usage": 0.4,
                "network_usage": 0.2
            }

            # Act
            result = self.tester._check_cluster_load()

            # Assert
            assert result is True

    def test_check_cluster_load_high(self):
        """Test cluster load check with high load"""
        # Arrange
        with patch.object(self.tester, '_get_cluster_metrics') as mock_metrics:
            mock_metrics.return_value = {
                "cpu_usage": 0.9,
                "memory_usage": 0.8,
                "network_usage": 0.7
            }

            # Act
            result = self.tester._check_cluster_load()

            # Assert
            assert result is False

    def test_check_cluster_load_exception(self):
        """Test cluster load check with exception"""
        # Arrange
        with patch.object(self.tester, '_get_cluster_metrics') as mock_metrics:
            mock_metrics.side_effect = Exception("Metrics unavailable")

            # Act
            result = self.tester._check_cluster_load()

            # Assert
            assert result is True  # Default to allowing tests when metrics unavailable

    def test_check_circuit_breaker_closed(self):
        """Test circuit breaker check when closed"""
        # Arrange
        self.tester.failure_count = 2
        self.tester.circuit_breaker_threshold = 5

        # Act
        result = self.tester._check_circuit_breaker()

        # Assert
        assert result is True

    def test_check_circuit_breaker_open(self):
        """Test circuit breaker check when open"""
        # Arrange
        self.tester.failure_count = 6
        self.tester.circuit_breaker_threshold = 5
        self.tester.circuit_breaker_open_time = 0  # Just opened

        # Act
        result = self.tester._check_circuit_breaker()

        # Assert
        assert result is False

    def test_check_circuit_breaker_timeout(self):
        """Test circuit breaker check after timeout"""
        # Arrange
        import time
        self.tester.failure_count = 6
        self.tester.circuit_breaker_threshold = 5
        self.tester.circuit_breaker_open_time = time.time() - 70  # 70 seconds ago

        # Act
        result = self.tester._check_circuit_breaker()

        # Assert
        assert result is True  # Should be closed after timeout

    def test_record_success(self):
        """Test recording successful test"""
        # Arrange
        self.tester.failure_count = 3

        # Act
        self.tester._record_success()

        # Assert
        assert self.tester.failure_count == 0
        assert self.tester.circuit_breaker_open_time is None

    def test_record_failure(self):
        """Test recording failed test"""
        # Arrange
        self.tester.failure_count = 2

        # Act
        self.tester._record_failure()

        # Assert
        assert self.tester.failure_count == 3

    def test_record_failure_circuit_breaker_open(self):
        """Test recording failure that opens circuit breaker"""
        # Arrange
        self.tester.failure_count = 4
        self.tester.circuit_breaker_threshold = 5

        # Act
        self.tester._record_failure()

        # Assert
        assert self.tester.failure_count == 5
        assert self.tester.circuit_breaker_open_time is not None

    @pytest.mark.asyncio
    async def test_rate_limit(self):
        """Test rate limiting"""
        # Arrange
        self.tester.rate_limit_delay = 0.1
        start_time = asyncio.get_event_loop().time()

        # Act
        await self.tester._rate_limit()
        end_time = asyncio.get_event_loop().time()

        # Assert
        assert end_time - start_time >= 0.1

    def test_get_cluster_metrics_success(self):
        """Test successful cluster metrics retrieval"""
        # Arrange
        with patch('subprocess.run') as mock_run:
            mock_result = Mock()
            mock_result.returncode = 0
            mock_result.stdout = '{"cpu_usage": 0.3, "memory_usage": 0.4, "network_usage": 0.2}'
            mock_run.return_value = mock_result

            # Act
            result = self.tester._get_cluster_metrics()

            # Assert
            assert result["cpu_usage"] == 0.3
            assert result["memory_usage"] == 0.4
            assert result["network_usage"] == 0.2

    def test_get_cluster_metrics_failure(self):
        """Test failed cluster metrics retrieval"""
        # Arrange
        with patch('subprocess.run') as mock_run:
            mock_result = Mock()
            mock_result.returncode = 1
            mock_result.stdout = ""
            mock_run.return_value = mock_result

            # Act
            result = self.tester._get_cluster_metrics()

            # Assert
            assert result["cpu_usage"] == 0.0
            assert result["memory_usage"] == 0.0
            assert result["network_usage"] == 0.0

    def test_get_cluster_metrics_exception(self):
        """Test cluster metrics retrieval with exception"""
        # Arrange
        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = Exception("Command failed")

            # Act
            result = self.tester._get_cluster_metrics()

            # Assert
            assert result["cpu_usage"] == 0.0
            assert result["memory_usage"] == 0.0
            assert result["network_usage"] == 0.0

    def test_validate_test_targets_valid(self):
        """Test validation of valid test targets"""
        # Arrange
        targets = [
            {"ip": "8.8.8.8", "name": "Google DNS"},
            {"ip": "1.1.1.1", "name": "Cloudflare DNS"}
        ]

        # Act
        result = self.tester._validate_test_targets(targets)

        # Assert
        assert result is True

    def test_validate_test_targets_invalid(self):
        """Test validation of invalid test targets"""
        # Arrange
        targets = [
            {"ip": "256.256.256.256", "name": "Invalid IP"},
            {"ip": "192.168.1.999", "name": "Another Invalid IP"}
        ]

        # Act
        result = self.tester._validate_test_targets(targets)

        # Assert
        assert result is False

    def test_validate_test_targets_empty(self):
        """Test validation of empty test targets"""
        # Arrange
        targets = []

        # Act
        result = self.tester._validate_test_targets(targets)

        # Assert
        assert result is False

    def test_validate_test_targets_too_many(self):
        """Test validation of too many test targets"""
        # Arrange
        targets = [{"ip": f"8.8.8.{i}", "name": f"Target {i}"} for i in range(100)]

        # Act
        result = self.tester._validate_test_targets(targets)

        # Assert
        assert result is False

    def test_get_safety_status(self):
        """Test getting safety status"""
        # Act
        status = self.tester.get_safety_status()

        # Assert
        assert "circuit_breaker_open" in status
        assert "failure_count" in status
        assert "cluster_load_ok" in status
        assert "concurrent_tests" in status

    def test_reset_circuit_breaker(self):
        """Test resetting circuit breaker"""
        # Arrange
        self.tester.failure_count = 5
        self.tester.circuit_breaker_open_time = 1234567890

        # Act
        self.tester.reset_circuit_breaker()

        # Assert
        assert self.tester.failure_count == 0
        assert self.tester.circuit_breaker_open_time is None

    def test_update_safety_parameters(self):
        """Test updating safety parameters"""
        # Arrange
        new_params = {
            "max_concurrent_tests": 10,
            "rate_limit_delay": 2.0,
            "circuit_breaker_threshold": 10,
            "circuit_breaker_timeout": 120,
            "cluster_load_threshold": 0.9
        }

        # Act
        self.tester.update_safety_parameters(new_params)

        # Assert
        assert self.tester.max_concurrent_tests == 10
        assert self.tester.rate_limit_delay == 2.0
        assert self.tester.circuit_breaker_threshold == 10
        assert self.tester.circuit_breaker_timeout == 120
        assert self.tester.cluster_load_threshold == 0.9
