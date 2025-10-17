"""
Pytest configuration and shared fixtures
"""
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock
from typing import Dict, Any, List
import json

@pytest.fixture
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def mock_k8s_service():
    """Mock Kubernetes service for testing"""
    service = Mock()
    
    # Mock methods
    service.check_cluster_connection.return_value = {
        "connected": True,
        "client_version": {"gitVersion": "v1.28.0"},
        "server_version": {"gitVersion": "v1.28.0"}
    }
    
    service.get_nodes.return_value = [
        {
            "name": "node-1",
            "status": "Ready",
            "roles": "master",
            "internal_ip": "10.0.0.1",
            "labels": {"kubernetes.io/hostname": "node-1"}
        }
    ]
    
    service.get_pods.return_value = [
        {
            "name": "test-pod-1",
            "namespace": "default",
            "status": "Running",
            "ip": "10.244.1.1",
            "node_name": "node-1",
            "labels": {"app": "test"},
            "ready": True
        }
    ]
    
    service.get_services.return_value = [
        {
            "name": "test-service",
            "namespace": "default",
            "cluster_ip": "10.96.0.1",
            "type": "ClusterIP",
            "ports": [{"port": 80, "targetPort": 8080}],
            "selector": {"app": "test"}
        }
    ]
    
    service.get_network_policies.return_value = [
        {
            "name": "test-policy",
            "namespace": "default",
            "spec": {
                "podSelector": {},
                "policyTypes": ["Ingress", "Egress"]
            }
        }
    ]
    
    service.get_events.return_value = [
        {
            "message": "Pod started",
            "reason": "Started",
            "type": "Normal",
            "involved_object": "test-pod-1",
            "timestamp": "2024-01-01T00:00:00Z"
        }
    ]
    
    service.test_pod_connectivity.return_value = {
        "status": "OK",
        "output": "3 packets transmitted, 3 received, 0% packet loss"
    }
    
    return service

@pytest.fixture
def sample_cluster_data():
    """Sample cluster data for testing"""
    return {
        "nodes": [
            {
                "name": "node-1",
                "status": "Ready",
                "roles": "master",
                "internal_ip": "10.0.0.1",
                "labels": {"kubernetes.io/hostname": "node-1"}
            }
        ],
        "pods": [
            {
                "name": "test-pod-1",
                "namespace": "default",
                "status": "Running",
                "ip": "10.244.1.1",
                "node_name": "node-1",
                "labels": {"app": "test"},
                "ready": True
            }
        ],
        "services": [
            {
                "name": "test-service",
                "namespace": "default",
                "cluster_ip": "10.96.0.1",
                "type": "ClusterIP",
                "ports": [{"port": 80, "targetPort": 8080}],
                "selector": {"app": "test"}
            }
        ],
        "network_policies": [
            {
                "name": "test-policy",
                "namespace": "default",
                "spec": {
                    "podSelector": {},
                    "policyTypes": ["Ingress", "Egress"]
                }
            }
        ],
        "events": [
            {
                "message": "Pod started",
                "reason": "Started",
                "type": "Normal",
                "involved_object": "test-pod-1",
                "timestamp": "2024-01-01T00:00:00Z"
            }
        ]
    }

@pytest.fixture
def sample_network_policy_deny_all():
    """Sample deny-all network policy"""
    return {
        "name": "deny-all",
        "namespace": "default",
        "spec": {
            "podSelector": {},
            "policyTypes": ["Ingress", "Egress"]
        }
    }

@pytest.fixture
def sample_network_policy_allow_dns():
    """Sample network policy that allows DNS"""
    return {
        "name": "allow-dns",
        "namespace": "default",
        "spec": {
            "podSelector": {},
            "policyTypes": ["Ingress", "Egress"],
            "egress": [
                {
                    "to": [],
                    "ports": [
                        {"protocol": "UDP", "port": 53},
                        {"protocol": "TCP", "port": 53}
                    ]
                }
            ]
        }
    }

@pytest.fixture
def mock_redis_client():
    """Mock Redis client for testing"""
    redis_mock = Mock()
    redis_mock.get.return_value = None
    redis_mock.setex.return_value = True
    redis_mock.delete.return_value = 1
    redis_mock.exists.return_value = False
    return redis_mock

@pytest.fixture
def mock_performance_test_result():
    """Mock performance test result"""
    return {
        "ping": {
            "status": "success",
            "latency_ms": 1.5,
            "packet_loss": 0
        },
        "http": {
            "status": "success",
            "response_time_ms": 50,
            "status_code": 200
        },
        "dns": {
            "status": "success",
            "resolution_time_ms": 10
        }
    }

@pytest.fixture
def mock_analysis_result():
    """Mock analysis result"""
    return {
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

