"""
Safe Performance Tester with production guardrails
"""
import asyncio
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class TestResult(Enum):
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    TIMEOUT = "timeout"
    CIRCUIT_OPEN = "circuit_open"

@dataclass
class TestOutcome:
    result: TestResult
    latency_ms: Optional[float] = None
    error: Optional[str] = None
    skipped_reason: Optional[str] = None

class RateLimiter:
    """Token bucket rate limiter"""
    
    def __init__(self, max_rps: int = 5):
        self.max_rps = max_rps
        self.tokens = max_rps
        self.last_update = time.time()
        self.lock = asyncio.Lock()
    
    async def acquire(self):
        async with self.lock:
            now = time.time()
            # Add tokens based on time passed
            time_passed = now - self.last_update
            self.tokens = min(self.max_rps, self.tokens + time_passed * self.max_rps)
            self.last_update = now
            
            if self.tokens >= 1:
                self.tokens -= 1
                return True
            else:
                # Wait for next token
                wait_time = (1 - self.tokens) / self.max_rps
                await asyncio.sleep(wait_time)
                self.tokens = 0
                return True

class CircuitBreaker:
    """Circuit breaker pattern for fault tolerance"""
    
    def __init__(self, failure_threshold: int = 3, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    def is_open(self) -> bool:
        if self.state == "OPEN":
            # Check if recovery timeout has passed
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = "HALF_OPEN"
                return False
            return True
        return False
    
    def record_success(self):
        self.failure_count = 0
        self.state = "CLOSED"
    
    def record_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
            logger.warning(f"Circuit breaker opened after {self.failure_count} failures")

class ClusterHealthChecker:
    """Check if cluster can handle testing load"""
    
    def __init__(self, k8s_service):
        self.k8s_service = k8s_service
    
    async def is_cluster_healthy(self) -> bool:
        """Check if cluster is healthy enough for testing"""
        try:
            # Get cluster metrics (simplified)
            nodes = self.k8s_service.get_nodes()
            
            if not nodes:
                return False
            
            # Check if any nodes are not ready
            for node in nodes:
                if node.get("status") != "Ready":
                    logger.warning(f"Node {node['name']} is not ready")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

class SafePerformanceTester:
    """
    Production-safe network performance tester with guardrails
    """
    
    def __init__(self, k8s_service, max_rps: int = 5):
        self.k8s_service = k8s_service
        self.rate_limiter = RateLimiter(max_rps)
        self.circuit_breaker = CircuitBreaker()
        self.health_checker = ClusterHealthChecker(k8s_service)
        self.max_concurrent_tests = 3
        self.test_timeout = 30
    
    async def test_connectivity_safe(
        self, 
        source_pod: str, 
        targets: List[str], 
        namespace: str = "default"
    ) -> Dict[str, Any]:
        """
        Test connectivity with safety guardrails
        """
        logger.info(f"Starting safe connectivity test from {source_pod} to {len(targets)} targets")
        
        # 1. Check cluster health
        if not await self.health_checker.is_cluster_healthy():
            return {
                "status": "skipped",
                "reason": "Cluster not healthy",
                "results": []
            }
        
        # 2. Check circuit breaker
        if self.circuit_breaker.is_open():
            return {
                "status": "skipped", 
                "reason": "Circuit breaker open",
                "results": []
            }
        
        # 3. Limit concurrent tests
        semaphore = asyncio.Semaphore(self.max_concurrent_tests)
        
        # 4. Run tests with rate limiting
        tasks = []
        for target in targets:
            task = self._test_single_with_guards(
                semaphore, source_pod, target, namespace
            )
            tasks.append(task)
        
        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            processed_results = []
            success_count = 0
            
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    processed_results.append(TestOutcome(
                        result=TestResult.FAILED,
                        error=str(result)
                    ))
                else:
                    processed_results.append(result)
                    if result.result == TestResult.SUCCESS:
                        success_count += 1
            
            # Update circuit breaker
            if success_count == 0 and len(targets) > 0:
                self.circuit_breaker.record_failure()
            else:
                self.circuit_breaker.record_success()
            
            return {
                "status": "completed",
                "results": [
                    {
                        "target": targets[i],
                        "result": r.result.value,
                        "latency_ms": r.latency_ms,
                        "error": r.error,
                        "skipped_reason": r.skipped_reason
                    }
                    for i, r in enumerate(processed_results)
                ],
                "summary": {
                    "total": len(targets),
                    "success": success_count,
                    "failed": len(targets) - success_count
                }
            }
            
        except Exception as e:
            logger.error(f"Connectivity test failed: {e}")
            self.circuit_breaker.record_failure()
            return {
                "status": "error",
                "error": str(e),
                "results": []
            }
    
    async def _test_single_with_guards(
        self, 
        semaphore: asyncio.Semaphore,
        source_pod: str, 
        target: str, 
        namespace: str
    ) -> TestOutcome:
        """Test single target with all safety guards"""
        
        async with semaphore:
            # Rate limiting
            await self.rate_limiter.acquire()
            
            # Check circuit breaker again
            if self.circuit_breaker.is_open():
                return TestOutcome(
                    result=TestResult.CIRCUIT_OPEN,
                    skipped_reason="Circuit breaker open"
                )
            
            try:
                # Run test with timeout
                result = await asyncio.wait_for(
                    self._run_ping_test(source_pod, target, namespace),
                    timeout=self.test_timeout
                )
                
                if result:
                    return TestOutcome(
                        result=TestResult.SUCCESS,
                        latency_ms=result.get("latency_ms")
                    )
                else:
                    return TestOutcome(
                        result=TestResult.FAILED,
                        error="No result from ping test"
                    )
                    
            except asyncio.TimeoutError:
                return TestOutcome(
                    result=TestResult.TIMEOUT,
                    error=f"Test timed out after {self.test_timeout}s"
                )
            except Exception as e:
                return TestOutcome(
                    result=TestResult.FAILED,
                    error=str(e)
                )
    
    async def _run_ping_test(self, source_pod: str, target: str, namespace: str) -> Optional[Dict]:
        """Run ping test from source pod to target"""
        try:
            # Use kubectl exec with timeout
            command = f"ping -c 3 -W 5 {target}"
            output = self.k8s_service._run_kubectl(
                f"exec -n {namespace} {source_pod} -- {command}",
                timeout=15
            )
            
            if output and "0% packet loss" in output:
                # Extract latency (simplified)
                lines = output.split('\n')
                for line in lines:
                    if "avg" in line:
                        # Extract average latency
                        parts = line.split('/')
                        if len(parts) >= 5:
                            avg_latency = float(parts[4])
                            return {"latency_ms": avg_latency}
                
                return {"latency_ms": None}
            
            return None
            
        except Exception as e:
            logger.error(f"Ping test failed: {e}")
            return None
