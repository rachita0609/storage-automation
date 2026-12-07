import json
import logging
from pathlib import Path
from typing import List
from ..models import CollectionResult, CollectionStatus
from datetime import datetime

logger = logging.getLogger(__name__)


class FileCollector:
    def __init__(self, data_directory: Path):
        self.data_directory = Path(data_directory)
    
    def collect_all(self) -> List[CollectionResult]:
        results = []
        
        if not self.data_directory.exists():
            logger.error(f"Data directory not found: {self.data_directory}")
            return results
        
        for json_file in self.data_directory.glob("*.json"):
            result = self._collect_single(json_file)
            results.append(result)
        
        return results
    
    def _collect_single(self, file_path: Path) -> CollectionResult:
        system_name = file_path.stem
        
        # Infer platform from filename if not in data
        def infer_platform(filename: str, data: dict) -> str:
            """Infer platform from filename or data structure"""
            if 'platform' in data:
                return data['platform']
            
            filename_lower = filename.lower()
            if 'netapp' in filename_lower or 'cluster' in data:
                return 'netapp'
            elif 'powerscale' in filename_lower or 'systems' in data:
                return 'powerscale'
            elif 'aws' in filename_lower or 'resources' in data:
                return 'aws'
            return 'unknown'
        
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            platform = infer_platform(system_name, data)
            collection_status = data.get('collection_status', 'success')
            
            if collection_status == 'timeout':
                logger.warning(f"Collection timeout: {system_name}")
                return CollectionResult(
                    system=system_name,
                    platform=platform,
                    status=CollectionStatus.TIMEOUT,
                    error="Collection timed out",
                    timestamp=datetime.now()
                )
            
            if collection_status == 'invalid':
                logger.error(f"Invalid data: {system_name}")
                return CollectionResult(
                    system=system_name,
                    platform=platform,
                    status=CollectionStatus.INVALID,
                    error="Invalid or malformed data",
                    timestamp=datetime.now()
                )
            
            logger.info(f"Successfully collected: {system_name}")
            return CollectionResult(
                system=system_name,
                platform=platform,
                status=CollectionStatus.SUCCESS,
                data=data,
                timestamp=datetime.now()
            )
        
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error for {system_name}: {str(e)}")
            return CollectionResult(
                system=system_name,
                platform="unknown",
                status=CollectionStatus.INVALID,
                error=f"JSON decode error: {str(e)}",
                timestamp=datetime.now()
            )
        
        except Exception as e:
            logger.error(f"Error collecting {system_name}: {str(e)}")
            return CollectionResult(
                system=system_name,
                platform="unknown",
                status=CollectionStatus.ERROR,
                error=str(e),
                timestamp=datetime.now()
            )
