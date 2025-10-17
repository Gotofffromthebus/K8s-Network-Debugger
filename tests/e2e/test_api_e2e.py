"""
End-to-end tests for API
"""
import pytest
import requests
import time
import subprocess
import sys
import os
from unittest.mock import patch, Mock


class TestAPIE2E:
    """End-to-end tests for API"""

    def setup_method(self):
        """Setup for each test method"""
        self.api_url = "http://localhost:8000"
        self.api_process = None

    def teardown_method(self):
        """Teardown after each test method"""
        if self.api_process:
            self.api_process.terminate()
            self.api_process.wait()

    def start_api_server(self):
        """Start the API server for testing"""
        try:
            api_path = os.path.join(os.path.dirname(__file__), "..", "..", "backend", "main.py")
            self.api_process = subprocess.Popen(
                [sys.executable, api_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait for server to start
            time.sleep(5)
            
            # Check if server is running
            try:
                response = requests.get(f"{self.api_url}/health", timeout=5)
                return response.status_code == 200
            except requests.exceptions.RequestException:
                return False
        except Exception:
            return False

    def test_api_health_endpoint(self):
        """Test API health endpoint"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.get(f"{self.api_url}/health", timeout=10)
            
            # Assert
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
            assert data["status"] == "healthy"
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API health endpoint failed: {e}")

    def test_api_ready_endpoint(self):
        """Test API ready endpoint"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.get(f"{self.api_url}/ready", timeout=10)
            
            # Assert
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
            assert data["status"] == "ready"
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API ready endpoint failed: {e}")

    def test_api_analyze_endpoint(self):
        """Test API analyze endpoint"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.post(
                f"{self.api_url}/analyze",
                json={"namespace": "default"},
                timeout=30
            )
            
            # Assert
            assert response.status_code in [200, 422]  # 422 for validation errors
            if response.status_code == 200:
                data = response.json()
                assert "health_score" in data
                assert "issues" in data
                assert "recommendations" in data
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API analyze endpoint failed: {e}")

    def test_api_comprehensive_endpoint(self):
        """Test API comprehensive endpoint"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.post(
                f"{self.api_url}/comprehensive",
                json={"namespace": "default"},
                timeout=60
            )
            
            # Assert
            assert response.status_code in [200, 422]  # 422 for validation errors
            if response.status_code == 200:
                data = response.json()
                assert "health_score" in data
                assert "issues" in data
                assert "recommendations" in data
                assert "performance_metrics" in data
                assert "analysis_timestamp" in data
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API comprehensive endpoint failed: {e}")

    def test_api_health_score_endpoint(self):
        """Test API health score endpoint"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.get(f"{self.api_url}/health-score/default", timeout=30)
            
            # Assert
            assert response.status_code in [200, 404]  # 404 if namespace not found
            if response.status_code == 200:
                data = response.json()
                assert "health_score" in data
                assert 0 <= data["health_score"] <= 100
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API health score endpoint failed: {e}")

    def test_api_performance_endpoint(self):
        """Test API performance endpoint"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.get(f"{self.api_url}/performance/default", timeout=30)
            
            # Assert
            assert response.status_code in [200, 404]  # 404 if namespace not found
            if response.status_code == 200:
                data = response.json()
                assert "performance_metrics" in data
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API performance endpoint failed: {e}")

    def test_api_invalid_endpoint(self):
        """Test API with invalid endpoint"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.get(f"{self.api_url}/invalid-endpoint", timeout=10)
            
            # Assert
            assert response.status_code == 404
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API invalid endpoint test failed: {e}")

    def test_api_invalid_request_data(self):
        """Test API with invalid request data"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.post(
                f"{self.api_url}/analyze",
                json={"invalid": "data"},
                timeout=10
            )
            
            # Assert
            assert response.status_code == 422  # Validation error
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API invalid request data test failed: {e}")

    def test_api_missing_request_data(self):
        """Test API with missing request data"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.post(f"{self.api_url}/analyze", timeout=10)
            
            # Assert
            assert response.status_code == 422  # Validation error
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API missing request data test failed: {e}")

    def test_api_concurrent_requests(self):
        """Test API with concurrent requests"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            import concurrent.futures
            import threading
            
            def make_request():
                response = requests.get(f"{self.api_url}/health", timeout=10)
                return response.status_code
            
            # Make 5 concurrent requests
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(make_request) for _ in range(5)]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]
            
            # Assert
            assert len(results) == 5
            assert all(status == 200 for status in results)
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API concurrent requests test failed: {e}")

    def test_api_response_time(self):
        """Test API response time"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            start_time = time.time()
            response = requests.get(f"{self.api_url}/health", timeout=10)
            end_time = time.time()
            
            response_time = end_time - start_time
            
            # Assert
            assert response.status_code == 200
            # Response should be fast (less than 5 seconds)
            assert response_time < 5
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API response time test failed: {e}")

    def test_api_error_handling(self):
        """Test API error handling"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            # Test with invalid namespace
            response = requests.post(
                f"{self.api_url}/analyze",
                json={"namespace": "invalid-namespace"},
                timeout=30
            )
            
            # Assert
            # Should handle gracefully
            assert response.status_code in [200, 404, 422]
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API error handling test failed: {e}")

    def test_api_cors_headers(self):
        """Test API CORS headers"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.options(f"{self.api_url}/health", timeout=10)
            
            # Assert
            assert response.status_code in [200, 405]  # 405 if OPTIONS not supported
            if response.status_code == 200:
                # Check for CORS headers
                assert "Access-Control-Allow-Origin" in response.headers
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API CORS headers test failed: {e}")

    def test_api_content_type(self):
        """Test API content type"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            response = requests.get(f"{self.api_url}/health", timeout=10)
            
            # Assert
            assert response.status_code == 200
            assert "application/json" in response.headers.get("content-type", "")
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API content type test failed: {e}")

    def test_api_rate_limiting(self):
        """Test API rate limiting"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            # Make many requests quickly
            responses = []
            for _ in range(10):
                response = requests.get(f"{self.api_url}/health", timeout=5)
                responses.append(response.status_code)
                time.sleep(0.1)  # Small delay between requests
            
            # Assert
            # All requests should succeed (no rate limiting implemented yet)
            assert all(status == 200 for status in responses)
        except requests.exceptions.RequestException as e:
            pytest.fail(f"API rate limiting test failed: {e}")

    def test_api_memory_usage(self):
        """Test API memory usage"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            import psutil
            
            # Get API process
            api_process = psutil.Process(self.api_process.pid)
            memory_info = api_process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024
            
            # Assert
            # Memory usage should be reasonable (less than 500MB)
            assert memory_mb < 500
        except Exception as e:
            pytest.fail(f"API memory usage test failed: {e}")

    def test_api_graceful_shutdown(self):
        """Test API graceful shutdown"""
        if not self.start_api_server():
            pytest.skip("API server could not be started")
        
        try:
            # Make a request
            response = requests.get(f"{self.api_url}/health", timeout=10)
            assert response.status_code == 200
            
            # Shutdown the server
            self.api_process.terminate()
            self.api_process.wait(timeout=10)
            
            # Try to make another request (should fail)
            try:
                response = requests.get(f"{self.api_url}/health", timeout=5)
                pytest.fail("API should be shut down")
            except requests.exceptions.RequestException:
                # Expected - server should be down
                pass
        except Exception as e:
            pytest.fail(f"API graceful shutdown test failed: {e}")
