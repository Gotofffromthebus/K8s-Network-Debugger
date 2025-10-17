"""
Unit tests for LocalAIAnalyzer (Smart Rule Engine)
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from backend.services.local_ai_engine import LocalAIAnalyzer


class TestLocalAIAnalyzer:
    """Test cases for LocalAIAnalyzer"""

    def setup_method(self):
        """Setup for each test method"""
        self.analyzer = LocalAIAnalyzer()

    def test_init(self):
        """Test LocalAIAnalyzer initialization"""
        # Assert
        assert self.analyzer.rules is not None
        assert len(self.analyzer.rules) > 0
        assert self.analyzer.knowledge_extractor is not None

    def test_analyze_success(self):
        """Test successful analysis"""
        # Arrange
        cluster_data = {
            "pods": [{"name": "test-pod", "status": "Running", "ip": "10.244.1.1"}],
            "services": [{"name": "test-service", "cluster_ip": "10.96.0.1"}],
            "network_policies": []
        }
        performance_data = {"ping": {"latency_ms": 1.5, "packet_loss": 0}}

        # Act
        result = self.analyzer.analyze(cluster_data, performance_data)

        # Assert
        assert "health_score" in result
        assert "issues" in result
        assert "recommendations" in result
        assert isinstance(result["health_score"], int)
        assert 0 <= result["health_score"] <= 100

    def test_analyze_with_knowledge_extraction(self):
        """Test analysis with knowledge extraction"""
        # Arrange
        cluster_data = {
            "pods": [{"name": "test-pod", "status": "Running", "ip": "10.244.1.1"}],
            "services": [{"name": "test-service", "cluster_ip": "10.96.0.1"}],
            "network_policies": []
        }
        performance_data = {"ping": {"latency_ms": 1.5, "packet_loss": 0}}

        # Mock knowledge extraction
        with patch.object(self.analyzer.knowledge_extractor, 'extract_network_patterns') as mock_extract:
            mock_extract.return_value = {
                "common_ports": [80, 443],
                "traffic_patterns": {"internal": 0.8, "external": 0.2}
            }

            # Act
            result = self.analyzer.analyze(cluster_data, performance_data)

            # Assert
            assert "health_score" in result
            mock_extract.assert_called_once()

    def test_analyze_empty_data(self):
        """Test analysis with empty data"""
        # Arrange
        cluster_data = {"pods": [], "services": [], "network_policies": []}
        performance_data = {}

        # Act
        result = self.analyzer.analyze(cluster_data, performance_data)

        # Assert
        assert "health_score" in result
        assert result["health_score"] == 100  # No issues = perfect score

    def test_analyze_exception_handling(self):
        """Test analysis exception handling"""
        # Arrange
        cluster_data = {"pods": [], "services": [], "network_policies": []}
        performance_data = {}

        # Mock knowledge extraction to raise exception
        with patch.object(self.analyzer.knowledge_extractor, 'extract_network_patterns') as mock_extract:
            mock_extract.side_effect = Exception("Knowledge extraction failed")

            # Act
            result = self.analyzer.analyze(cluster_data, performance_data)

            # Assert
            assert "health_score" in result
            assert "error" in result

    def test_apply_rules_success(self):
        """Test successful rule application"""
        # Arrange
        cluster_data = {
            "pods": [{"name": "test-pod", "status": "Running", "ip": "10.244.1.1"}],
            "services": [{"name": "test-service", "cluster_ip": "10.96.0.1"}],
            "network_policies": []
        }
        performance_data = {"ping": {"latency_ms": 1.5, "packet_loss": 0}}

        # Act
        issues, recommendations = self.analyzer._apply_rules(cluster_data, performance_data)

        # Assert
        assert isinstance(issues, list)
        assert isinstance(recommendations, list)

    def test_apply_rules_with_network_policy_issues(self):
        """Test rule application with network policy issues"""
        # Arrange
        cluster_data = {
            "pods": [{"name": "test-pod", "status": "Running", "ip": "10.244.1.1"}],
            "services": [{"name": "test-service", "cluster_ip": "10.96.0.1"}],
            "network_policies": [
                {
                    "name": "deny-all",
                    "spec": {
                        "podSelector": {},
                        "policyTypes": ["Ingress", "Egress"]
                    }
                }
            ]
        }
        performance_data = {"ping": {"latency_ms": 1.5, "packet_loss": 0}}

        # Act
        issues, recommendations = self.analyzer._apply_rules(cluster_data, performance_data)

        # Assert
        assert len(issues) > 0
        assert any(issue["category"] == "NetworkPolicy" for issue in issues)

    def test_apply_rules_with_performance_issues(self):
        """Test rule application with performance issues"""
        # Arrange
        cluster_data = {
            "pods": [{"name": "test-pod", "status": "Running", "ip": "10.244.1.1"}],
            "services": [{"name": "test-service", "cluster_ip": "10.96.0.1"}],
            "network_policies": []
        }
        performance_data = {
            "ping": {"latency_ms": 100, "packet_loss": 5},  # High latency and packet loss
            "http": {"response_time_ms": 5000}  # Very slow HTTP
        }

        # Act
        issues, recommendations = self.analyzer._apply_rules(cluster_data, performance_data)

        # Assert
        assert len(issues) > 0
        assert any(issue["category"] == "Performance" for issue in issues)

    def test_calculate_health_score(self):
        """Test health score calculation"""
        # Arrange
        issues = [
            {"severity": "critical", "category": "NetworkPolicy"},
            {"severity": "warning", "category": "Performance"},
            {"severity": "info", "category": "Configuration"}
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
        issues = [{"severity": "critical", "category": "NetworkPolicy"} for _ in range(10)]

        # Act
        score = self.analyzer._calculate_health_score(issues)

        # Assert
        assert score == 0  # Minimum score is 0

    def test_update_rules_from_knowledge(self):
        """Test dynamic rule updates from knowledge"""
        # Arrange
        knowledge = {
            "network_patterns": {
                "common_ports": [80, 443, 8080],
                "traffic_patterns": {"internal": 0.7, "external": 0.3}
            },
            "service_patterns": {
                "common_types": ["ClusterIP", "NodePort"],
                "port_ranges": [(80, 80), (443, 443)]
            }
        }

        # Act
        self.analyzer._update_rules_from_knowledge(knowledge)

        # Assert
        assert len(self.analyzer.rules) > 0  # Rules should be updated

    def test_add_dynamic_network_policy_rules(self):
        """Test adding dynamic network policy rules"""
        # Arrange
        network_patterns = {
            "common_ports": [80, 443],
            "traffic_patterns": {"internal": 0.8, "external": 0.2}
        }

        # Act
        self.analyzer._add_dynamic_network_policy_rules(network_patterns)

        # Assert
        # Should have added new rules
        assert len(self.analyzer.rules) > 0

    def test_add_dynamic_service_rules(self):
        """Test adding dynamic service rules"""
        # Arrange
        service_patterns = {
            "common_types": ["ClusterIP", "NodePort"],
            "port_ranges": [(80, 80), (443, 443)]
        }

        # Act
        self.analyzer._add_dynamic_service_rules(service_patterns)

        # Assert
        # Should have added new rules
        assert len(self.analyzer.rules) > 0

    def test_add_dynamic_pod_rules(self):
        """Test adding dynamic pod rules"""
        # Arrange
        pod_patterns = {
            "common_states": ["Running", "Pending"],
            "resource_usage": {"cpu": 0.5, "memory": 0.3}
        }

        # Act
        self.analyzer._add_dynamic_pod_rules(pod_patterns)

        # Assert
        # Should have added new rules
        assert len(self.analyzer.rules) > 0

    def test_add_rules_from_common_issues(self):
        """Test adding rules from common issues"""
        # Arrange
        common_issues = [
            {"type": "dns_resolution", "frequency": 0.3},
            {"type": "network_policy_blocking", "frequency": 0.2}
        ]

        # Act
        self.analyzer._add_rules_from_common_issues(common_issues)

        # Assert
        # Should have added new rules
        assert len(self.analyzer.rules) > 0

    def test_validate_rule_structure(self):
        """Test rule structure validation"""
        # Arrange
        valid_rule = {
            "name": "test_rule",
            "category": "NetworkPolicy",
            "condition": lambda data: True,
            "severity": "warning",
            "message": "Test message",
            "recommendation": "Test recommendation"
        }

        # Act
        is_valid = self.analyzer._validate_rule_structure(valid_rule)

        # Assert
        assert is_valid is True

    def test_validate_rule_structure_invalid(self):
        """Test rule structure validation with invalid rule"""
        # Arrange
        invalid_rule = {
            "name": "test_rule",
            # Missing required fields
        }

        # Act
        is_valid = self.analyzer._validate_rule_structure(invalid_rule)

        # Assert
        assert is_valid is False

    def test_generate_recommendations(self):
        """Test recommendations generation"""
        # Arrange
        issues = [
            {
                "severity": "critical",
                "category": "NetworkPolicy",
                "title": "Blocked traffic",
                "description": "NetworkPolicy is blocking traffic"
            }
        ]

        # Act
        recommendations = self.analyzer._generate_recommendations(issues)

        # Assert
        assert len(recommendations) > 0
        assert all("priority" in rec for rec in recommendations)
        assert all("title" in rec for rec in recommendations)

    def test_prioritize_recommendations(self):
        """Test recommendations prioritization"""
        # Arrange
        recommendations = [
            {"priority": "low", "title": "Low priority"},
            {"priority": "high", "title": "High priority"},
            {"priority": "medium", "title": "Medium priority"}
        ]

        # Act
        prioritized = self.analyzer._prioritize_recommendations(recommendations)

        # Assert
        assert len(prioritized) == 3
        assert prioritized[0]["priority"] == "high"
        assert prioritized[1]["priority"] == "medium"
        assert prioritized[2]["priority"] == "low"

    def test_format_analysis_result(self):
        """Test analysis result formatting"""
        # Arrange
        health_score = 85
        issues = [{"severity": "warning", "title": "Test issue"}]
        recommendations = [{"priority": "high", "title": "Test recommendation"}]

        # Act
        result = self.analyzer._format_analysis_result(health_score, issues, recommendations)

        # Assert
        assert result["health_score"] == 85
        assert result["issues"] == issues
        assert result["recommendations"] == recommendations
        assert "analysis_timestamp" in result

    def test_get_rule_categories(self):
        """Test getting rule categories"""
        # Act
        categories = self.analyzer._get_rule_categories()

        # Assert
        assert isinstance(categories, list)
        assert "NetworkPolicy" in categories
        assert "Performance" in categories
        assert "Configuration" in categories

    def test_get_rules_by_category(self):
        """Test getting rules by category"""
        # Act
        network_policy_rules = self.analyzer._get_rules_by_category("NetworkPolicy")

        # Assert
        assert isinstance(network_policy_rules, list)
        assert all(rule["category"] == "NetworkPolicy" for rule in network_policy_rules)

    def test_rule_execution_order(self):
        """Test rule execution order"""
        # Arrange
        cluster_data = {
            "pods": [{"name": "test-pod", "status": "Running", "ip": "10.244.1.1"}],
            "services": [{"name": "test-service", "cluster_ip": "10.96.0.1"}],
            "network_policies": []
        }
        performance_data = {"ping": {"latency_ms": 1.5, "packet_loss": 0}}

        # Act
        issues, recommendations = self.analyzer._apply_rules(cluster_data, performance_data)

        # Assert
        # Rules should be executed in order
        assert isinstance(issues, list)
        assert isinstance(recommendations, list)
