import json
from pathlib import Path
from typing import Dict, Any
from datetime import datetime


class JSONReporter:
    def generate(self, summary: Dict[Any, Any], resources: list, failed_systems: list, output_path: Path):
        report = {
            'generated_at': datetime.now().isoformat(),
            'summary': summary,
            'resources': [
                {
                    'platform': r.platform,
                    'system': r.system,
                    'resource': r.resource,
                    'capacity_tb': r.capacity_tb,
                    'used_tb': r.used_tb,
                    'utilization_percent': r.utilization_percent,
                    'status': r.status.value,
                    'timestamp': r.timestamp.isoformat()
                }
                for r in resources
            ],
            'failed_collections': [
                {
                    'system': f.system,
                    'platform': f.platform,
                    'status': f.status.value,
                    'error': f.error,
                    'timestamp': f.timestamp.isoformat()
                }
                for f in failed_systems
            ]
        }
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return output_path
