"""
Unit tests for KubernetesService
"""
import pytest
import subprocess
from unittest.mock import Mock, patch, MagicMock
import json
from backend.services.kubernetes_service import KubernetesService


class TestKubernetesService:
    """Test cases for KubernetesService"""

    def setup_method(self):
        """Setup for each test method"""
        self.service = KubernetesService()

    @patch('subprocess.run')
    def test_run_kubectl_success(self, mock_run):
        """Test successful kubectl command execution"""
        # Arrange
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "test output"
        mock_result.stderr = ""
        mock_run.return_value = mock_result

        # Act
        result = self.service._run_kubectl("get pods")

        # Assert
        assert result == "test output"
        mock_run.assert_called_once()

    @patch('subprocess.run')
    def test_run_kubectl_failure(self, mock_run):
        """Test failed kubectl command execution"""
        # Arrange
        mock_result = Mock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "error message"
        mock_run.return_value = mock_result

        # Act
        result = self.service._run_kubectl("invalid command")

        # Assert
        assert result is None

    @patch('subprocess.run')
    def test_run_kubectl_timeout(self, mock_run):
        """Test kubectl command timeout"""
        # Arrange
        mock_run.side_effect = subprocess.TimeoutExpired("kubectl", 30)

        # Act
        result = self.service._run_kubectl("get pods")

        # Assert
        assert result is None

    @patch('subprocess.run')
    def test_run_kubectl_exception(self, mock_run):
        """Test kubectl command exception"""
        # Arrange
        mock_run.side_effect = Exception("Unexpected error")

        # Act
        result = self.service._run_kubectl("get pods")

        # Assert
        assert result is None

    @patch.object(KubernetesService, '_run_kubectl')
    def test_check_cluster_connection_success(self, mock_run_kubectl):
        """Test successful cluster connection check"""
        # Arrange
        mock_run_kubectl.return_value = json.dumps({
            "clientVersion": {"gitVersion": "v1.28.0"},
            "serverVersion": {"gitVersion": "v1.28.0"}
        })

        # Act
        result = self.service.check_cluster_connection()

        # Assert
        assert result["connected"] is True
        assert "client_version" in result
        assert "server_version" in result

    @patch.object(KubernetesService, '_run_kubectl')
    def test_check_cluster_connection_failure(self, mock_run_kubectl):
        """Test failed cluster connection check"""
        # Arrange
        mock_run_kubectl.return_value = None

        # Act
        result = self.service.check_cluster_connection()

        # Assert
        assert result["connected"] is False
        assert "error" in result

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_nodes_success(self, mock_run_kubectl):
        """Test successful nodes retrieval"""
        # Arrange
        mock_nodes = [
            {
                "metadata": {"name": "node-1", "labels": {"kubernetes.io/hostname": "node-1"}},
                "status": {
                    "conditions": [{"type": "Ready", "status": "True"}],
                    "addresses": [{"type": "InternalIP", "address": "10.0.0.1"}]
                },
                "spec": {"taints": []}
            }
        ]
        mock_run_kubectl.return_value = json.dumps({"items": mock_nodes})

        # Act
        result = self.service.get_nodes()

        # Assert
        assert len(result) == 1
        assert result[0]["name"] == "node-1"
        assert result[0]["status"] == "Ready"
        assert result[0]["internal_ip"] == "10.0.0.1"

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_nodes_failure(self, mock_run_kubectl):
        """Test failed nodes retrieval"""
        # Arrange
        mock_run_kubectl.return_value = None

        # Act
        result = self.service.get_nodes()

        # Assert
        assert result == []

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_pods_success(self, mock_run_kubectl):
        """Test successful pods retrieval"""
        # Arrange
        mock_pods = [
            {
                "metadata": {
                    "name": "test-pod",
                    "namespace": "default",
                    "labels": {"app": "test"}
                },
                "status": {
                    "phase": "Running",
                    "podIP": "10.244.1.1",
                    "hostIP": "10.0.0.1",
                    "containerStatuses": [{"ready": True}]
                },
                "spec": {"nodeName": "node-1"}
            }
        ]
        mock_run_kubectl.return_value = json.dumps({"items": mock_pods})

        # Act
        result = self.service.get_pods("default")

        # Assert
        assert len(result) == 1
        assert result[0]["name"] == "test-pod"
        assert result[0]["status"] == "Running"
        assert result[0]["ip"] == "10.244.1.1"

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_pods_failure(self, mock_run_kubectl):
        """Test failed pods retrieval"""
        # Arrange
        mock_run_kubectl.return_value = None

        # Act
        result = self.service.get_pods("default")

        # Assert
        assert result == []

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_services_success(self, mock_run_kubectl):
        """Test successful services retrieval"""
        # Arrange
        mock_services = [
            {
                "metadata": {"name": "test-service", "namespace": "default"},
                "spec": {
                    "clusterIP": "10.96.0.1",
                    "type": "ClusterIP",
                    "ports": [{"port": 80, "targetPort": 8080}],
                    "selector": {"app": "test"}
                }
            }
        ]
        mock_run_kubectl.return_value = json.dumps({"items": mock_services})

        # Act
        result = self.service.get_services("default")

        # Assert
        assert len(result) == 1
        assert result[0]["name"] == "test-service"
        assert result[0]["cluster_ip"] == "10.96.0.1"

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_services_failure(self, mock_run_kubectl):
        """Test failed services retrieval"""
        # Arrange
        mock_run_kubectl.return_value = None

        # Act
        result = self.service.get_services("default")

        # Assert
        assert result == []

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_network_policies_success(self, mock_run_kubectl):
        """Test successful network policies retrieval"""
        # Arrange
        mock_policies = [
            {
                "metadata": {"name": "test-policy", "namespace": "default"},
                "spec": {
                    "podSelector": {},
                    "policyTypes": ["Ingress", "Egress"]
                }
            }
        ]
        mock_run_kubectl.return_value = json.dumps({"items": mock_policies})

        # Act
        result = self.service.get_network_policies("default")

        # Assert
        assert len(result) == 1
        assert result[0]["name"] == "test-policy"

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_network_policies_failure(self, mock_run_kubectl):
        """Test failed network policies retrieval"""
        # Arrange
        mock_run_kubectl.return_value = None

        # Act
        result = self.service.get_network_policies("default")

        # Assert
        assert result == []

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_events_success(self, mock_run_kubectl):
        """Test successful events retrieval"""
        # Arrange
        mock_events = [
            {
                "message": "Pod started",
                "reason": "Started",
                "type": "Normal",
                "involvedObject": {"name": "test-pod"},
                "firstTimestamp": "2024-01-01T00:00:00Z"
            }
        ]
        mock_run_kubectl.return_value = json.dumps({"items": mock_events})

        # Act
        result = self.service.get_events("default")

        # Assert
        assert len(result) == 1
        assert result[0]["message"] == "Pod started"

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_events_failure(self, mock_run_kubectl):
        """Test failed events retrieval"""
        # Arrange
        mock_run_kubectl.return_value = None

        # Act
        result = self.service.get_events("default")

        # Assert
        assert result == []

    @patch.object(KubernetesService, '_run_kubectl')
    def test_test_pod_connectivity_success(self, mock_run_kubectl):
        """Test successful pod connectivity test"""
        # Arrange
        mock_run_kubectl.return_value = "3 packets transmitted, 3 received, 0% packet loss"

        # Act
        result = self.service.test_pod_connectivity("test-pod", "default", "10.244.1.1")

        # Assert
        assert result["status"] == "OK"
        assert "output" in result

    @patch.object(KubernetesService, '_run_kubectl')
    def test_test_pod_connectivity_failure(self, mock_run_kubectl):
        """Test failed pod connectivity test"""
        # Arrange
        mock_run_kubectl.return_value = None

        # Act
        result = self.service.test_pod_connectivity("test-pod", "default", "10.244.1.1")

        # Assert
        assert result["status"] == "ERROR"
        assert "error" in result

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_pod_logs_success(self, mock_run_kubectl):
        """Test successful pod logs retrieval"""
        # Arrange
        mock_run_kubectl.return_value = "log line 1\nlog line 2"

        # Act
        result = self.service.get_pod_logs("test-pod", "default")

        # Assert
        assert result == "log line 1\nlog line 2"

    @patch.object(KubernetesService, '_run_kubectl')
    def test_get_pod_logs_failure(self, mock_run_kubectl):
        """Test failed pod logs retrieval"""
        # Arrange
        mock_run_kubectl.return_value = None

        # Act
        result = self.service.get_pod_logs("test-pod", "default")

        # Assert
        assert result is None

    def test_parse_node_info(self):
        """Test node information parsing"""
        # Arrange
        node_data = {
            "metadata": {"name": "node-1", "labels": {"kubernetes.io/hostname": "node-1"}},
            "status": {
                "conditions": [{"type": "Ready", "status": "True"}],
                "addresses": [{"type": "InternalIP", "address": "10.0.0.1"}]
            },
            "spec": {"taints": []}
        }

        # Act
        result = self.service._parse_node_info(node_data)

        # Assert
        assert result["name"] == "node-1"
        assert result["status"] == "Ready"
        assert result["internal_ip"] == "10.0.0.1"
        assert result["roles"] == "worker"

    def test_parse_pod_info(self):
        """Test pod information parsing"""
        # Arrange
        pod_data = {
            "metadata": {
                "name": "test-pod",
                "namespace": "default",
                "labels": {"app": "test"}
            },
            "status": {
                "phase": "Running",
                "podIP": "10.244.1.1",
                "hostIP": "10.0.0.1",
                "containerStatuses": [{"ready": True}]
            },
            "spec": {"nodeName": "node-1"}
        }

        # Act
        result = self.service._parse_pod_info(pod_data)

        # Assert
        assert result["name"] == "test-pod"
        assert result["namespace"] == "default"
        assert result["status"] == "Running"
        assert result["ip"] == "10.244.1.1"
        assert result["ready"] is True

    def test_parse_service_info(self):
        """Test service information parsing"""
        # Arrange
        service_data = {
            "metadata": {"name": "test-service", "namespace": "default"},
            "spec": {
                "clusterIP": "10.96.0.1",
                "type": "ClusterIP",
                "ports": [{"port": 80, "targetPort": 8080}],
                "selector": {"app": "test"}
            }
        }

        # Act
        result = self.service._parse_service_info(service_data)

        # Assert
        assert result["name"] == "test-service"
        assert result["namespace"] == "default"
        assert result["cluster_ip"] == "10.96.0.1"
        assert result["type"] == "ClusterIP"

    def test_parse_network_policy_info(self):
        """Test network policy information parsing"""
        # Arrange
        policy_data = {
            "metadata": {"name": "test-policy", "namespace": "default"},
            "spec": {
                "podSelector": {},
                "policyTypes": ["Ingress", "Egress"]
            }
        }

        # Act
        result = self.service._parse_network_policy_info(policy_data)

        # Assert
        assert result["name"] == "test-policy"
        assert result["namespace"] == "default"
        assert "spec" in result

    def test_parse_event_info(self):
        """Test event information parsing"""
        # Arrange
        event_data = {
            "message": "Pod started",
            "reason": "Started",
            "type": "Normal",
            "involvedObject": {"name": "test-pod"},
            "firstTimestamp": "2024-01-01T00:00:00Z"
        }

        # Act
        result = self.service._parse_event_info(event_data)

        # Assert
        assert result["message"] == "Pod started"
        assert result["reason"] == "Started"
        assert result["type"] == "Normal"
        assert result["involved_object"] == "test-pod"
