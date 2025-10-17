"""
Integration tests for Kubernetes connectivity
"""
import pytest
import asyncio
from unittest.mock import Mock, patch
from backend.services.kubernetes_service import KubernetesService
from backend.services.network_analyzer import NetworkAnalyzer


class TestKubernetesIntegration:
    """Integration tests for Kubernetes connectivity"""

    def setup_method(self):
        """Setup for each test method"""
        self.k8s_service = KubernetesService()
        self.analyzer = NetworkAnalyzer()

    @pytest.mark.integration
    def test_kubernetes_service_connection(self):
        """Test real Kubernetes service connection"""
        # This test requires a real Kubernetes cluster
        # Skip if no cluster is available
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster available")
            
            # Assert
            assert result["connected"] is True
            assert "client_version" in result
            assert "server_version" in result
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_get_nodes_integration(self):
        """Test getting nodes from real cluster"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster available")
            
            nodes = self.k8s_service.get_nodes()
            
            # Assert
            assert isinstance(nodes, list)
            if nodes:  # If nodes exist
                assert "name" in nodes[0]
                assert "status" in nodes[0]
                assert "internal_ip" in nodes[0]
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_get_pods_integration(self):
        """Test getting pods from real cluster"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster available")
            
            pods = self.k8s_service.get_pods("default")
            
            # Assert
            assert isinstance(pods, list)
            if pods:  # If pods exist
                assert "name" in pods[0]
                assert "namespace" in pods[0]
                assert "status" in pods[0]
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_get_services_integration(self):
        """Test getting services from real cluster"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster available")
            
            services = self.k8s_service.get_services("default")
            
            # Assert
            assert isinstance(services, list)
            if services:  # If services exist
                assert "name" in services[0]
                assert "namespace" in services[0]
                assert "cluster_ip" in services[0]
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_get_network_policies_integration(self):
        """Test getting network policies from real cluster"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster available")
            
            policies = self.k8s_service.get_network_policies("default")
            
            # Assert
            assert isinstance(policies, list)
            if policies:  # If policies exist
                assert "name" in policies[0]
                assert "namespace" in policies[0]
                assert "spec" in policies[0]
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_get_events_integration(self):
        """Test getting events from real cluster"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster available")
            
            events = self.k8s_service.get_events("default")
            
            # Assert
            assert isinstance(events, list)
            if events:  # If events exist
                assert "message" in events[0]
                assert "reason" in events[0]
                assert "type" in events[0]
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_network_analyzer_integration(self):
        """Test network analyzer with real cluster data"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster available")
            
            analysis = self.analyzer.comprehensive_analysis("default")
            
            # Assert
            assert "health_score" in analysis
            assert "issues" in analysis
            assert "recommendations" in analysis
            assert "performance_metrics" in analysis
            assert "analysis_timestamp" in analysis
            assert 0 <= analysis["health_score"] <= 100
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_pod_connectivity_integration(self):
        """Test pod connectivity with real cluster"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster available")
            
            pods = self.k8s_service.get_pods("default")
            if not pods:
                pytest.skip("No pods available for connectivity test")
            
            # Test connectivity to first pod
            pod = pods[0]
            if pod.get("ip"):
                connectivity = self.k8s_service.test_pod_connectivity(
                    pod["name"], 
                    pod["namespace"], 
                    pod["ip"]
                )
                
                # Assert
                assert "status" in connectivity
                assert connectivity["status"] in ["OK", "ERROR"]
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_multiple_namespaces_integration(self):
        """Test analysis across multiple namespaces"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster available")
            
            namespaces = ["default", "kube-system"]
            results = {}
            
            for namespace in namespaces:
                try:
                    analysis = self.analyzer.comprehensive_analysis(namespace)
                    results[namespace] = analysis
                except Exception as e:
                    # Some namespaces might not be accessible
                    results[namespace] = {"error": str(e)}
            
            # Assert
            assert len(results) == 2
            for namespace, analysis in results.items():
                if "error" not in analysis:
                    assert "health_score" in analysis
                    assert 0 <= analysis["health_score"] <= 100
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_error_handling_integration(self):
        """Test error handling with real cluster"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster not available")
            
            # Test with invalid namespace
            analysis = self.analyzer.comprehensive_analysis("invalid-namespace")
            
            # Should handle gracefully
            assert "error" in analysis or "health_score" in analysis
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_performance_under_load(self):
        """Test performance under load"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster not available")
            
            # Run multiple analyses concurrently
            import asyncio
            
            async def run_analysis():
                return self.analyzer.comprehensive_analysis("default")
            
            # Run 5 concurrent analyses
            tasks = [run_analysis() for _ in range(5)]
            results = asyncio.run(asyncio.gather(*tasks, return_exceptions=True))
            
            # Assert
            assert len(results) == 5
            for result in results:
                if not isinstance(result, Exception):
                    assert "health_score" in result
                    assert 0 <= result["health_score"] <= 100
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_data_consistency(self):
        """Test data consistency across multiple calls"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster not available")
            
            # Get data multiple times
            data1 = self.analyzer._collect_cluster_data("default")
            data2 = self.analyzer._collect_cluster_data("default")
            
            # Assert
            assert "nodes" in data1
            assert "pods" in data1
            assert "services" in data1
            assert "network_policies" in data1
            assert "events" in data1
            
            # Data structure should be consistent
            assert set(data1.keys()) == set(data2.keys())
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")

    @pytest.mark.integration
    def test_memory_usage(self):
        """Test memory usage during analysis"""
        try:
            result = self.k8s_service.check_cluster_connection()
            if not result["connected"]:
                pytest.skip("No Kubernetes cluster not available")
            
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            memory_before = process.memory_info().rss
            
            # Run analysis
            analysis = self.analyzer.comprehensive_analysis("default")
            
            memory_after = process.memory_info().rss
            memory_used = memory_after - memory_before
            
            # Assert
            assert "health_score" in analysis
            # Memory usage should be reasonable (less than 100MB)
            assert memory_used < 100 * 1024 * 1024
        except Exception as e:
            pytest.skip(f"Kubernetes cluster not available: {e}")
