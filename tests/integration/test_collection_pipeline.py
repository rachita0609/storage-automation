"""
Integration tests for collection pipeline.
Tests interaction between collectors, normalizers, and analyzers.
"""
import pytest
from pathlib import Path
from src.collectors.file_collector import FileCollector
from src.normalizers import NetAppNormalizer, PowerScaleNormalizer, AWSNormalizer
from src.analyzers.storage_analyzer import StorageAnalyzer
from src.models import CollectionStatus


class TestCollectionPipeline:
    """Test full collection to normalization to analysis pipeline"""
    
    def test_full_pipeline_netapp(self, tmp_path):
        """Test complete pipeline with NetApp data"""
        # Create test data file
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        
        netapp_data = {
            "cluster": {"name": "test-cluster"},
            "volumes": [
                {
                    "name": "vol1",
                    "size_bytes": 1099511627776,  # 1 TB
                    "used_bytes": 879609302220,   # 800 GB (80%)
                    "state": "online",
                    "collection_time": "2026-12-08T00:00:00Z"
                }
            ]
        }
        
        import json
        with open(data_dir / "netapp_storage.json", 'w') as f:
            json.dump(netapp_data, f)
        
        # Test pipeline
        # 1. Collect
        collector = FileCollector(data_dir)
        results = collector.collect_all()
        
        assert len(results) == 1
        assert results[0].status == CollectionStatus.SUCCESS
        
        # 2. Normalize
        normalizer = NetAppNormalizer()
        normalized = normalizer.normalize(results[0].data)
        
        assert len(normalized) == 1
        assert normalized[0].platform == "NetApp"
        assert normalized[0].utilization_percent == pytest.approx(80.0, rel=0.1)
        
        # 3. Analyze
        analyzer = StorageAnalyzer()
        analyzer.add_resources(normalized)
        
        summary = analyzer.get_summary()
        assert summary['total_resources'] == 1
        assert summary['status_breakdown']['Warning'] == 1
    
    def test_pipeline_with_multiple_platforms(self, tmp_path):
        """Test pipeline with NetApp, PowerScale, and AWS data"""
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        
        # Create test data for all platforms
        import json
        
        # NetApp
        with open(data_dir / "netapp.json", 'w') as f:
            json.dump({
                "cluster": {"name": "netapp-01"},
                "volumes": [{
                    "name": "vol1",
                    "size_bytes": 1099511627776,
                    "used_bytes": 989560464998,  # 90%
                    "state": "online",
                    "collection_time": "2026-12-08T00:00:00Z"
                }]
            }, f)
        
        # PowerScale
        with open(data_dir / "powerscale.json", 'w') as f:
            json.dump({
                "systems": [{
                    "system": "powerscale-01",
                    "pools": [{
                        "pool": "pool1",
                        "total_tb": 100,
                        "available_tb": 20,  # 80% used
                        "collection_time": "2026-12-08T00:00:00Z"
                    }]
                }]
            }, f)
        
        # AWS
        with open(data_dir / "aws.json", 'w') as f:
            json.dump({
                "resources": [{
                    "resource_id": "efs:fs-001",
                    "service": "EFS",
                    "storage_bytes": 1099511627776,
                    "region": "us-east-1",
                    "collection_time": "2026-12-08T00:00:00Z"
                }]
            }, f)
        
        # Collect from all
        collector = FileCollector(data_dir)
        results = collector.collect_all()
        
        assert len(results) == 3
        
        # Normalize all
        analyzer = StorageAnalyzer()
        normalizers = {
            'netapp': NetAppNormalizer(),
            'powerscale': PowerScaleNormalizer(),
            'aws': AWSNormalizer()
        }
        
        for result in results:
            if result.status == CollectionStatus.SUCCESS:
                # Determine platform from filename
                if 'netapp' in result.system:
                    normalized = normalizers['netapp'].normalize(result.data)
                elif 'powerscale' in result.system:
                    normalized = normalizers['powerscale'].normalize(result.data)
                elif 'aws' in result.system:
                    normalized = normalizers['aws'].normalize(result.data)
                
                analyzer.add_resources(normalized)
        
        # Analyze
        summary = analyzer.get_summary()
        assert summary['total_resources'] == 3
        assert 'NetApp' in summary['platform_breakdown']
        assert 'PowerScale' in summary['platform_breakdown']
        assert 'AWS' in summary['platform_breakdown']
