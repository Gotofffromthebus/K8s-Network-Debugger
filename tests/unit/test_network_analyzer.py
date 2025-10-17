"""
Unit tests for NetworkAnalyzer
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from backend.services.network_analyzer import NetworkAnalyzer


class TestNetworkAnalyzer:
    """Test cases for NetworkAnalyzer"""

    def setup_method(self):
        """Setup for each test method"""
        self.analyzer = NetworkAnalyzer()

    @patch('backend.services.network_analyzer.KubernetesService')
    @patch('backend.services.network_analyzer.LocalAIAnalyzer')
    @patch('backend.services.network_analyzer.SafePerformanceTester')
    def test_init(self, mock_performance_tester, mock_local_ai, mock_k8s_service):
        """Test NetworkAnalyzer initialization"""
        # Act
        analyzer = NetworkAnalyzer()

        # Assert
        assert analyzer.k8s_service is not None
        assert analyzer.local_ai is not None
        assert analyzer.performance_tester is not None

    @patch.object(NetworkAnalyzer, '_collect_cluster_data')
    @patch.object(NetworkAnalyzer, '_run_performance_tests')
    @patch.object(NetworkAnalyzer, '_analyze_with_local_ai')
    def test_comprehensive_analysis_success(self, mock_analyze, mock_performance, mock_collect):
        """Test successful comprehensive analysis"""
        # Arrange
        mock_collect.return_value = {"pods": [], "services": []}
        mock_performance.return_value = {"ping": {"latency_ms": 1.5}}
        mock_analyze.return_value = {
            "health_score": 85,
            "issues": [],
            "recommendations": []
        }

        # Act
        result = self.analyzer.comprehensive_analysis("default")

        # Assert
        assert "health_score" in result
        assert "performance_metrics" in result
        assert "analysis_timestamp" in result
        mock_collect.assert_called_once_with("default")
        mock_performance.assert_called_once()
        mock_analyze.assert_called_once()

    @patch.object(NetworkAnalyzer, '_collect_cluster_data')
    def test_comprehensive_analysis_collection_failure(self, mock_collect):
        """Test comprehensive analysis with data collection failure"""
        # Arrange
        mock_collect.side_effect = Exception("Collection failed")

        # Act
        result = self.analyzer.comprehensive_analysis("default")

        # Assert
        assert "error" in result
        assert result["error"] == "Collection failed"

    @patch.object(NetworkAnalyzer, 'k8s_service')
    def test_collect_cluster_data_success(self, mock_k8s_service):
        """Test successful cluster data collection"""
        # Arrange
        mock_k8s_service.get_nodes.return_value = [{"name": "node-1"}]
        mock_k8s_service.get_pods.return_value = [{"name": "pod-1"}]
        mock_k8s_service.get_services.return_value = [{"name": "svc-1"}]
        mock_k8s_service.get_network_policies.return_value = [{"name": "np-1"}]
        mock_k8s_service.get_events.return_value = [{"message": "event"}]

        # Act
        result = self.analyzer._collect_cluster_data("default")

        # Assert
        assert "nodes" in result
        assert "pods" in result
        assert "services" in result
        assert "network_policies" in result
        assert "events" in result
        assert len(result["nodes"]) == 1
        assert len(result["pods"]) == 1

    @patch.object(NetworkAnalyzer, 'k8s_service')
    def test_collect_cluster_data_partial_failure(self, mock_k8s_service):
        """Test cluster data collection with partial failures"""
        # Arrange
        mock_k8s_service.get_nodes.return_value = [{"name": "node-1"}]
        mock_k8s_service.get_pods.side_effect = Exception("Pods failed")
        mock_k8s_service.get_services.return_value = []
        mock_k8s_service.get_network_policies.return_value = []
        mock_k8s_service.get_events.return_value = []

        # Act
        result = self.analyzer._collect_cluster_data("default")

        # Assert
        assert "nodes" in result
        assert "pods" in result
        assert result["pods"] == []  # Should be empty due to exception
        assert "services" in result

    @patch.object(NetworkAnalyzer, 'performance_tester')
    def test_run_performance_tests_success(self, mock_performance_tester):
        """Test successful performance tests"""
        # Arrange
        mock_performance_tester.batch_test_connectivity.return_value = {
            "ping": {"latency_ms": 1.5, "packet_loss": 0},
            "http": {"response_time_ms": 50},
            "dns": {"resolution_time_ms": 10}
        }

        # Act
        result = self.analyzer._run_performance_tests([{"ip": "10.244.1.1"}])

        # Assert
        assert "ping" in result
        assert "http" in result
        assert "dns" in result
        assert result["ping"]["latency_ms"] == 1.5

    @patch.object(NetworkAnalyzer, 'performance_tester')
    def test_run_performance_tests_failure(self, mock_performance_tester):
        """Test performance tests failure"""
        # Arrange
        mock_performance_tester.batch_test_connectivity.side_effect = Exception("Test failed")

        # Act
        result = self.analyzer._run_performance_tests([{"ip": "10.244.1.1"}])

        # Assert
        assert result == {}

    @patch.object(NetworkAnalyzer, 'local_ai')
    def test_analyze_with_local_ai_success(self, mock_local_ai):
        """Test successful local AI analysis"""
        # Arrange
        cluster_data = {"pods": [], "services": []}
        performance_data = {"ping": {"latency_ms": 1.5}}
        mock_local_ai.analyze.return_value = {
            "health_score": 85,
            "issues": [{"severity": "warning", "title": "Test issue"}],
            "recommendations": [{"priority": "high", "title": "Test recommendation"}]
        }

        # Act
        result = self.analyzer._analyze_with_local_ai(cluster_data, performance_data)

        # Assert
        assert "health_score" in result
        assert "issues" in result
        assert "recommendations" in result
        assert result["health_score"] == 85
        assert len(result["issues"]) == 1
        assert len(result["recommendations"]) == 1

    @patch.object(NetworkAnalyzer, 'local_ai')
    def test_analyze_with_local_ai_failure(self, mock_local_ai):
        """Test local AI analysis failure"""
        # Arrange
        cluster_data = {"pods": [], "services": []}
        performance_data = {"ping": {"latency_ms": 1.5}}
        mock_local_ai.analyze.side_effect = Exception("Analysis failed")

        # Act
        result = self.analyzer._analyze_with_local_ai(cluster_data, performance_data)

        # Assert
        assert "error" in result
        assert result["error"] == "Analysis failed"

    def test_analyze_legacy_method(self):
        """Test legacy analyze method"""
        # Arrange
        cluster_data = {"pods": [], "services": []}

        # Act
        result = self.analyzer.analyze(cluster_data, "default")

        # Assert
        assert "health_score" in result
        assert "issues" in result
        assert "recommendations" in result

    def test_calculate_health_score_basic(self):
        """Test basic health score calculation"""
        # Arrange
        issues = [
            {"severity": "critical"},
            {"severity": "warning"},
            {"severity": "info"}
        ]

        # Act
        score = self.analyzer._calculate_health_score(issues)

        # Assert
        assert score == 60  # 100 - 20 (critical) - 10 (warning) - 10 (info)

    def test_calculate_health_score_no_issues(self):
        """Test health score calculation with no issues"""
        # Arrange
        issues = []

        # Act
        score = self.analyzer._calculate_health_score(issues)

        # Assert
        assert score == 100

    def test_calculate_health_score_minimum(self):
        """Test health score calculation with many critical issues"""
        # Arrange
        issues = [{"severity": "critical"} for _ in range(10)]

        # Act
        score = self.analyzer._calculate_health_score(issues)

        # Assert
        assert score == 0  # Minimum score is 0

    def test_format_analysis_result(self):
        """Test analysis result formatting"""
        # Arrange
        analysis_data = {
            "health_score": 85,
            "issues": [{"severity": "warning", "title": "Test issue"}],
            "recommendations": [{"priority": "high", "title": "Test recommendation"}]
        }
        performance_data = {"ping": {"latency_ms": 1.5}}

        # Act
        result = self.analyzer._format_analysis_result(analysis_data, performance_data)

        # Assert
        assert "health_score" in result
        assert "issues" in result
        assert "recommendations" in result
        assert "performance_metrics" in result
        assert "analysis_timestamp" in result

    def test_validate_namespace(self):
        """Test namespace validation"""
        # Test valid namespace
        assert self.analyzer._validate_namespace("default") is True
        assert self.analyzer._validate_namespace("kube-system") is True
        assert self.analyzer._validate_namespace("test-namespace") is True

        # Test invalid namespace
        assert self.analyzer._validate_namespace("") is False
        assert self.analyzer._validate_namespace(None) is False
        assert self.analyzer._validate_namespace("invalid namespace") is False

    def test_filter_relevant_events(self):
        """Test event filtering for relevance"""
        # Arrange
        events = [
            {"type": "Normal", "reason": "Started", "message": "Pod started"},
            {"type": "Warning", "reason": "Failed", "message": "Pod failed"},
            {"type": "Normal", "reason": "Created", "message": "Pod created"},
            {"type": "Warning", "reason": "Unhealthy", "message": "Pod unhealthy"}
        ]

        # Act
        filtered = self.analyzer._filter_relevant_events(events)

        # Assert
        assert len(filtered) == 2  # Only Warning events
        assert all(event["type"] == "Warning" for event in filtered)

    def test_extract_network_issues(self):
        """Test network issues extraction"""
        # Arrange
        pods = [
            {"name": "pod-1", "status": "Running", "ip": "10.244.1.1"},
            {"name": "pod-2", "status": "Pending", "ip": None}
        ]
        services = [
            {"name": "svc-1", "cluster_ip": "10.96.0.1", "selector": {"app": "test"}}
        ]

        # Act
        issues = self.analyzer._extract_network_issues(pods, services)

        # Assert
        assert len(issues) >= 1  # At least one issue for pending pod
        assert any(issue["category"] == "Pod" for issue in issues)

    def test_generate_basic_recommendations(self):
        """Test basic recommendations generation"""
        # Arrange
        issues = [
            {"severity": "critical", "category": "NetworkPolicy", "title": "Blocked traffic"}
        ]

        # Act
        recommendations = self.analyzer._generate_basic_recommendations(issues)

        # Assert
        assert len(recommendations) >= 1
        assert any(rec["priority"] == "high" for rec in recommendations)
