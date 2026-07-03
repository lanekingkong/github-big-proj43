"""
Example 5: Batch Quality Scan & Report Generation

Scans all Python files in a directory and generates an HTML report
with interactive charts.

Usage:
    python examples/quality_report.py <directory>
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path
from codeforge.core.config import CodeForgeConfig
from codeforge.core.engine import CodeForgeEngine
from codeforge.viz import Visualizer


async def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "."

    config = CodeForgeConfig(project_name="quality-report", project_root=target)
    engine = CodeForgeEngine(config)
    await engine.initialize()

    # Run quality scan
    print(f"Scanning: {target}")
    report = await engine.scanner.scan_directory(target)
    print(f"Scanned {report.files_scanned} files, {report.total_lines} lines, {len(report.issues)} issues")

    # Build summary data for visualization
    severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
    for issue in report.issues:
        sev = issue.severity.value
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    summary_data = {
        "node_types": severity_counts,
        "total_symbols": len(report.issues),
        "total_files": report.files_scanned,
        "languages": {"python": report.files_scanned},
        "top_functions": [],
        "top_classes": [],
    }

    # Generate HTML report
    output_dir = Path("C:/Users/29712/AppData/Roaming/Tencent/Marvis/User/oAN1i2ZgUIeYdP8ARTK0mVbmk5HA/workspace/conv_19f1256b46f_15db6538454a/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"quality_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    html = Visualizer.architecture_to_html(summary_data, output_path, "Quality Scan Report")
    print(f"Report saved to: {output_path}")

    # Print top issues
    if report.issues:
        print("\nTop issues:")
        for issue in report.issues[:10]:
            print(f"  [{issue.severity.value.upper()}] {issue.message[:80]}")
            print(f"         @ {issue.file_path}:{issue.line}")

    await engine.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
