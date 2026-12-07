from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from ..models import NormalizedStorage, UtilizationStatus


class BaseNormalizer(ABC):
    @abstractmethod
    def normalize(self, raw_data: dict) -> List[NormalizedStorage]:
        pass
    
    def _parse_capacity_value(self, value):
        """Parse capacity that might be number or string like '2.25 TiB' or '300 TB'"""
        if value is None:
            return None, None
        
        # If it's already a number, return it with no unit
        if isinstance(value, (int, float)):
            return float(value), None
        
        # If it's a string, try to parse it
        if isinstance(value, str):
            import re
            match = re.match(r'([\d.]+)\s*([KMGTP]i?B)', value, re.IGNORECASE)
            if match:
                number_str, unit = match.groups()
                try:
                    return float(number_str), unit
                except ValueError:
                    return None, None
        
        return None, None
    
    def _convert_to_tb(self, value, unit: str = None) -> Optional[float]:
        """Convert storage value to TB. Handles both numbers and strings like '2.25 TiB'"""
        if value is None:
            return None
        
        # Handle string values like "2.25 TiB"
        if isinstance(value, str):
            parsed_value, parsed_unit = self._parse_capacity_value(value)
            if parsed_value is None:
                return None
            value = parsed_value
            unit = parsed_unit if parsed_unit else unit
        
        try:
            value = float(value)
        except (TypeError, ValueError):
            return None
        
        if unit is None:
            return value
        
        # Handle negative values
        if value < 0:
            return None
        
        unit = unit.lower()
        conversions = {
            'bytes': 1 / (1024**4),
            'kb': 1 / (1024**3),
            'mb': 1 / (1024**2),
            'gb': 1 / 1024,
            'gib': 1 / 1024,
            'tb': 1,
            'tib': 1,
            'pb': 1024,
            'pib': 1024
        }
        
        return value * conversions.get(unit, 1)
    
    def _calculate_utilization(self, used: Optional[float], total: Optional[float]) -> Optional[float]:
        if used is None or total is None or total == 0:
            return None
        return round((used / total) * 100, 2)
    
    def _parse_timestamp(self, timestamp_str: Optional[str]) -> datetime:
        if not timestamp_str:
            return datetime.now()
        
        try:
            return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            return datetime.now()
