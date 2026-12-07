import pytest
import json
from pathlib import Path
from src.collectors.file_collector import FileCollector
from src.models import CollectionStatus


class TestFileCollector:
    def test_collect_success(self, tmp_path):
        data_file = tmp_path / "netapp-system1.json"
        data = {
            'platform': 'netapp',
            'cluster': 'netapp-01',
            'collection_status': 'success',
            'volumes': []
        }
        
        with open(data_file, 'w') as f:
            json.dump(data, f)
        
        collector = FileCollector(tmp_path)
        results = collector.collect_all()
        
        assert len(results) == 1
        assert results[0].status == CollectionStatus.SUCCESS
        assert results[0].data is not None
    
    def test_collect_timeout(self, tmp_path):
        data_file = tmp_path / "timeout-system.json"
        data = {
            'platform': 'netapp',
            'collection_status': 'timeout'
        }
        
        with open(data_file, 'w') as f:
            json.dump(data, f)
        
        collector = FileCollector(tmp_path)
        results = collector.collect_all()
        
        assert len(results) == 1
        assert results[0].status == CollectionStatus.TIMEOUT
        assert results[0].error is not None
    
    def test_collect_invalid(self, tmp_path):
        data_file = tmp_path / "invalid-system.json"
        data = {
            'platform': 'netapp',
            'collection_status': 'invalid'
        }
        
        with open(data_file, 'w') as f:
            json.dump(data, f)
        
        collector = FileCollector(tmp_path)
        results = collector.collect_all()
        
        assert len(results) == 1
        assert results[0].status == CollectionStatus.INVALID
    
    def test_collect_malformed_json(self, tmp_path):
        data_file = tmp_path / "malformed.json"
        
        with open(data_file, 'w') as f:
            f.write("{this is not valid json")
        
        collector = FileCollector(tmp_path)
        results = collector.collect_all()
        
        assert len(results) == 1
        assert results[0].status == CollectionStatus.INVALID
        assert "JSON decode error" in results[0].error
    
    def test_collect_empty_directory(self, tmp_path):
        collector = FileCollector(tmp_path)
        results = collector.collect_all()
        
        assert len(results) == 0
    
    def test_collect_mixed_scenarios(self, tmp_path):
        success_file = tmp_path / "success.json"
        with open(success_file, 'w') as f:
            json.dump({'platform': 'netapp', 'collection_status': 'success', 'volumes': []}, f)
        
        timeout_file = tmp_path / "timeout.json"
        with open(timeout_file, 'w') as f:
            json.dump({'platform': 'powerscale', 'collection_status': 'timeout'}, f)
        
        invalid_file = tmp_path / "invalid.json"
        with open(invalid_file, 'w') as f:
            f.write("{malformed")
        
        collector = FileCollector(tmp_path)
        results = collector.collect_all()
        
        assert len(results) == 3
        
        success_count = sum(1 for r in results if r.status == CollectionStatus.SUCCESS)
        timeout_count = sum(1 for r in results if r.status == CollectionStatus.TIMEOUT)
        invalid_count = sum(1 for r in results if r.status == CollectionStatus.INVALID)
        
        assert success_count == 1
        assert timeout_count == 1
        assert invalid_count == 1
