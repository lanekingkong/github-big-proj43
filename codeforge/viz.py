"""
Visualization Module

Generates interactive D3.js visualizations for code architecture,
knowledge graphs, and pipeline status. Exports as standalone HTML
files that can be opened in any browser.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional


class Visualizer:
    """
    Generates interactive visualizations of code architecture and pipelines.
    """

    @staticmethod
    def architecture_to_html(
        summary: dict[str, Any],
        output_path: str | Path | None = None,
        title: str = "Code Architecture",
    ) -> str:
        """
        Generate an interactive architecture visualization HTML file.

        Args:
            summary: Architecture summary dict from KnowledgeGraph.get_architecture_summary()
            output_path: Where to save the HTML file. If None, returns HTML string.
            title: Page title.

        Returns:
            The HTML content as a string.
        """
        node_types = json.dumps(summary.get("node_types", {}))
        languages = json.dumps(summary.get("languages", {}))
        total_symbols = summary.get("total_symbols", 0)
        total_files = summary.get("total_files", 0)

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} - CodeForge</title>
<script src="https://d3js.org/d3.v7.min.js"></script>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0d1117; color: #c9d1d9; }}
.header {{ padding: 24px 32px; border-bottom: 1px solid #21262d; }}
.header h1 {{ font-size: 24px; color: #58a6ff; }}
.stats {{ display: flex; gap: 24px; margin-top: 12px; }}
.stat {{ padding: 8px 16px; background: #161b22; border-radius: 6px; border: 1px solid #30363d; }}
.stat .value {{ font-size: 20px; font-weight: 600; color: #58a6ff; }}
.stat .label {{ font-size: 12px; color: #8b949e; }}
.container {{ display: flex; height: calc(100vh - 140px); }}
.chart {{ flex: 1; padding: 32px; }}
.legend {{ width: 280px; padding: 24px; border-left: 1px solid #21262d; overflow-y: auto; }}
.legend h3 {{ font-size: 14px; color: #8b949e; margin-bottom: 12px; }}
.legend-item {{ display: flex; align-items: center; gap: 8px; padding: 6px 0; font-size: 13px; }}
.legend-color {{ width: 12px; height: 12px; border-radius: 3px; }}
</style>
</head>
<body>
<div class="header">
    <h1>{title}</h1>
    <div class="stats">
        <div class="stat"><div class="value">{total_files}</div><div class="label">Files</div></div>
        <div class="stat"><div class="value">{total_symbols}</div><div class="label">Symbols</div></div>
        <div class="stat"><div class="value">{len(summary.get('top_functions', []))}</div><div class="label">Functions</div></div>
    </div>
</div>
<div class="container">
    <div class="chart" id="chart"></div>
    <div class="legend" id="legend"></div>
</div>
<script>
const nodeTypes = {node_types};
const languages = {languages};

// Build treemap data
const data = {{
    name: "root",
    children: []
}};

for (const [type, count] of Object.entries(nodeTypes)) {{
    data.children.push({{ name: type, value: count }});
}}

const width = document.getElementById('chart').clientWidth;
const height = document.getElementById('chart').clientHeight;

const color = d3.scaleOrdinal()
    .domain(Object.keys(nodeTypes))
    .range(['#58a6ff', '#3fb950', '#d2a8ff', '#f0883e', '#f85149', '#8b949e']);

const treemap = d3.treemap()
    .size([width, height])
    .padding(4)
    .round(true);

const root = d3.hierarchy(data)
    .sum(d => d.value)
    .sort((a, b) => b.value - a.value);

treemap(root);

const svg = d3.select('#chart')
    .append('svg')
    .attr('width', width)
    .attr('height', height);

const cell = svg.selectAll('g')
    .data(root.leaves())
    .join('g')
    .attr('transform', d => `translate(${{d.x0}},${{d.y0}})`);

cell.append('rect')
    .attr('width', d => d.x1 - d.x0)
    .attr('height', d => d.y1 - d.y0)
    .attr('fill', d => color(d.data.name))
    .attr('rx', 4)
    .attr('opacity', 0.8);

cell.append('text')
    .attr('x', 8)
    .attr('y', 20)
    .attr('fill', 'white')
    .attr('font-size', 13)
    .attr('font-weight', 600)
    .text(d => d.data.name);

cell.append('text')
    .attr('x', 8)
    .attr('y', 40)
    .attr('fill', 'rgba(255,255,255,0.7)')
    .attr('font-size', 12)
    .text(d => d.data.value + ' symbols');

// Legend
const legend = d3.select('#legend');
legend.append('h3').text('Node Types');
for (const [type, count] of Object.entries(nodeTypes)) {{
    legend.append('div')
        .attr('class', 'legend-item')
        .html(`<div class="legend-color" style="background:${{color(type)}}"></div>${{type}}: ${{count}}`);
}}
legend.append('h3').style('margin-top', '20px').text('Languages');
for (const [lang, count] of Object.entries(languages)) {{
    legend.append('div')
        .attr('class', 'legend-item')
        .text(`${{lang}}: ${{count}}`);
}}
</script>
</body>
</html>"""

        if output_path:
            Path(output_path).write_text(html, encoding="utf-8")

        return html

    @staticmethod
    def pipeline_status_html(
        pipeline_result: dict[str, Any],
        output_path: str | Path | None = None,
        title: str = "Pipeline Status",
    ) -> str:
        """
        Generate a pipeline status visualization.

        Args:
            pipeline_result: Pipeline execution result.
            output_path: Where to save the HTML file.
            title: Page title.

        Returns:
            The HTML content as a string.
        """
        stages = pipeline_result.get("output", {}).get("stages", [])
        stages_json = json.dumps([{
            "name": s.get("skill", "unknown"),
            "success": s.get("success", False),
            "duration": s.get("duration_seconds", 0),
            "stage": s.get("pipeline_stage", ""),
        } for s in stages])

        total_duration = pipeline_result.get("duration_seconds", 0)
        success = pipeline_result.get("success", False)

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} - CodeForge</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0d1117; color: #c9d1d9; padding: 32px; }}
h1 {{ color: #58a6ff; margin-bottom: 8px; }}
.status {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 14px; font-weight: 600; margin-bottom: 24px; }}
.status.success {{ background: #1b3a1b; color: #3fb950; }}
.status.failed {{ background: #3a1b1b; color: #f85149; }}
.pipeline {{ display: flex; gap: 12px; flex-wrap: wrap; }}
.stage {{ padding: 16px; border-radius: 8px; border: 1px solid #30363d; min-width: 140px; background: #161b22; }}
.stage.success {{ border-color: #3fb950; }}
.stage.failed {{ border-color: #f85149; }}
.stage .stage-name {{ font-weight: 600; font-size: 14px; }}
.stage .stage-type {{ font-size: 12px; color: #8b949e; margin-top: 4px; }}
.stage .stage-duration {{ font-size: 12px; color: #8b949e; margin-top: 8px; }}
.stage .stage-icon {{ font-size: 20px; margin-bottom: 8px; }}
</style>
</head>
<body>
<h1>{title}</h1>
<div class="status {'success' if success else 'failed'}">{'SUCCESS' if success else 'FAILED'} — {total_duration}s</div>
<div class="pipeline" id="pipeline"></div>
<script>
const stages = {stages_json};
const container = document.getElementById('pipeline');

stages.forEach((s, i) => {{
    const div = document.createElement('div');
    div.className = 'stage ' + (s.success ? 'success' : 'failed');
    div.innerHTML = `
        <div class="stage-icon">${{s.success ? '✅' : '❌'}}</div>
        <div class="stage-name">${{s.name}}</div>
        <div class="stage-type">${{s.stage}}</div>
        <div class="stage-duration">${{s.duration.toFixed(1)}}s</div>
    `;
    container.appendChild(div);

    if (i < stages.length - 1) {{
        const arrow = document.createElement('div');
        arrow.style.cssText = 'display:flex;align-items:center;font-size:20px;color:#30363d;';
        arrow.textContent = '→';
        container.appendChild(arrow);
    }}
}});
</script>
</body>
</html>"""

        if output_path:
            Path(output_path).write_text(html, encoding="utf-8")

        return html
