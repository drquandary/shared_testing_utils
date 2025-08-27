"""
Shared test configuration for BSC AI Applications.

Provides consistent test configuration including pytest settings,
coverage requirements, and testing standards.
"""

import os
from typing import Dict, Any, List
from pathlib import Path


class TestConfig:
    """Central configuration for testing standards."""
    
    # Coverage requirements
    MINIMUM_COVERAGE = 80.0
    STRICT_COVERAGE = 90.0
    
    # Test execution settings
    DEFAULT_TIMEOUT = 30  # seconds
    SLOW_TEST_TIMEOUT = 300  # seconds
    
    # File patterns for test discovery
    TEST_PATTERNS = [
        'test_*.py',
        '*_test.py',
        'tests/*.py'
    ]
    
    # Directories to exclude from coverage
    COVERAGE_EXCLUDE = [
        'tests/*',
        'test_*',
        'venv/*',
        '.venv/*',
        'env/*',
        '__pycache__/*',
        '*.pyc',
        'setup.py',
        'conftest.py'
    ]
    
    # Required test categories for production readiness
    REQUIRED_TEST_CATEGORIES = [
        'unit',           # Unit tests for individual functions/methods
        'integration',    # Integration tests for component interaction
        'api',           # API endpoint tests
        'validation',    # Input validation tests
        'error_handling', # Error handling tests
        'performance'    # Basic performance tests
    ]
    
    # Application type specific requirements
    MEDICAL_APP_REQUIREMENTS = {
        'data_validation': True,
        'phi_protection': True,
        'audit_logging': True,
        'error_handling': True,
        'data_integrity': True
    }
    
    IMAGING_APP_REQUIREMENTS = {
        'file_handling': True,
        'data_validation': True,
        'quality_metrics': True,
        'batch_processing': True,
        'memory_management': True
    }
    
    INTEGRATION_APP_REQUIREMENTS = {
        'api_endpoints': True,
        'external_services': True,
        'data_transformation': True,
        'error_recovery': True,
        'security': True
    }
    
    @classmethod
    def get_pytest_config(cls) -> Dict[str, Any]:
        """Get pytest configuration."""
        return {
            'testpaths': ['tests'],
            'python_files': cls.TEST_PATTERNS,
            'python_classes': ['Test*', '*Test', '*Tests'],
            'python_functions': ['test_*'],
            'addopts': [
                '--verbose',
                '--tb=short',
                '--strict-markers',
                '--strict-config',
                f'--timeout={cls.DEFAULT_TIMEOUT}'
            ],
            'markers': [
                'slow: marks tests as slow (deselect with -m "not slow")',
                'integration: marks tests as integration tests',
                'unit: marks tests as unit tests', 
                'api: marks tests as API tests',
                'database: marks tests as database tests',
                'external: marks tests requiring external services',
                'performance: marks tests as performance tests',
                'medical: marks tests for medical applications',
                'imaging: marks tests for imaging applications',
                'security: marks tests for security functionality'
            ],
            'filterwarnings': [
                'ignore::DeprecationWarning',
                'ignore::PendingDeprecationWarning'
            ],
            'timeout_method': 'thread'
        }
    
    @classmethod  
    def get_coverage_config(cls) -> Dict[str, Any]:
        """Get coverage configuration."""
        return {
            'source': ['app'],
            'omit': cls.COVERAGE_EXCLUDE,
            'show_missing': True,
            'skip_covered': False,
            'fail_under': cls.MINIMUM_COVERAGE,
            'precision': 2,
            'report': {
                'exclude_lines': [
                    'pragma: no cover',
                    'def __repr__',
                    'if self.debug:',
                    'if settings.DEBUG',
                    'raise AssertionError',
                    'raise NotImplementedError',
                    'if 0:',
                    'if __name__ == .__main__.:'
                ]
            }
        }
    
    @classmethod
    def get_app_type_requirements(cls, app_type: str) -> Dict[str, bool]:
        """Get testing requirements for application type."""
        requirements_map = {
            'medical': cls.MEDICAL_APP_REQUIREMENTS,
            'imaging': cls.IMAGING_APP_REQUIREMENTS,
            'integration': cls.INTEGRATION_APP_REQUIREMENTS
        }
        return requirements_map.get(app_type, {})
    
    @classmethod
    def generate_pytest_ini(cls, app_path: Path) -> str:
        """Generate pytest.ini content for an application."""
        config = cls.get_pytest_config()
        
        ini_content = "[tool:pytest]\n"
        ini_content += f"testpaths = {' '.join(config['testpaths'])}\n"
        ini_content += f"python_files = {' '.join(config['python_files'])}\n"
        ini_content += f"python_classes = {' '.join(config['python_classes'])}\n" 
        ini_content += f"python_functions = {' '.join(config['python_functions'])}\n"
        ini_content += f"addopts = {' '.join(config['addopts'])}\n"
        
        # Add markers
        for marker in config['markers']:
            ini_content += f"markers = {marker}\n"
        
        # Add filter warnings
        for warning in config['filterwarnings']:
            ini_content += f"filterwarnings = {warning}\n"
            
        return ini_content
    
    @classmethod
    def generate_coverage_config(cls) -> str:
        """Generate .coveragerc content."""
        config = cls.get_coverage_config()
        
        content = "[run]\n"
        content += f"source = {', '.join(config['source'])}\n"
        content += f"omit = {', '.join(config['omit'])}\n"
        content += "\n[report]\n"
        content += f"show_missing = {str(config['show_missing']).lower()}\n"
        content += f"skip_covered = {str(config['skip_covered']).lower()}\n"
        content += f"fail_under = {config['fail_under']}\n"
        content += f"precision = {config['precision']}\n"
        
        # Exclude lines
        content += "\nexclude_lines =\n"
        for line in config['report']['exclude_lines']:
            content += f"    {line}\n"
            
        return content
    
    @classmethod
    def validate_test_structure(cls, app_path: Path) -> Dict[str, Any]:
        """Validate that an application has proper test structure."""
        results = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'recommendations': []
        }
        
        tests_dir = app_path / 'tests'
        if not tests_dir.exists():
            results['valid'] = False
            results['errors'].append('tests/ directory not found')
        
        # Check for test files
        if tests_dir.exists():
            test_files = list(tests_dir.glob('test_*.py'))
            if not test_files:
                results['warnings'].append('No test files found in tests/ directory')
        
        # Check for pytest configuration
        pytest_files = ['pytest.ini', 'pyproject.toml', 'tox.ini', 'setup.cfg']
        has_pytest_config = any((app_path / f).exists() for f in pytest_files)
        if not has_pytest_config:
            results['recommendations'].append('Add pytest configuration file')
        
        # Check for coverage configuration
        coverage_files = ['.coveragerc', 'pyproject.toml']
        has_coverage_config = any((app_path / f).exists() for f in coverage_files)
        if not has_coverage_config:
            results['recommendations'].append('Add coverage configuration')
        
        return results


def create_conftest_py() -> str:
    """Generate conftest.py template."""
    return '''"""
Pytest configuration for the application.

This file is automatically loaded by pytest and provides
shared fixtures and configuration for all tests.
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import shared fixtures
from shared_testing_utils.fixtures import *
from shared_testing_utils.mock_data import MockDataGenerator

# Application-specific fixtures can be added here
@pytest.fixture
def app():
    """Create application instance for testing."""
    from app.main import app
    return app

@pytest.fixture  
def client(app):
    """Create test client."""
    from fastapi.testclient import TestClient
    return TestClient(app)

@pytest.fixture
def mock_data():
    """Provide mock data generator."""
    return MockDataGenerator()
'''


def create_test_requirements() -> str:
    """Generate test requirements file."""
    return '''# Testing dependencies
pytest>=7.0.0
pytest-asyncio>=0.21.0
pytest-cov>=4.0.0
pytest-mock>=3.10.0
pytest-timeout>=2.1.0
pytest-xdist>=3.0.0
httpx>=0.24.0
coverage>=7.0.0
factory-boy>=3.2.0
faker>=18.0.0

# Development dependencies
black>=23.0.0
flake8>=6.0.0
mypy>=1.0.0
isort>=5.12.0
pre-commit>=3.0.0
'''