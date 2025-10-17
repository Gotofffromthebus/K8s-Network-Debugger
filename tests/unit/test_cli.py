"""
Unit tests for CLI
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from cli import RealKNDCLI


class TestKNDCLI:
    """Test cases for KNDCLI"""

    def setup_method(self):
        """Setup for each test method"""
        self.cli = RealKNDCLI()

    @patch.object(RealKNDCLI, 'k8s_service')
    def test_check_connection_success(self, mock_k8s_service):
        """Test successful connection check"""
        # Arrange
        mock_k8s_service.check_cluster_connection.return_value = {
            "connected": True,
            "client_version": {"gitVersion": "v1.28.0"},
            "server_version": {"gitVersion": "v1.28.0"}
        }

        # Act
        result = self.cli.check_connection()

        # Assert
        assert result is True
        mock_k8s_service.check_cluster_connection.assert_called_once()

    @patch.object(RealKNDCLI, 'k8s_service')
    def test_check_connection_failure(self, mock_k8s_service):
        """Test failed connection check"""
        # Arrange
        mock_k8s_service.check_cluster_connection.return_value = {
            "connected": False,
            "error": "Connection failed"
        }

        # Act
        result = self.cli.check_connection()

        # Assert
        assert result is False
        mock_k8s_service.check_cluster_connection.assert_called_once()

    @patch.object(RealKNDCLI, 'analyzer')
    def test_analyze_namespace_success(self, mock_analyzer):
        """Test successful namespace analysis"""
        # Arrange
        mock_analyzer.comprehensive_analysis.return_value = {
            "health_score": 85,
            "issues": [
                {
                    "severity": "warning",
                    "category": "NetworkPolicy",
                    "title": "Potential connectivity issue",
                    "description": "NetworkPolicy may block traffic",
                    "recommendation": "Review NetworkPolicy configuration"
                }
            ],
            "recommendations": [
                {
                    "priority": "high",
                    "title": "Optimize network policies",
                    "description": "Consider allowing DNS traffic"
                }
            ],
            "performance_metrics": {
                "avg_latency_ms": 1.5,
                "packet_loss_percent": 0,
                "dns_resolution_ms": 10
            }
        }

        # Act
        result = self.cli.analyze_namespace("default")

        # Assert
        assert "health_score" in result
        assert result["health_score"] == 85
        mock_analyzer.comprehensive_analysis.assert_called_once_with("default")

    @patch.object(RealKNDCLI, 'analyzer')
    def test_analyze_namespace_failure(self, mock_analyzer):
        """Test failed namespace analysis"""
        # Arrange
        mock_analyzer.comprehensive_analysis.side_effect = Exception("Analysis failed")

        # Act
        result = self.cli.analyze_namespace("default")

        # Assert
        assert "error" in result
        assert result["error"] == "Analysis failed"

    @patch.object(RealKNDCLI, 'analyzer')
    def test_analyze_namespace_json_output(self, mock_analyzer):
        """Test namespace analysis with JSON output"""
        # Arrange
        mock_analyzer.comprehensive_analysis.return_value = {
            "health_score": 85,
            "issues": [],
            "recommendations": []
        }

        # Act
        result = self.cli.analyze_namespace("default", output_format="json")

        # Assert
        assert result == mock_analyzer.comprehensive_analysis.return_value

    def test_print_comprehensive_analysis(self):
        """Test printing comprehensive analysis results"""
        # Arrange
        analysis = {
            "health_score": 85,
            "issues": [
                {
                    "severity": "warning",
                    "category": "NetworkPolicy",
                    "title": "Potential connectivity issue",
                    "description": "NetworkPolicy may block traffic",
                    "recommendation": "Review NetworkPolicy configuration"
                }
            ],
            "recommendations": [
                {
                    "priority": "high",
                    "title": "Optimize network policies",
                    "description": "Consider allowing DNS traffic"
                }
            ],
            "performance_metrics": {
                "avg_latency_ms": 1.5,
                "packet_loss_percent": 0,
                "dns_resolution_ms": 10
            }
        }

        # Act & Assert - Should not raise any exceptions
        self.cli._print_comprehensive_analysis(analysis)

    def test_print_comprehensive_analysis_empty(self):
        """Test printing comprehensive analysis with empty results"""
        # Arrange
        analysis = {
            "health_score": 100,
            "issues": [],
            "recommendations": [],
            "performance_metrics": {}
        }

        # Act & Assert - Should not raise any exceptions
        self.cli._print_comprehensive_analysis(analysis)

    def test_print_comprehensive_analysis_with_error(self):
        """Test printing comprehensive analysis with error"""
        # Arrange
        analysis = {
            "error": "Analysis failed"
        }

        # Act & Assert - Should not raise any exceptions
        self.cli._print_comprehensive_analysis(analysis)

    def test_format_health_score_excellent(self):
        """Test health score formatting for excellent score"""
        # Arrange
        score = 95

        # Act
        result = self.cli._format_health_score(score)

        # Assert
        assert "🟢" in result
        assert "Excellent" in result

    def test_format_health_score_good(self):
        """Test health score formatting for good score"""
        # Arrange
        score = 80

        # Act
        result = self.cli._format_health_score(score)

        # Assert
        assert "🟡" in result
        assert "Good" in result

    def test_format_health_score_poor(self):
        """Test health score formatting for poor score"""
        # Arrange
        score = 30

        # Act
        result = self.cli._format_health_score(score)

        # Assert
        assert "🔴" in result
        assert "Poor" in result

    def test_format_severity_critical(self):
        """Test severity formatting for critical issues"""
        # Arrange
        severity = "critical"

        # Act
        result = self.cli._format_severity(severity)

        # Assert
        assert "🔴" in result
        assert "CRITICAL" in result

    def test_format_severity_warning(self):
        """Test severity formatting for warning issues"""
        # Arrange
        severity = "warning"

        # Act
        result = self.cli._format_severity(severity)

        # Assert
        assert "🟡" in result
        assert "WARNING" in result

    def test_format_severity_info(self):
        """Test severity formatting for info issues"""
        # Arrange
        severity = "info"

        # Act
        result = self.cli._format_severity(severity)

        # Assert
        assert "🔵" in result
        assert "INFO" in result

    def test_format_priority_high(self):
        """Test priority formatting for high priority"""
        # Arrange
        priority = "high"

        # Act
        result = self.cli._format_priority(priority)

        # Assert
        assert "🔴" in result
        assert "HIGH" in result

    def test_format_priority_medium(self):
        """Test priority formatting for medium priority"""
        # Arrange
        priority = "medium"

        # Act
        result = self.cli._format_priority(priority)

        # Assert
        assert "🟡" in result
        assert "MEDIUM" in result

    def test_format_priority_low(self):
        """Test priority formatting for low priority"""
        # Arrange
        priority = "low"

        # Act
        result = self.cli._format_priority(priority)

        # Assert
        assert "🔵" in result
        assert "LOW" in result

    def test_validate_namespace_valid(self):
        """Test namespace validation with valid namespace"""
        # Arrange
        valid_namespaces = ["default", "kube-system", "test-namespace", "my-app"]

        # Act & Assert
        for namespace in valid_namespaces:
            assert self.cli._validate_namespace(namespace) is True

    def test_validate_namespace_invalid(self):
        """Test namespace validation with invalid namespace"""
        # Arrange
        invalid_namespaces = ["", None, "invalid namespace", "namespace with spaces"]

        # Act & Assert
        for namespace in invalid_namespaces:
            assert self.cli._validate_namespace(namespace) is False

    def test_validate_output_format_valid(self):
        """Test output format validation with valid formats"""
        # Arrange
        valid_formats = ["text", "json"]

        # Act & Assert
        for format_type in valid_formats:
            assert self.cli._validate_output_format(format_type) is True

    def test_validate_output_format_invalid(self):
        """Test output format validation with invalid formats"""
        # Arrange
        invalid_formats = ["", None, "xml", "yaml", "invalid"]

        # Act & Assert
        for format_type in invalid_formats:
            assert self.cli._validate_output_format(format_type) is False

    def test_get_health_score_color_excellent(self):
        """Test health score color for excellent score"""
        # Arrange
        score = 95

        # Act
        color = self.cli._get_health_score_color(score)

        # Assert
        assert color == "green"

    def test_get_health_score_color_good(self):
        """Test health score color for good score"""
        # Arrange
        score = 80

        # Act
        color = self.cli._get_health_score_color(score)

        # Assert
        assert color == "yellow"

    def test_get_health_score_color_poor(self):
        """Test health score color for poor score"""
        # Arrange
        score = 30

        # Act
        color = self.cli._get_health_score_color(score)

        # Assert
        assert color == "red"

    def test_get_severity_color_critical(self):
        """Test severity color for critical issues"""
        # Arrange
        severity = "critical"

        # Act
        color = self.cli._get_severity_color(severity)

        # Assert
        assert color == "red"

    def test_get_severity_color_warning(self):
        """Test severity color for warning issues"""
        # Arrange
        severity = "warning"

        # Act
        color = self.cli._get_severity_color(severity)

        # Assert
        assert color == "yellow"

    def test_get_severity_color_info(self):
        """Test severity color for info issues"""
        # Arrange
        severity = "info"

        # Act
        color = self.cli._get_severity_color(severity)

        # Assert
        assert color == "blue"

    def test_get_priority_color_high(self):
        """Test priority color for high priority"""
        # Arrange
        priority = "high"

        # Act
        color = self.cli._get_priority_color(priority)

        # Assert
        assert color == "red"

    def test_get_priority_color_medium(self):
        """Test priority color for medium priority"""
        # Arrange
        priority = "medium"

        # Act
        color = self.cli._get_priority_color(priority)

        # Assert
        assert color == "yellow"

    def test_get_priority_color_low(self):
        """Test priority color for low priority"""
        # Arrange
        priority = "low"

        # Act
        color = self.cli._get_priority_color(priority)

        # Assert
        assert color == "blue"

    def test_truncate_text_short(self):
        """Test text truncation with short text"""
        # Arrange
        text = "Short text"
        max_length = 20

        # Act
        result = self.cli._truncate_text(text, max_length)

        # Assert
        assert result == "Short text"

    def test_truncate_text_long(self):
        """Test text truncation with long text"""
        # Arrange
        text = "This is a very long text that should be truncated"
        max_length = 20

        # Act
        result = self.cli._truncate_text(text, max_length)

        # Assert
        assert len(result) <= max_length
        assert result.endswith("...")

    def test_truncate_text_exact_length(self):
        """Test text truncation with exact length"""
        # Arrange
        text = "Exactly twenty chars"
        max_length = 20

        # Act
        result = self.cli._truncate_text(text, max_length)

        # Assert
        assert result == "Exactly twenty chars"

    def test_format_timestamp(self):
        """Test timestamp formatting"""
        # Arrange
        timestamp = "2024-01-01T12:00:00Z"

        # Act
        result = self.cli._format_timestamp(timestamp)

        # Assert
        assert "2024-01-01" in result
        assert "12:00:00" in result

    def test_format_timestamp_invalid(self):
        """Test timestamp formatting with invalid timestamp"""
        # Arrange
        timestamp = "invalid-timestamp"

        # Act
        result = self.cli._format_timestamp(timestamp)

        # Assert
        assert result == "invalid-timestamp"

    def test_format_duration(self):
        """Test duration formatting"""
        # Arrange
        duration_ms = 1500

        # Act
        result = self.cli._format_duration(duration_ms)

        # Assert
        assert "1.5" in result
        assert "ms" in result

    def test_format_duration_seconds(self):
        """Test duration formatting for seconds"""
        # Arrange
        duration_ms = 5000

        # Act
        result = self.cli._format_duration(duration_ms)

        # Assert
        assert "5.0" in result
        assert "s" in result

    def test_format_bytes(self):
        """Test bytes formatting"""
        # Arrange
        bytes_value = 1024

        # Act
        result = self.cli._format_bytes(bytes_value)

        # Assert
        assert "1.0" in result
        assert "KB" in result

    def test_format_bytes_mb(self):
        """Test bytes formatting for MB"""
        # Arrange
        bytes_value = 1024 * 1024

        # Act
        result = self.cli._format_bytes(bytes_value)

        # Assert
        assert "1.0" in result
        assert "MB" in result

    def test_format_bytes_gb(self):
        """Test bytes formatting for GB"""
        # Arrange
        bytes_value = 1024 * 1024 * 1024

        # Act
        result = self.cli._format_bytes(bytes_value)

        # Assert
        assert "1.0" in result
        assert "GB" in result
