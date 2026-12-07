import logging
import sys
from pathlib import Path

from .config import Config
from .collectors.file_collector import FileCollector
from .normalizers import NetAppNormalizer, PowerScaleNormalizer, AWSNormalizer
from .analyzers.storage_analyzer import StorageAnalyzer
from .reporters.json_reporter import JSONReporter
from .reporters.html_reporter import HTMLReporter
from .models import CollectionStatus

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    logger.info("Starting storage automation pipeline")
    
    # Initialize components
    config = Config()
    collector = FileCollector(config.data_dir)
    analyzer = StorageAnalyzer()
    
    normalizers = {
        'netapp': NetAppNormalizer(),
        'powerscale': PowerScaleNormalizer(),
        'aws': AWSNormalizer()
    }
    
    # Collect data from systems
    collection_results = collector.collect_all()
    logger.info(f"Collected data from {len(collection_results)} systems")
    
    for result in collection_results:
        # Normalize data
        if result.status == CollectionStatus.SUCCESS and result.data:
            platform = result.platform.lower()
            
            normalizer = normalizers.get(platform)
            if normalizer:
                try:
                    normalized = normalizer.normalize(result.data)
                    analyzer.add_resources(normalized)
                    logger.info(f"Normalized {len(normalized)} resources from {result.system}")
                except Exception as e:
                    logger.error(f"Normalization failed for {result.system}: {str(e)}")
                    analyzer.add_failed_collection(result)
            else:
                logger.warning(f"No normalizer found for platform: {platform}")
        else:
            analyzer.add_failed_collection(result)
    
    # Analyze data
    summary = analyzer.get_summary()
    at_risk = analyzer.get_at_risk_resources()
    critical = analyzer.get_critical_resources()
    failed = analyzer.get_failed_systems()
    
    logger.info(f"Analysis complete: {summary['total_resources']} resources processed")
    logger.info(f"At-risk resources: {len(at_risk)}, Critical: {len(critical)}, Failed: {len(failed)}")
    
    # Generate reports
    json_reporter = JSONReporter()
    json_path = json_reporter.generate(
        summary, 
        analyzer.resources, 
        failed, 
        config.output_dir / 'report.json'
    )
    logger.info(f"JSON report generated: {json_path}")
    
    html_reporter = HTMLReporter()
    html_path = html_reporter.generate(
        summary,
        analyzer.resources,
        at_risk,
        critical,
        failed,
        config.output_dir / 'report.html'
    )
    logger.info(f"HTML report generated: {html_path}")
    
    # Log summary
    if critical:
        logger.warning(f"CRITICAL: {len(critical)} resources at ≥90% capacity")
    
    if failed:
        logger.warning(f"WARNING: {len(failed)} collection failures")
    
    logger.info("Pipeline execution completed successfully")
    
    return 0 if not critical else 1


if __name__ == '__main__':
    sys.exit(main())
