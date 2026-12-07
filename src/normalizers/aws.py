from typing import List
from .base import BaseNormalizer
from ..models import NormalizedStorage, UtilizationStatus


class AWSNormalizer(BaseNormalizer):
    def normalize(self, raw_data: dict) -> List[NormalizedStorage]:
        """
        Normalize AWS data from assessment format.
        Assessment format has 'resources' array with 'service' field.
        Supports: EFS, FSxONTAP, FSxLustre, S3
        """
        results = []
        resources = raw_data.get('resources', [])
        
        for resource in resources:
            service = resource.get('service', '').upper()
            
            if service == 'EFS':
                results.append(self._normalize_efs(resource))
            elif service == 'FSXONTAP':
                results.append(self._normalize_fsxontap(resource))
            elif service == 'FSXLUSTRE':
                results.append(self._normalize_fsxlustre(resource))
            elif service == 'S3':
                results.append(self._normalize_s3(resource))
        
        return results
    
    def _normalize_efs(self, raw_data: dict) -> NormalizedStorage:
        """EFS uses elastic storage - no fixed capacity or utilization"""
        storage_bytes = raw_data.get('storage_bytes')
        capacity_tb = self._convert_to_tb(storage_bytes, 'bytes')
        
        normalized = NormalizedStorage(
            platform="AWS",
            system=f"EFS-{raw_data.get('region', 'unknown')}",
            resource=raw_data.get('resource_id', 'unknown'),
            capacity_tb=capacity_tb,
            used_tb=capacity_tb,
            utilization_percent=None,
            status=UtilizationStatus.NORMAL,
            timestamp=self._parse_timestamp(raw_data.get('collection_time')),
            metadata={
                'name': raw_data.get('name'),
                'performance_mode': raw_data.get('performance_mode'),
                'throughput_mode': raw_data.get('throughput_mode'),
                'encrypted': raw_data.get('encrypted'),
                'region': raw_data.get('region')
            }
        )
        return normalized
    
    def _normalize_fsxontap(self, raw_data: dict) -> NormalizedStorage:
        """FSx for NetApp ONTAP - has fixed capacity with utilization"""
        capacity_gib = raw_data.get('capacity_gib')
        used_gib = raw_data.get('used_gib')
        
        # Handle string values like "20 TiB"
        capacity_tb = self._convert_to_tb(capacity_gib, 'gib')
        used_tb = self._convert_to_tb(used_gib, 'gib')
        utilization = self._calculate_utilization(used_gib, capacity_gib) if isinstance(used_gib, (int, float)) and isinstance(capacity_gib, (int, float)) else None
        
        normalized = NormalizedStorage(
            platform="AWS",
            system=f"FSxONTAP-{raw_data.get('region', 'unknown')}",
            resource=raw_data.get('resource_id', 'unknown'),
            capacity_tb=capacity_tb,
            used_tb=used_tb,
            utilization_percent=utilization,
            status=UtilizationStatus.UNKNOWN,
            timestamp=self._parse_timestamp(raw_data.get('collection_time')),
            metadata={
                'name': raw_data.get('name'),
                'deployment_type': raw_data.get('deployment_type'),
                'encrypted': raw_data.get('encrypted'),
                'backup_retention_days': raw_data.get('backup_retention_days'),
                'region': raw_data.get('region')
            }
        )
        normalized.status = normalized.classify_status()
        return normalized
    
    def _normalize_fsxlustre(self, raw_data: dict) -> NormalizedStorage:
        """FSx for Lustre - high-performance filesystem"""
        capacity_tib = raw_data.get('capacity_tib')
        used_tib = raw_data.get('used_tib')
        
        # TiB is already the base unit for Lustre
        capacity_tb = self._convert_to_tb(capacity_tib, 'tib')
        used_tb = self._convert_to_tb(used_tib, 'tib')
        utilization = self._calculate_utilization(used_tib, capacity_tib) if isinstance(used_tib, (int, float)) and isinstance(capacity_tib, (int, float)) else None
        
        normalized = NormalizedStorage(
            platform="AWS",
            system=f"FSxLustre-{raw_data.get('region', 'unknown')}",
            resource=raw_data.get('resource_id', 'unknown'),
            capacity_tb=capacity_tb,
            used_tb=used_tb,
            utilization_percent=utilization,
            status=UtilizationStatus.UNKNOWN,
            timestamp=self._parse_timestamp(raw_data.get('collection_time')),
            metadata={
                'name': raw_data.get('name'),
                'deployment_type': raw_data.get('deployment_type'),
                'encrypted': raw_data.get('encrypted'),
                'linked_s3_bucket': raw_data.get('linked_s3_bucket'),
                'region': raw_data.get('region')
            }
        )
        normalized.status = normalized.classify_status()
        return normalized
    
    def _normalize_s3(self, raw_data: dict) -> NormalizedStorage:
        """S3 uses elastic storage - no fixed capacity or utilization"""
        storage_bytes = raw_data.get('storage_bytes')
        capacity_tb = self._convert_to_tb(storage_bytes, 'bytes')
        
        normalized = NormalizedStorage(
            platform="AWS",
            system=f"S3-{raw_data.get('region', 'unknown')}",
            resource=raw_data.get('resource_id', 'unknown'),
            capacity_tb=capacity_tb,
            used_tb=capacity_tb,
            utilization_percent=None,
            status=UtilizationStatus.NORMAL,
            timestamp=self._parse_timestamp(raw_data.get('collection_time')),
            metadata={
                'name': raw_data.get('name'),
                'versioning': raw_data.get('versioning'),
                'encryption': raw_data.get('encryption'),
                'public_access_block': raw_data.get('public_access_block'),
                'object_count': raw_data.get('object_count'),
                'region': raw_data.get('region')
            }
        )
        return normalized
