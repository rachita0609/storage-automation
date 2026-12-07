from typing import List, Dict
from collections import defaultdict
from ..models import NormalizedStorage, UtilizationStatus, CollectionResult, CollectionStatus


class StorageAnalyzer:
    def __init__(self):
        self.resources: List[NormalizedStorage] = []
        self.failed_collections: List[CollectionResult] = []
    
    def add_resources(self, resources: List[NormalizedStorage]):
        self.resources.extend(resources)
    
    def add_failed_collection(self, collection: CollectionResult):
        self.failed_collections.append(collection)
    
    def get_summary(self) -> Dict:
        total_capacity = sum(r.capacity_tb for r in self.resources if r.capacity_tb)
        total_used = sum(r.used_tb for r in self.resources if r.used_tb)
        
        status_breakdown = defaultdict(int)
        for resource in self.resources:
            status_breakdown[resource.status.value] += 1
        
        platform_breakdown = defaultdict(lambda: {'count': 0, 'capacity_tb': 0, 'used_tb': 0})
        for resource in self.resources:
            platform_breakdown[resource.platform]['count'] += 1
            if resource.capacity_tb:
                platform_breakdown[resource.platform]['capacity_tb'] += resource.capacity_tb
            if resource.used_tb:
                platform_breakdown[resource.platform]['used_tb'] += resource.used_tb
        
        return {
            'total_resources': len(self.resources),
            'total_capacity_tb': round(total_capacity, 2),
            'total_used_tb': round(total_used, 2),
            'overall_utilization_percent': round((total_used / total_capacity * 100), 2) if total_capacity > 0 else 0,
            'status_breakdown': dict(status_breakdown),
            'platform_breakdown': dict(platform_breakdown),
            'failed_collections': len(self.failed_collections),
            'successful_collections': len([r for r in self.resources if r]),
        }
    
    def get_at_risk_resources(self) -> List[NormalizedStorage]:
        return [
            r for r in self.resources 
            if r.status in [UtilizationStatus.WARNING, UtilizationStatus.HIGH, UtilizationStatus.CRITICAL]
        ]
    
    def get_critical_resources(self) -> List[NormalizedStorage]:
        return [r for r in self.resources if r.status == UtilizationStatus.CRITICAL]
    
    def get_failed_systems(self) -> List[CollectionResult]:
        return [
            c for c in self.failed_collections 
            if c.status in [CollectionStatus.TIMEOUT, CollectionStatus.INVALID, CollectionStatus.ERROR]
        ]
