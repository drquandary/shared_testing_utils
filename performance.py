"""
Performance testing utilities for BSC AI Applications.

Provides tools for measuring response times, memory usage,
and throughput for API endpoints and data processing functions.
"""

import time
import psutil
import functools
import statistics
from typing import Dict, Any, List, Callable, Optional
from contextlib import contextmanager
from dataclasses import dataclass
import asyncio


@dataclass
class PerformanceMetrics:
    """Container for performance measurement results."""
    execution_time: float
    memory_usage_mb: float
    cpu_percent: float
    peak_memory_mb: Optional[float] = None
    iterations: int = 1
    
    @property
    def avg_time_per_iteration(self) -> float:
        """Average time per iteration."""
        return self.execution_time / self.iterations if self.iterations > 0 else 0.0


class PerformanceTestMixin:
    """Mixin class for adding performance testing capabilities."""
    
    def __init__(self):
        self.performance_results: List[PerformanceMetrics] = []
    
    def measure_performance(self, func: Callable, *args, iterations: int = 1, **kwargs) -> PerformanceMetrics:
        """Measure performance of a function call."""
        process = psutil.Process()
        
        # Get initial memory
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        peak_memory = initial_memory
        
        start_time = time.time()
        start_cpu = process.cpu_percent()
        
        # Execute function multiple times
        for _ in range(iterations):
            result = func(*args, **kwargs)
            
            # Track peak memory usage
            current_memory = process.memory_info().rss / 1024 / 1024
            peak_memory = max(peak_memory, current_memory)
        
        end_time = time.time()
        end_cpu = process.cpu_percent()
        final_memory = process.memory_info().rss / 1024 / 1024
        
        metrics = PerformanceMetrics(
            execution_time=end_time - start_time,
            memory_usage_mb=final_memory - initial_memory,
            cpu_percent=end_cpu - start_cpu,
            peak_memory_mb=peak_memory,
            iterations=iterations
        )
        
        self.performance_results.append(metrics)
        return metrics
    
    async def measure_async_performance(self, coro_func: Callable, *args, iterations: int = 1, **kwargs) -> PerformanceMetrics:
        """Measure performance of an async function."""
        process = psutil.Process()
        
        initial_memory = process.memory_info().rss / 1024 / 1024
        peak_memory = initial_memory
        
        start_time = time.time()
        start_cpu = process.cpu_percent()
        
        for _ in range(iterations):
            await coro_func(*args, **kwargs)
            
            current_memory = process.memory_info().rss / 1024 / 1024
            peak_memory = max(peak_memory, current_memory)
        
        end_time = time.time()
        end_cpu = process.cpu_percent()
        final_memory = process.memory_info().rss / 1024 / 1024
        
        metrics = PerformanceMetrics(
            execution_time=end_time - start_time,
            memory_usage_mb=final_memory - initial_memory,
            cpu_percent=end_cpu - start_cpu,
            peak_memory_mb=peak_memory,
            iterations=iterations
        )
        
        self.performance_results.append(metrics)
        return metrics
    
    def measure_api_endpoint(self, client, method: str, endpoint: str, 
                           data: Dict[str, Any] = None, iterations: int = 10) -> PerformanceMetrics:
        """Measure API endpoint performance."""
        def api_call():
            if method.upper() == 'GET':
                return client.get(endpoint)
            elif method.upper() == 'POST':
                return client.post(endpoint, json=data)
            elif method.upper() == 'PUT':
                return client.put(endpoint, json=data)
            elif method.upper() == 'DELETE':
                return client.delete(endpoint)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
        
        return self.measure_performance(api_call, iterations=iterations)
    
    def assert_performance_requirements(self, metrics: PerformanceMetrics, 
                                      max_time: float = None,
                                      max_memory_mb: float = None,
                                      max_cpu_percent: float = None):
        """Assert that performance metrics meet requirements."""
        if max_time is not None:
            assert metrics.execution_time <= max_time, \
                f"Execution time {metrics.execution_time:.2f}s exceeds maximum {max_time}s"
        
        if max_memory_mb is not None:
            assert metrics.memory_usage_mb <= max_memory_mb, \
                f"Memory usage {metrics.memory_usage_mb:.2f}MB exceeds maximum {max_memory_mb}MB"
        
        if max_cpu_percent is not None:
            assert metrics.cpu_percent <= max_cpu_percent, \
                f"CPU usage {metrics.cpu_percent:.2f}% exceeds maximum {max_cpu_percent}%"
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get summary of all performance measurements."""
        if not self.performance_results:
            return {'message': 'No performance measurements recorded'}
        
        times = [m.execution_time for m in self.performance_results]
        memories = [m.memory_usage_mb for m in self.performance_results]
        
        return {
            'total_tests': len(self.performance_results),
            'execution_time': {
                'mean': statistics.mean(times),
                'median': statistics.median(times),
                'min': min(times),
                'max': max(times),
                'stdev': statistics.stdev(times) if len(times) > 1 else 0.0
            },
            'memory_usage_mb': {
                'mean': statistics.mean(memories),
                'median': statistics.median(memories),
                'min': min(memories),
                'max': max(memories),
                'stdev': statistics.stdev(memories) if len(memories) > 1 else 0.0
            },
            'peak_memory_mb': max([m.peak_memory_mb for m in self.performance_results if m.peak_memory_mb])
        }


@contextmanager
def performance_monitor():
    """Context manager for monitoring performance during execution."""
    process = psutil.Process()
    
    initial_memory = process.memory_info().rss / 1024 / 1024
    start_time = time.time()
    start_cpu = process.cpu_percent()
    
    try:
        yield
    finally:
        end_time = time.time()
        end_cpu = process.cpu_percent()
        final_memory = process.memory_info().rss / 1024 / 1024
        
        metrics = PerformanceMetrics(
            execution_time=end_time - start_time,
            memory_usage_mb=final_memory - initial_memory,
            cpu_percent=end_cpu - start_cpu
        )
        
        print(f"Performance: {metrics.execution_time:.2f}s, "
              f"Memory: {metrics.memory_usage_mb:.2f}MB, "
              f"CPU: {metrics.cpu_percent:.1f}%")


def performance_test(max_time: float = None, max_memory_mb: float = None):
    """Decorator for performance testing functions."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            mixin = PerformanceTestMixin()
            metrics = mixin.measure_performance(func, *args, **kwargs)
            
            if max_time or max_memory_mb:
                mixin.assert_performance_requirements(
                    metrics, max_time=max_time, max_memory_mb=max_memory_mb
                )
            
            return metrics
        return wrapper
    return decorator


class LoadTester:
    """Simple load testing utility."""
    
    def __init__(self, client):
        self.client = client
        self.results: List[float] = []
    
    def run_load_test(self, endpoint: str, method: str = 'GET', 
                     data: Dict[str, Any] = None, 
                     concurrent_users: int = 10,
                     requests_per_user: int = 10) -> Dict[str, Any]:
        """Run a simple load test."""
        
        async def make_request():
            start_time = time.time()
            try:
                if method.upper() == 'GET':
                    response = self.client.get(endpoint)
                elif method.upper() == 'POST':
                    response = self.client.post(endpoint, json=data)
                else:
                    raise ValueError(f"Unsupported method: {method}")
                
                response_time = time.time() - start_time
                self.results.append(response_time)
                return response.status_code == 200
            except Exception as e:
                print(f"Request failed: {e}")
                return False
        
        # Simulate concurrent users
        successful_requests = 0
        total_requests = concurrent_users * requests_per_user
        
        for user in range(concurrent_users):
            for request in range(requests_per_user):
                success = asyncio.run(make_request())
                if success:
                    successful_requests += 1
        
        # Calculate statistics
        if self.results:
            return {
                'total_requests': total_requests,
                'successful_requests': successful_requests,
                'success_rate': (successful_requests / total_requests) * 100,
                'avg_response_time': statistics.mean(self.results),
                'min_response_time': min(self.results),
                'max_response_time': max(self.results),
                'median_response_time': statistics.median(self.results),
                'requests_per_second': total_requests / sum(self.results) if sum(self.results) > 0 else 0
            }
        else:
            return {'error': 'No successful requests recorded'}


class MemoryProfiler:
    """Profile memory usage of functions."""
    
    @staticmethod
    def profile_function(func: Callable, *args, **kwargs) -> Dict[str, Any]:
        """Profile memory usage of a function."""
        import tracemalloc
        
        tracemalloc.start()
        
        # Get initial memory
        process = psutil.Process()
        initial_memory = process.memory_info().rss
        
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        # Get final memory and tracemalloc stats
        final_memory = process.memory_info().rss
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        return {
            'execution_time': end_time - start_time,
            'memory_change_bytes': final_memory - initial_memory,
            'memory_change_mb': (final_memory - initial_memory) / 1024 / 1024,
            'tracemalloc_current_mb': current / 1024 / 1024,
            'tracemalloc_peak_mb': peak / 1024 / 1024,
            'result': result
        }
    
    @staticmethod
    @contextmanager
    def memory_context():
        """Context manager for memory profiling."""
        import tracemalloc
        
        tracemalloc.start()
        process = psutil.Process()
        initial_memory = process.memory_info().rss
        
        try:
            yield
        finally:
            final_memory = process.memory_info().rss
            current, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            
            print(f"Memory usage: {(final_memory - initial_memory) / 1024 / 1024:.2f}MB")
            print(f"Peak tracemalloc: {peak / 1024 / 1024:.2f}MB")