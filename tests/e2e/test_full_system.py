"""
End-to-end tests for complete system.
Tests the entire flow from data files to reports.
"""
import pytest
import json
from pathlib import Path
import subprocess
import sys


class TestFullSystem:
    """Test complete system end-to-end"""
    
    def test_assessment_data_processing(self):
        """
        Test that the system processes actual assessment data correctly.
        This is a smoke test that runs the full application.
        """
        # Run the application
        result = subprocess.run(
            [sys.executable, "-m", "src.main"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent.parent.parent
        )
        
        # Check it completed successfully
        assert result.returncode in [0, 1]  # 0 or 1 (critical resources found)
        
        # Verify output files were created
        output_dir = Path(__file__).parent.parent.parent / "output"
        assert output_dir.exists()
        assert (output_dir / "report.json").exists()
        assert (output_dir / "report.html").exists()
        
        # Verify JSON structure
        with open(output_dir / "report.json") as f:
            data = json.load(f)
        
        assert 'summary' in data
        assert 'resources' in data
        assert 'failed_collections' in data
        assert 'generated_at' in data
        
        # Verify we processed assessment data
        assert data['summary']['total_resources'] > 0
        
        # Verify HTML was generated
        with open(output_dir / "report.html") as f:
            html = f.read()
        
        assert '<!DOCTYPE html>' in html
        assert 'Storage' in html and 'Report' in html
    
    def test_malformed_data_handling(self, tmp_path):
        """Test that system handles malformed data gracefully"""
        # Create test environment
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        
        # Create valid data file
        with open(data_dir / "valid.json", 'w') as f:
            json.dump({
                "cluster": {"name": "test"},
                "volumes": [{
                    "name": "vol1",
                    "size_bytes": 1099511627776,
                    "used_bytes": 549755813888,
                    "state": "online",
                    "collection_time": "2026-12-08T00:00:00Z"
                }]
            }, f)
        
        # Create malformed data file
        with open(data_dir / "malformed.json", 'w') as f:
            f.write('{"invalid": json syntax')
        
        # Create config pointing to test dirs
        config_path = tmp_path / "config.json"
        with open(config_path, 'w') as f:
            json.dump({
                "data_directory": str(data_dir),
                "output_directory": str(output_dir),
                "thresholds": {
                    "warning": 80,
                    "high": 85,
                    "critical": 90
                }
            }, f)
        
        # Import and run with test config
        from src.config import Config
        from src.main import main as run_main
        
        # Note: This would need main() to accept config parameter
        # For now, this test verifies the concept
        # In production, we'd modify main() to accept config_path parameter
        
        # Manual test for now
        from src.collectors.file_collector import FileCollector
        collector = FileCollector(data_dir)
        results = collector.collect_all()
        
        # Should have both files
        assert len(results) == 2
        
        # One valid, one invalid
        statuses = [r.status.value for r in results]
        assert 'success' in statuses
        assert 'invalid' in statuses
    
    def test_empty_data_directory(self, tmp_path):
        """Test system behavior with no data files"""
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        
        from src.collectors.file_collector import FileCollector
        collector = FileCollector(data_dir)
        results = collector.collect_all()
        
        # Should return empty list, not crash
        assert results == []
    
    def test_configurable_thresholds(self, tmp_path):
        """Test that thresholds can be configured"""
        from src.models import NormalizedStorage, UtilizationStatus
        from datetime import datetime
        
        # Test with default thresholds
        resource = NormalizedStorage(
            platform="NetApp",
            system="test",
            resource="vol1",
            capacity_tb=100.0,
            used_tb=82.0,
            utilization_percent=82.0,
            status=UtilizationStatus.UNKNOWN,
            timestamp=datetime.now()
        )
        
        # Default: 82% = Warning
        status_default = resource.classify_status()
        assert status_default == UtilizationStatus.WARNING
        
        # Custom: 82% = High (stricter thresholds)
        status_custom = resource.classify_status({
            'warning': 75,
            'high': 80,
            'critical': 90
        })
        assert status_custom == UtilizationStatus.HIGH
