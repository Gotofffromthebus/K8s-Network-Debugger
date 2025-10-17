"""
End-to-end tests for CLI
"""
import pytest
import subprocess
import sys
import os
from unittest.mock import patch, Mock


class TestCLIE2E:
    """End-to-end tests for CLI"""

    def setup_method(self):
        """Setup for each test method"""
        self.cli_path = os.path.join(os.path.dirname(__file__), "..", "..", "cli.py")

    def test_cli_help(self):
        """Test CLI help command"""
        try:
            result = subprocess.run(
                [sys.executable, self.cli_path, "--help"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Assert
            assert result.returncode == 0
            assert "K8s Network Debugger" in result.stdout
        except subprocess.TimeoutExpired:
            pytest.fail("CLI help command timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_version(self):
        """Test CLI version command"""
        try:
            result = subprocess.run(
                [sys.executable, self.cli_path, "--version"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Assert
            assert result.returncode == 0
            assert "version" in result.stdout.lower()
        except subprocess.TimeoutExpired:
            pytest.fail("CLI version command timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_check_connection(self):
        """Test CLI connection check"""
        try:
            result = subprocess.run(
                [sys.executable, self.cli_path, "check-connection"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Assert
            # Should not crash, even if no cluster is available
            assert result.returncode in [0, 1]
            assert "cluster" in result.stdout.lower() or "error" in result.stderr.lower()
        except subprocess.TimeoutExpired:
            pytest.fail("CLI connection check timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_analyze_namespace(self):
        """Test CLI namespace analysis"""
        try:
            result = subprocess.run(
                [sys.executable, self.cli_path, "analyze", "default"],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            # Assert
            # Should not crash, even if no cluster is available
            assert result.returncode in [0, 1]
            assert "analysis" in result.stdout.lower() or "error" in result.stderr.lower()
        except subprocess.TimeoutExpired:
            pytest.fail("CLI namespace analysis timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_analyze_namespace_json(self):
        """Test CLI namespace analysis with JSON output"""
        try:
            result = subprocess.run(
                [sys.executable, self.cli_path, "analyze", "default", "--format", "json"],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            # Assert
            # Should not crash, even if no cluster is available
            assert result.returncode in [0, 1]
            if result.returncode == 0:
                # If successful, should be valid JSON
                import json
                try:
                    json.loads(result.stdout)
                except json.JSONDecodeError:
                    pytest.fail("Output is not valid JSON")
        except subprocess.TimeoutExpired:
            pytest.fail("CLI namespace analysis timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_invalid_command(self):
        """Test CLI with invalid command"""
        try:
            result = subprocess.run(
                [sys.executable, self.cli_path, "invalid-command"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Assert
            assert result.returncode != 0
            assert "error" in result.stderr.lower() or "usage" in result.stdout.lower()
        except subprocess.TimeoutExpired:
            pytest.fail("CLI invalid command timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_invalid_namespace(self):
        """Test CLI with invalid namespace"""
        try:
            result = subprocess.run(
                [sys.executable, self.cli_path, "analyze", "invalid-namespace"],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            # Assert
            # Should handle gracefully
            assert result.returncode in [0, 1]
        except subprocess.TimeoutExpired:
            pytest.fail("CLI invalid namespace timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_missing_arguments(self):
        """Test CLI with missing arguments"""
        try:
            result = subprocess.run(
                [sys.executable, self.cli_path, "analyze"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Assert
            assert result.returncode != 0
            assert "error" in result.stderr.lower() or "usage" in result.stdout.lower()
        except subprocess.TimeoutExpired:
            pytest.fail("CLI missing arguments timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_concurrent_execution(self):
        """Test CLI concurrent execution"""
        try:
            import concurrent.futures
            import time
            
            def run_cli():
                result = subprocess.run(
                    [sys.executable, self.cli_path, "check-connection"],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                return result.returncode
            
            # Run 3 concurrent CLI executions
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                futures = [executor.submit(run_cli) for _ in range(3)]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]
            
            # Assert
            assert len(results) == 3
            # All should complete without crashing
            for result in results:
                assert result in [0, 1]
        except subprocess.TimeoutExpired:
            pytest.fail("CLI concurrent execution timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_memory_usage(self):
        """Test CLI memory usage"""
        try:
            import psutil
            
            # Start CLI process
            process = subprocess.Popen(
                [sys.executable, self.cli_path, "check-connection"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait for completion
            stdout, stderr = process.communicate(timeout=30)
            
            # Get memory usage
            memory_info = process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024
            
            # Assert
            assert process.returncode in [0, 1]
            # Memory usage should be reasonable (less than 200MB)
            assert memory_mb < 200
        except subprocess.TimeoutExpired:
            process.kill()
            pytest.fail("CLI memory usage test timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_error_handling(self):
        """Test CLI error handling"""
        try:
            # Test with invalid kubectl configuration
            env = os.environ.copy()
            env["KUBECONFIG"] = "/invalid/path/kubeconfig"
            
            result = subprocess.run(
                [sys.executable, self.cli_path, "check-connection"],
                capture_output=True,
                text=True,
                timeout=30,
                env=env
            )
            
            # Assert
            # Should handle error gracefully
            assert result.returncode in [0, 1]
            assert "error" in result.stderr.lower() or "connection" in result.stdout.lower()
        except subprocess.TimeoutExpired:
            pytest.fail("CLI error handling test timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_output_formatting(self):
        """Test CLI output formatting"""
        try:
            result = subprocess.run(
                [sys.executable, self.cli_path, "analyze", "default"],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            # Assert
            if result.returncode == 0:
                # Check for proper formatting
                output = result.stdout
                assert len(output) > 0
                # Should contain some structured output
                assert any(keyword in output.lower() for keyword in [
                    "health", "score", "issues", "recommendations", "analysis"
                ])
        except subprocess.TimeoutExpired:
            pytest.fail("CLI output formatting test timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")

    def test_cli_performance(self):
        """Test CLI performance"""
        try:
            import time
            
            start_time = time.time()
            result = subprocess.run(
                [sys.executable, self.cli_path, "check-connection"],
                capture_output=True,
                text=True,
                timeout=30
            )
            end_time = time.time()
            
            execution_time = end_time - start_time
            
            # Assert
            assert result.returncode in [0, 1]
            # Should complete within reasonable time (less than 30 seconds)
            assert execution_time < 30
        except subprocess.TimeoutExpired:
            pytest.fail("CLI performance test timed out")
        except FileNotFoundError:
            pytest.skip("CLI file not found")
