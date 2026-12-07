from pathlib import Path
from jinja2 import Template
from datetime import datetime


HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Storage Capacity Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 1400px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { color: #333; border-bottom: 3px solid #007bff; padding-bottom: 10px; }
        h2 { color: #555; margin-top: 30px; }
        .summary { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }
        .metric { background: #f8f9fa; padding: 20px; border-radius: 6px; border-left: 4px solid #007bff; }
        .metric-value { font-size: 32px; font-weight: bold; color: #007bff; }
        .metric-label { color: #666; font-size: 14px; margin-top: 5px; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th { background: #007bff; color: white; padding: 12px; text-align: left; }
        td { padding: 10px; border-bottom: 1px solid #ddd; }
        tr:hover { background: #f8f9fa; }
        .status-normal { color: #28a745; font-weight: bold; }
        .status-warning { color: #ffc107; font-weight: bold; }
        .status-high { color: #fd7e14; font-weight: bold; }
        .status-critical { color: #dc3545; font-weight: bold; }
        .status-unknown { color: #6c757d; font-weight: bold; }
        .alert { padding: 15px; border-radius: 6px; margin: 20px 0; }
        .alert-danger { background: #f8d7da; border-left: 4px solid #dc3545; color: #721c24; }
        .alert-warning { background: #fff3cd; border-left: 4px solid #ffc107; color: #856404; }
        .footer { margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; font-size: 12px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Storage Capacity Report</h1>
        <p>Generated: {{ generated_at }}</p>
        
        <div class="summary">
            <div class="metric">
                <div class="metric-value">{{ summary.total_resources }}</div>
                <div class="metric-label">Total Resources</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "%.2f"|format(summary.total_capacity_tb) }}</div>
                <div class="metric-label">Total Capacity (TB)</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "%.2f"|format(summary.total_used_tb) }}</div>
                <div class="metric-label">Total Used (TB)</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "%.1f"|format(summary.overall_utilization_percent) }}%</div>
                <div class="metric-label">Overall Utilization</div>
            </div>
        </div>
        
        {% if critical_resources %}
        <div class="alert alert-danger">
            <strong>⚠ Critical Alert:</strong> {{ critical_resources|length }} resource(s) at or above 90% capacity
        </div>
        {% endif %}
        
        {% if failed_systems %}
        <div class="alert alert-warning">
            <strong>⚠ Collection Failures:</strong> {{ failed_systems|length }} system(s) failed to respond
        </div>
        {% endif %}
        
        <h2>Resources by Status</h2>
        <div class="summary">
            {% for status, count in summary.status_breakdown.items() %}
            <div class="metric">
                <div class="metric-value">{{ count }}</div>
                <div class="metric-label">{{ status }}</div>
            </div>
            {% endfor %}
        </div>
        
        {% if at_risk_resources %}
        <h2>At-Risk Resources (≥80% Utilization)</h2>
        <table>
            <thead>
                <tr>
                    <th>Platform</th>
                    <th>System</th>
                    <th>Resource</th>
                    <th>Capacity (TB)</th>
                    <th>Used (TB)</th>
                    <th>Utilization</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {% for resource in at_risk_resources %}
                <tr>
                    <td>{{ resource.platform }}</td>
                    <td>{{ resource.system }}</td>
                    <td>{{ resource.resource }}</td>
                    <td>{{ "%.2f"|format(resource.capacity_tb) if resource.capacity_tb else 'N/A' }}</td>
                    <td>{{ "%.2f"|format(resource.used_tb) if resource.used_tb else 'N/A' }}</td>
                    <td>{{ "%.1f"|format(resource.utilization_percent) if resource.utilization_percent else 'N/A' }}%</td>
                    <td class="status-{{ resource.status.value.lower() }}">{{ resource.status.value }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endif %}
        
        <h2>All Resources</h2>
        <table>
            <thead>
                <tr>
                    <th>Platform</th>
                    <th>System</th>
                    <th>Resource</th>
                    <th>Capacity (TB)</th>
                    <th>Used (TB)</th>
                    <th>Utilization</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {% for resource in resources %}
                <tr>
                    <td>{{ resource.platform }}</td>
                    <td>{{ resource.system }}</td>
                    <td>{{ resource.resource }}</td>
                    <td>{{ "%.2f"|format(resource.capacity_tb) if resource.capacity_tb else 'N/A' }}</td>
                    <td>{{ "%.2f"|format(resource.used_tb) if resource.used_tb else 'N/A' }}</td>
                    <td>{{ "%.1f"|format(resource.utilization_percent) if resource.utilization_percent else 'N/A' }}%</td>
                    <td class="status-{{ resource.status.value.lower() }}">{{ resource.status.value }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        
        {% if failed_systems %}
        <h2>Failed Collections</h2>
        <table>
            <thead>
                <tr>
                    <th>System</th>
                    <th>Platform</th>
                    <th>Status</th>
                    <th>Error</th>
                </tr>
            </thead>
            <tbody>
                {% for failed in failed_systems %}
                <tr>
                    <td>{{ failed.system }}</td>
                    <td>{{ failed.platform }}</td>
                    <td>{{ failed.status.value }}</td>
                    <td>{{ failed.error }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endif %}
        
        <div class="footer">
            Storage Automation System | Multi-Platform Capacity Monitoring
        </div>
    </div>
</body>
</html>
"""


class HTMLReporter:
    def generate(self, summary, resources, at_risk_resources, critical_resources, failed_systems, output_path: Path):
        template = Template(HTML_TEMPLATE)
        
        html_content = template.render(
            generated_at=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            summary=summary,
            resources=resources,
            at_risk_resources=at_risk_resources,
            critical_resources=critical_resources,
            failed_systems=failed_systems
        )
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        return output_path
