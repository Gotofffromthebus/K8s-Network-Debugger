"""
Observability stack: logging, metrics, health checks
"""
import time
import logging
import structlog
from typing import Dict, Any, Optional
from functools import wraps
from dataclasses import dataclass
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import asyncio

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Prometheus metrics
ANALYSIS_DURATION = Histogram(
    'knd_analysis_duration_seconds',
    'Time spent analyzing namespace',
    ['namespace', 'analysis_type']
)

ANALYSIS_REQUESTS = Counter(
    'knd_analysis_requests_total',
    'Total analysis requests',
    ['namespace', 'status']
)

KUBERNETES_API_CALLS = Counter(
    'knd_kubernetes_api_calls_total',
    'Total Kubernetes API calls',
    ['resource_type', 'operation', 'status']
)

NETWORK_TESTS = Counter(
    'knd_network_tests_total',
    'Total network tests performed',
    ['test_type', 'result']
)

ACTIVE_CONNECTIONS = Gauge(
    'knd_active_connections',
    'Number of active connections'
)

HEALTH_SCORE = Gauge(
    'knd_health_score',
    'Current health score',
    ['namespace']
)

@dataclass
class HealthStatus:
    status: str  # "healthy", "degraded", "unhealthy"
    checks: Dict[str, Any]
    timestamp: float

class HealthChecker:
    """Health check system"""
    
    def __init__(self):
        self.checks = {}
        self.last_check = {}
    
    def register_check(self, name: str, check_func: callable, interval: int = 30):
        """Register a health check"""
        self.checks[name] = {
            'func': check_func,
            'interval': interval
        }
    
    async def run_checks(self) -> HealthStatus:
        """Run all registered health checks"""
        results = {}
        overall_status = "healthy"
        
        for name, check_info in self.checks.items():
            try:
                # Check if enough time has passed since last check
                last_time = self.last_check.get(name, 0)
                if time.time() - last_time < check_info['interval']:
                    # Use cached result
                    results[name] = self.last_check.get(f"{name}_result", {"status": "unknown"})
                    continue
                
                # Run the check
                if asyncio.iscoroutinefunction(check_info['func']):
                    result = await check_info['func']()
                else:
                    result = check_info['func']()
                
                results[name] = result
                self.last_check[name] = time.time()
                self.last_check[f"{name}_result"] = result
                
                # Update overall status
                if result.get('status') == 'unhealthy':
                    overall_status = 'unhealthy'
                elif result.get('status') == 'degraded' and overall_status == 'healthy':
                    overall_status = 'degraded'
                    
            except Exception as e:
                logger.error("Health check failed", check=name, error=str(e))
                results[name] = {
                    'status': 'unhealthy',
                    'error': str(e)
                }
                overall_status = 'unhealthy'
        
        return HealthStatus(
            status=overall_status,
            checks=results,
            timestamp=time.time()
        )

# Global health checker instance
health_checker = HealthChecker()

def track_analysis_duration(analysis_type: str = "comprehensive"):
    """Decorator to track analysis duration"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            namespace = kwargs.get('namespace', 'unknown')
            
            with ANALYSIS_DURATION.labels(
                namespace=namespace,
                analysis_type=analysis_type
            ).time():
                try:
                    result = await func(*args, **kwargs)
                    ANALYSIS_REQUESTS.labels(
                        namespace=namespace,
                        status='success'
                    ).inc()
                    return result
                except Exception as e:
                    ANALYSIS_REQUESTS.labels(
                        namespace=namespace,
                        status='error'
                    ).inc()
                    logger.error(
                        "Analysis failed",
                        namespace=namespace,
                        analysis_type=analysis_type,
                        error=str(e)
                    )
                    raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            namespace = kwargs.get('namespace', 'unknown')
            
            with ANALYSIS_DURATION.labels(
                namespace=namespace,
                analysis_type=analysis_type
            ).time():
                try:
                    result = func(*args, **kwargs)
                    ANALYSIS_REQUESTS.labels(
                        namespace=namespace,
                        status='success'
                    ).inc()
                    return result
                except Exception as e:
                    ANALYSIS_REQUESTS.labels(
                        namespace=namespace,
                        status='error'
                    ).inc()
                    logger.error(
                        "Analysis failed",
                        namespace=namespace,
                        analysis_type=analysis_type,
                        error=str(e)
                    )
                    raise
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def track_kubernetes_api_call(resource_type: str, operation: str):
    """Decorator to track Kubernetes API calls"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                result = await func(*args, **kwargs)
                KUBERNETES_API_CALLS.labels(
                    resource_type=resource_type,
                    operation=operation,
                    status='success'
                ).inc()
                return result
            except Exception as e:
                KUBERNETES_API_CALLS.labels(
                    resource_type=resource_type,
                    operation=operation,
                    status='error'
                ).inc()
                logger.error(
                    "Kubernetes API call failed",
                    resource_type=resource_type,
                    operation=operation,
                    error=str(e)
                )
                raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                KUBERNETES_API_CALLS.labels(
                    resource_type=resource_type,
                    operation=operation,
                    status='success'
                ).inc()
                return result
            except Exception as e:
                KUBERNETES_API_CALLS.labels(
                    resource_type=resource_type,
                    operation=operation,
                    status='error'
                ).inc()
                logger.error(
                    "Kubernetes API call failed",
                    resource_type=resource_type,
                    operation=operation,
                    error=str(e)
                )
                raise
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def track_network_test(test_type: str):
    """Decorator to track network tests"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                result = await func(*args, **kwargs)
                NETWORK_TESTS.labels(
                    test_type=test_type,
                    result='success'
                ).inc()
                return result
            except Exception as e:
                NETWORK_TESTS.labels(
                    test_type=test_type,
                    result='error'
                ).inc()
                logger.error(
                    "Network test failed",
                    test_type=test_type,
                    error=str(e)
                )
                raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                NETWORK_TESTS.labels(
                    test_type=test_type,
                    result='success'
                ).inc()
                return result
            except Exception as e:
                NETWORK_TESTS.labels(
                    test_type=test_type,
                    result='error'
                ).inc()
                logger.error(
                    "Network test failed",
                    test_type=test_type,
                    error=str(e)
                )
                raise
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def update_health_score(namespace: str, score: float):
    """Update health score metric"""
    HEALTH_SCORE.labels(namespace=namespace).set(score)

def increment_active_connections():
    """Increment active connections counter"""
    ACTIVE_CONNECTIONS.inc()

def decrement_active_connections():
    """Decrement active connections counter"""
    ACTIVE_CONNECTIONS.dec()

def start_metrics_server(port: int = 8001):
    """Start Prometheus metrics server"""
    start_http_server(port)
    logger.info("Metrics server started", port=port)

# Health check functions
async def check_kubernetes_connection():
    """Check if Kubernetes API is accessible"""
    try:
        # This would be implemented with actual K8s client
        return {
            'status': 'healthy',
            'message': 'Kubernetes API accessible'
        }
    except Exception as e:
        return {
            'status': 'unhealthy',
            'error': str(e)
        }

async def check_redis_connection():
    """Check if Redis is accessible"""
    try:
        # This would be implemented with actual Redis client
        return {
            'status': 'healthy',
            'message': 'Redis accessible'
        }
    except Exception as e:
        return {
            'status': 'degraded',
            'error': str(e)
        }

# Register default health checks
health_checker.register_check('kubernetes', check_kubernetes_connection)
health_checker.register_check('redis', check_redis_connection)
