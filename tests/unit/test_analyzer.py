import pytest
from datetime import datetime
from src.analyzers.storage_analyzer import StorageAnalyzer
from src.models import NormalizedStorage, UtilizationStatus, CollectionResult, CollectionStatus


class TestStorageAnalyzer:
    def test_summary_calculation(self):
        analyzer = StorageAnalyzer()
        
        resources = [
            NormalizedStorage(
                platform="NetApp",
                system="sys1",
                resource="vol1",
                capacity_tb=100,
                used_tb=50,
                utilization_percent=50.0,
                status=UtilizationStatus.NORMAL,
                timestamp=datetime.now()
            ),
            NormalizedStorage(
                platform="PowerScale",
                system="sys2",
                resource="vol2",
                capacity_tb=200,
                used_tb=180,
                utilization_percent=90.0,
                status=UtilizationStatus.CRITICAL,
                timestamp=datetime.now()
            )
        ]
        
        analyzer.add_resources(resources)
        summary = analyzer.get_summary()
        
        assert summary['total_resources'] == 2
        assert summary['total_capacity_tb'] == 300.0
        assert summary['total_used_tb'] == 230.0
        assert summary['overall_utilization_percent'] == 76.67
    
    def test_at_risk_resources(self):
        analyzer = StorageAnalyzer()
        
        resources = [
            NormalizedStorage(
                platform="Test",
                system="sys1",
                resource="vol1",
                capacity_tb=100,
                used_tb=50,
                utilization_percent=50.0,
                status=UtilizationStatus.NORMAL,
                timestamp=datetime.now()
            ),
            NormalizedStorage(
                platform="Test",
                system="sys2",
                resource="vol2",
                capacity_tb=100,
                used_tb=85,
                utilization_percent=85.0,
                status=UtilizationStatus.HIGH,
                timestamp=datetime.now()
            ),
            NormalizedStorage(
                platform="Test",
                system="sys3",
                resource="vol3",
                capacity_tb=100,
                used_tb=95,
                utilization_percent=95.0,
                status=UtilizationStatus.CRITICAL,
                timestamp=datetime.now()
            )
        ]
        
        analyzer.add_resources(resources)
        at_risk = analyzer.get_at_risk_resources()
        
        assert len(at_risk) == 2
        assert all(r.utilization_percent >= 80 for r in at_risk if r.utilization_percent)
    
    def test_critical_resources_only(self):
        analyzer = StorageAnalyzer()
        
        resources = [
            NormalizedStorage(
                platform="Test",
                system="sys1",
                resource="vol1",
                capacity_tb=100,
                used_tb=85,
                utilization_percent=85.0,
                status=UtilizationStatus.HIGH,
                timestamp=datetime.now()
            ),
            NormalizedStorage(
                platform="Test",
                system="sys2",
                resource="vol2",
                capacity_tb=100,
                used_tb=95,
                utilization_percent=95.0,
                status=UtilizationStatus.CRITICAL,
                timestamp=datetime.now()
            )
        ]
        
        analyzer.add_resources(resources)
        critical = analyzer.get_critical_resources()
        
        assert len(critical) == 1
        assert critical[0].status == UtilizationStatus.CRITICAL
    
    def test_failed_systems_tracking(self):
        analyzer = StorageAnalyzer()
        
        failed = [
            CollectionResult(
                system="sys1",
                platform="NetApp",
                status=CollectionStatus.TIMEOUT,
                error="Connection timeout"
            ),
            CollectionResult(
                system="sys2",
                platform="PowerScale",
                status=CollectionStatus.INVALID,
                error="Malformed JSON"
            )
        ]
        
        for f in failed:
            analyzer.add_failed_collection(f)
        
        failed_systems = analyzer.get_failed_systems()
        assert len(failed_systems) == 2
        assert all(f.status != CollectionStatus.SUCCESS for f in failed_systems)
    
    def test_platform_breakdown(self):
        analyzer = StorageAnalyzer()
        
        resources = [
            NormalizedStorage(
                platform="NetApp",
                system="sys1",
                resource="vol1",
                capacity_tb=100,
                used_tb=50,
                utilization_percent=50.0,
                status=UtilizationStatus.NORMAL,
                timestamp=datetime.now()
            ),
            NormalizedStorage(
                platform="NetApp",
                system="sys1",
                resource="vol2",
                capacity_tb=50,
                used_tb=25,
                utilization_percent=50.0,
                status=UtilizationStatus.NORMAL,
                timestamp=datetime.now()
            ),
            NormalizedStorage(
                platform="AWS",
                system="efs1",
                resource="fs-123",
                capacity_tb=20,
                used_tb=10,
                utilization_percent=50.0,
                status=UtilizationStatus.NORMAL,
                timestamp=datetime.now()
            )
        ]
        
        analyzer.add_resources(resources)
        summary = analyzer.get_summary()
        
        assert summary['platform_breakdown']['NetApp']['count'] == 2
        assert summary['platform_breakdown']['NetApp']['capacity_tb'] == 150
        assert summary['platform_breakdown']['AWS']['count'] == 1
        assert summary['platform_breakdown']['AWS']['capacity_tb'] == 20
