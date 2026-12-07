from typing import List
from .base import BaseNormalizer
from ..models import NormalizedStorage, UtilizationStatus


class NetAppNormalizer(BaseNormalizer):
    def normalize(self, raw_data: dict) -> List[NormalizedStorage]:
        """
        Normalize NetApp data from assessment format.
        Assessment format has 'volumes' array with size_bytes and used_bytes.
        Handles string values like "2.25 TiB" and null used_bytes.
        """
        results = []
        cluster_name = raw_data.get('cluster', {}).get('name', 'unknown')
        
        volumes = raw_data.get('volumes', [])
        for vol in volumes:
            size_bytes = vol.get('size_bytes')
            used_bytes = vol.get('used_bytes')
            
            # Convert to TB (handles strings like "2.25 TiB" and negative values)
            capacity_tb = self._convert_to_tb(size_bytes, 'bytes')
            used_tb = self._convert_to_tb(used_bytes, 'bytes')
            
            # Calculate utilization only if both values are valid
            if isinstance(used_bytes, (int, float)) and isinstance(size_bytes, (int, float)):
                # Sanity check: used should not exceed total
                if used_bytes > size_bytes:
                    utilization = None
                else:
                    utilization = self._calculate_utilization(used_bytes, size_bytes)
            else:
                utilization = None
            
            normalized = NormalizedStorage(
                platform="NetApp",
                system=cluster_name,
                resource=vol.get('name', 'unknown'),
                capacity_tb=capacity_tb,
                used_tb=used_tb,
                utilization_percent=utilization,
                status=UtilizationStatus.UNKNOWN,
                timestamp=self._parse_timestamp(vol.get('collection_time')),
                metadata={
                    'resource_id': vol.get('resource_id'),
                    'svm': vol.get('svm'),
                    'protocol': vol.get('protocol'),
                    'state': vol.get('state'),
                    'environment': vol.get('environment'),
                    'owner_group': vol.get('owner_group'),
                    'snapshot_bytes': vol.get('snapshot_bytes'),
                    'replication': vol.get('replication')
                }
            )
            normalized.status = normalized.classify_status()
            results.append(normalized)
        
        return results
