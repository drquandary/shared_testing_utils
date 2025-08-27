"""
Shared testing utilities for BSC AI Applications.

This module provides common testing infrastructure including:
- Test fixtures
- Mock data generators
- Database setup/teardown
- Coverage utilities
- Performance testing tools
"""

from .fixtures import *
from .mock_data import *
from .test_config import *
from .performance import *
from .coverage_utils import *

__version__ = "1.0.0"
__all__ = [
    "BaseTestClient",
    "DatabaseTestCase", 
    "MockDataGenerator",
    "TestConfig",
    "PerformanceTestMixin",
    "CoverageReporter"
]