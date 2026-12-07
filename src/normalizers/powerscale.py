from typing import List
from .base import BaseNormalizer
from ..models import NormalizedStorage, UtilizationStatus


class PowerScaleNormalizer(BaseNormalizer):
    def normalize(self, raw_data: dict) -> List[NormalizedStorage]:
        """
        Normalize PowerScale data from assessment format.
        Assessment format has 'systems' array with 'pools' sub-arrays.
        PowerScale provides 'available_tb', need to calculate 'used_tb'.
        """
        results = []
        systems = raw_data.get('systems', [])
        
        for system in systems:
            system_name = system.get('system', 'unknown')
            pools = system.get('pools', [])
            region = system.get('region', 'unknown')
            
            for pool in pools:
                # PowerScale gives total and available, need to calculate used
                total_tb = pool.get('total_tb')
                available_tb = pool.get('available_tb')
                
                # Convert to TB (might be strings like "300 TB")
                total_tb_converted = self._convert_to_tb(total_tb, 'tb')
                available_tb_converted = self._convert_to_tb(available_tb, 'tb')
                
                # Calculate used capacity
                if total_tb_converted is not None and available_tb_converted is not None:
                    # Handle negative available (edge case in assessment data)
                    if available_tb_converted < 0:
                        used_tb = None
                        utilization = None
                    else:
                        used_tb = total_tb_converted - available_tb_converted
                        # Sanity check: used should not be negative
                        if used_tb < 0:
                            used_tb = None
                            utilization = None
                        else:
                            utilization = self._calculate_utilization(used_tb, total_tb_converted)
                else:
                    used_tb = None
                    utilization = None
                
                normalized = NormalizedStorage(
                    platform="PowerScale",
                    system=system_name,
                    resource=pool.get('pool', 'unknown'),
                    capacity_tb=total_tb_converted,
                    used_tb=used_tb,
                    utilization_percent=utilization,
                    status=UtilizationStatus.UNKNOWN,
                    timestamp=self._parse_timestamp(pool.get('collection_time')),
                    metadata={
                        'resource_id': pool.get('resource_id'),
                        'node_count': pool.get('node_count'),
                        'protection': pool.get('protection'),
                        'health': pool.get('health'),
                        'region': region,
                        'onefs_version': system.get('onefs_version')
                    }
                )
                normalized.status = normalized.classify_status()
                results.append(normalized)
        
        return results
