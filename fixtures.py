"""
Common test fixtures for BSC AI Applications.

Provides reusable pytest fixtures for database setup, test clients,
mock data, and common test scenarios.
"""

import pytest
import tempfile
import os
import asyncio
from pathlib import Path
from typing import Dict, Any, Generator
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient


@pytest.fixture
def temp_directory() -> Generator[Path, None, None]:
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.fixture
def temp_database() -> Generator[str, None, None]:
    """Create a temporary SQLite database for testing."""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name
    
    yield db_path
    
    # Cleanup
    if os.path.exists(db_path):
        os.unlink(db_path)


@pytest.fixture
def mock_settings():
    """Mock application settings for testing."""
    return {
        'database_url': 'sqlite:///test.db',
        'api_key': 'test-api-key',
        'debug': True,
        'testing': True,
        'log_level': 'INFO'
    }


class BaseTestClient:
    """Base test client with common functionality."""
    
    def __init__(self, app):
        self.client = TestClient(app)
        self.headers = {'Content-Type': 'application/json'}
    
    def test_health_endpoint(self):
        """Standard health check test."""
        response = self.client.get('/api/health')
        assert response.status_code == 200
        data = response.json()
        assert data.get('status') == 'ok'
        return data
    
    def test_root_endpoint(self):
        """Standard root endpoint test."""
        response = self.client.get('/')
        assert response.status_code == 200
        return response.json()
    
    def post_json(self, endpoint: str, data: Dict[Any, Any], expected_status: int = 200):
        """Helper for JSON POST requests with validation."""
        response = self.client.post(endpoint, json=data, headers=self.headers)
        assert response.status_code == expected_status, f"Expected {expected_status}, got {response.status_code}: {response.text}"
        return response.json()
    
    def get_json(self, endpoint: str, expected_status: int = 200):
        """Helper for JSON GET requests with validation."""
        response = self.client.get(endpoint)
        assert response.status_code == expected_status, f"Expected {expected_status}, got {response.status_code}: {response.text}"
        return response.json()


@pytest.fixture
def base_test_client():
    """Factory fixture for creating base test clients."""
    def _create_client(app):
        return BaseTestClient(app)
    return _create_client


class DatabaseTestCase:
    """Base class for database-dependent tests."""
    
    @pytest.fixture(autouse=True)
    def setup_database(self, temp_database):
        """Set up database for testing."""
        self.db_path = temp_database
        # Override database URL in application
        with patch.dict(os.environ, {'DATABASE_URL': f'sqlite:///{self.db_path}'}):
            yield
    
    def cleanup_database(self):
        """Clean up database after tests."""
        if hasattr(self, 'db_path') and os.path.exists(self.db_path):
            os.unlink(self.db_path)


@pytest.fixture
def mock_external_services():
    """Mock common external services."""
    mocks = {}
    
    # Mock common APIs
    with patch('requests.get') as mock_get, \
         patch('requests.post') as mock_post:
        
        # Configure default responses
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {'status': 'ok'}
        
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {'result': 'success'}
        
        mocks['get'] = mock_get
        mocks['post'] = mock_post
        
        yield mocks


@pytest.fixture
def sample_csv_data():
    """Generate sample CSV data for testing."""
    return """sample_id,value,description
1,0.5,Test sample 1
2,1.0,Test sample 2
3,1.5,Test sample 3
4,2.0,Test sample 4
5,2.5,Test sample 5"""


@pytest.fixture
def sample_medical_data():
    """Generate sample medical data for testing."""
    return {
        'patient_id': 'P001',
        'age': 45,
        'gender': 'F',
        'diagnosis': 'Test Condition',
        'symptoms': ['symptom1', 'symptom2'],
        'medications': ['med1', 'med2'],
        'vital_signs': {
            'blood_pressure': '120/80',
            'heart_rate': 72,
            'temperature': 98.6
        }
    }


@pytest.fixture
def sample_imaging_metadata():
    """Generate sample neuroimaging metadata."""
    return {
        'subject_id': 'sub-001',
        'session_id': 'ses-001',
        'modality': 'T1w',
        'acquisition_date': '2023-12-15',
        'scanner': 'Siemens Prisma 3T',
        'sequence_parameters': {
            'tr': 2000,
            'te': 30,
            'flip_angle': 90,
            'voxel_size': [1.0, 1.0, 1.0]
        }
    }


@pytest.fixture
def mock_file_operations():
    """Mock file system operations for testing."""
    with patch('pathlib.Path.exists') as mock_exists, \
         patch('pathlib.Path.is_file') as mock_is_file, \
         patch('pathlib.Path.read_text') as mock_read_text, \
         patch('pathlib.Path.write_text') as mock_write_text:
        
        # Configure default behaviors
        mock_exists.return_value = True
        mock_is_file.return_value = True
        mock_read_text.return_value = "test content"
        
        yield {
            'exists': mock_exists,
            'is_file': mock_is_file,
            'read_text': mock_read_text,
            'write_text': mock_write_text
        }


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def async_test_client():
    """Async test client for async endpoints."""
    async def _create_async_client(app):
        from httpx import AsyncClient
        async with AsyncClient(app=app, base_url="http://test") as client:
            yield client
    return _create_async_client


def pytest_configure(config):
    """Pytest configuration for shared utilities."""
    # Add custom markers
    config.addinivalue_line("markers", "slow: mark test as slow running")
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "unit: mark test as unit test")
    config.addinivalue_line("markers", "api: mark test as API test")
    config.addinivalue_line("markers", "database: mark test as database-dependent")
    config.addinivalue_line("markers", "external: mark test as requiring external services")