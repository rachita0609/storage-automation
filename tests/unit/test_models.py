import pytest
from datetime import datetime
from src.models import NormalizedStorage, UtilizationStatus, CollectionStatus, CollectionResult


class TestUtilizationStatus:
    def test_classification_normal(self):
        storage = NormalizedStorage(
            platform="Test",
            system="system1",
            resource="vol1",
            capacity_tb=100,
            used_tb=50,
            utilization_percent=50.0,
            status=UtilizationStatus.UNKNOWN,
            timestamp=datetime.now()
        )
        assert storage.classify_status() == UtilizationStatus.NORMAL
    
    def test_classification_warning(self):
        storage = NormalizedStorage(
            platform="Test",
            system="system1",
            resource="vol1",
            capacity_tb=100,
            used_tb=82,
            utilization_percent=82.0,
            status=UtilizationStatus.UNKNOWN,
            timestamp=datetime.now()
        )
        assert storage.classify_status() == UtilizationStatus.WARNING
    
    def test_classification_high(self):
        storage = NormalizedStorage(
            platform="Test",
            system="system1",
            resource="vol1",
            capacity_tb=100,
            used_tb=87,
            utilization_percent=87.0,
            status=UtilizationStatus.UNKNOWN,
            timestamp=datetime.now()
        )
        assert storage.classify_status() == UtilizationStatus.HIGH
    
    def test_classification_critical(self):
        storage = NormalizedStorage(
            platform="Test",
            system="system1",
            resource="vol1",
            capacity_tb=100,
            used_tb=95,
            utilization_percent=95.0,
            status=UtilizationStatus.UNKNOWN,
            timestamp=datetime.now()
        )
        assert storage.classify_status() == UtilizationStatus.CRITICAL
    
    def test_classification_boundary_80(self):
        storage = NormalizedStorage(
            platform="Test",
            system="system1",
            resource="vol1",
            capacity_tb=100,
            used_tb=80,
            utilization_percent=80.0,
            status=UtilizationStatus.UNKNOWN,
            timestamp=datetime.now()
        )
        assert storage.classify_status() == UtilizationStatus.WARNING
    
    def test_classification_boundary_85(self):
        storage = NormalizedStorage(
            platform="Test",
            system="system1",
            resource="vol1",
            capacity_tb=100,
            used_tb=85,
            utilization_percent=85.0,
            status=UtilizationStatus.UNKNOWN,
            timestamp=datetime.now()
        )
        assert storage.classify_status() == UtilizationStatus.HIGH
    
    def test_classification_boundary_90(self):
        storage = NormalizedStorage(
            platform="Test",
            system="system1",
            resource="vol1",
            capacity_tb=100,
            used_tb=90,
            utilization_percent=90.0,
            status=UtilizationStatus.UNKNOWN,
            timestamp=datetime.now()
        )
        assert storage.classify_status() == UtilizationStatus.CRITICAL
    
    def test_classification_unknown_no_utilization(self):
        storage = NormalizedStorage(
            platform="Test",
            system="system1",
            resource="vol1",
            capacity_tb=100,
            used_tb=None,
            utilization_percent=None,
            status=UtilizationStatus.UNKNOWN,
            timestamp=datetime.now()
        )
        assert storage.classify_status() == UtilizationStatus.UNKNOWN


class TestCollectionResult:
    def test_collection_success(self):
        result = CollectionResult(
            system="test-system",
            platform="NetApp",
            status=CollectionStatus.SUCCESS,
            data={"test": "data"}
        )
        assert result.status == CollectionStatus.SUCCESS
        assert result.data is not None
        assert result.error is None
    
    def test_collection_timeout(self):
        result = CollectionResult(
            system="test-system",
            platform="NetApp",
            status=CollectionStatus.TIMEOUT,
            error="Connection timeout"
        )
        assert result.status == CollectionStatus.TIMEOUT
        assert result.error == "Connection timeout"
        assert result.data is None
