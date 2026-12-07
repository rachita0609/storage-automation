from enum import Enum
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class UtilizationStatus(str, Enum):
    NORMAL = "Normal"
    WARNING = "Warning"
    HIGH = "High"
    CRITICAL = "Critical"
    UNKNOWN = "Unknown"


class CollectionStatus(str, Enum):
    SUCCESS = "success"
    TIMEOUT = "timeout"
    INVALID = "invalid"
    ERROR = "error"


class NormalizedStorage(BaseModel):
    platform: str
    system: str
    resource: str
    capacity_tb: Optional[float] = None
    used_tb: Optional[float] = None
    utilization_percent: Optional[float] = None
    status: UtilizationStatus
    timestamp: datetime
    metadata: dict = Field(default_factory=dict)

    def classify_status(self, thresholds: dict = None) -> UtilizationStatus:
        """
        Classify utilization status based on configurable thresholds.
        
        Args:
            thresholds: Dict with 'warning', 'high', 'critical' keys.
                       If None, uses thresholds from config.json
        
        Returns:
            UtilizationStatus enum value
        """
        if self.utilization_percent is None:
            return UtilizationStatus.UNKNOWN
        
        # Get thresholds from config if not provided
        if thresholds is None:
            from .config import get_config
            thresholds = get_config().thresholds
        
        # Classify based on thresholds (checked in descending order)
        if self.utilization_percent >= thresholds.get('critical', 90):
            return UtilizationStatus.CRITICAL
        elif self.utilization_percent >= thresholds.get('high', 85):
            return UtilizationStatus.HIGH
        elif self.utilization_percent >= thresholds.get('warning', 80):
            return UtilizationStatus.WARNING
        else:
            return UtilizationStatus.NORMAL


class CollectionResult(BaseModel):
    system: str
    platform: str
    status: CollectionStatus
    data: Optional[dict] = None
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
