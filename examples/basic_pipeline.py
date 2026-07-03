"""
Example 1: Basic Pipeline Execution

Demonstrates the CodeForge pipeline from SPEC to SHIP.

Usage:
    python examples/basic_pipeline.py
"""

import asyncio
import json
from codeforge.core.config import CodeForgeConfig
from codeforge.core.engine import CodeForgeEngine


async def main():
    config = CodeForgeConfig(
        project_name="my-awesome-project",
        project_root="C:/Users/29712/AppData/Roaming/Tencent/Marvis/User/oAN1i2ZgUIeYdP8ARTK0mVbmk5HA/workspace/conv_19f1256b46f_15db6538454a/temp",
        graph=CodeForgeConfig().graph,
    )

    engine = CodeForgeEngine(config)
    await engine.initialize()

    # ── Step 1: SPEC ──
    print("\n=== SPEC: Define what to build ===")
    spec_result = await engine.orchestrator.run_skill("spec", {
        "description": "A CLI tool that counts lines of code (LOC) in a directory, "
                       "supports multiple languages, and generates reports in JSON/CSV/HTML formats.",
        "objectives": [
            "Count lines of code in source files",
            "Support Python, JavaScript, TypeScript, Rust, Go",
            "Generate reports in JSON, CSV, and HTML",
        ],
        "constraints": [
            "Pure Python, no native extensions",
            "Must work on Windows, macOS, Linux",
            "MIT license",
        ],
    })
    print("Spec generated:", json.dumps(spec_result, indent=2, default=str)[:500])

    # ── Step 2: PLAN ──
    print("\n=== PLAN: Decompose into tasks ===")
    plan_result = await engine.orchestrator.run_skill("plan", {
        "spec": spec_result.get("spec", {}),
    })
    plan = plan_result.get("plan", {})
    print(f"Plan: {len(plan.get('tasks', []))} tasks, {plan.get('total_estimated_minutes', 0)} minutes")

    # ── Step 3: QUICK SCAN ──
    print("\n=== SCAN: Quality check ===")
    scan_report = await engine.quick_scan(".")
    print(f"Scan: {scan_report.files_scanned} files, {len(scan_report.issues)} issues")

    # ── Step 4: COMPRESS ──
    print("\n=== COMPRESS: Demo context compression ===")
    sample_text = """This is a sample log file from a web server.

2024-01-15 10:23:45 INFO Starting server on port 8080
2024-01-15 10:23:46 INFO Loading configuration from config.yaml
2024-01-15 10:23:46 INFO Connecting to database at localhost:5432
2024-01-15 10:23:47 INFO Database connection established
2024-01-15 10:23:47 INFO Registering routes: /api/users, /api/posts, /api/comments
2024-01-15 10:23:48 INFO Server started successfully
2024-01-15 10:24:01 INFO GET /api/users - 200 OK (15ms)
2024-01-15 10:24:02 INFO GET /api/posts - 200 OK (23ms)
2024-01-15 10:24:03 INFO GET /api/posts - 200 OK (18ms)
2024-01-15 10:24:04 INFO GET /api/posts - 200 OK (19ms)
2024-01-15 10:24:05 INFO GET /api/posts - 200 OK (21ms)
2024-01-15 10:24:06 INFO GET /api/comments - 200 OK (45ms)
2024-01-15 10:24:10 ERROR GET /api/users/999 - 404 Not Found
2024-01-15 10:24:10 WARN User not found: user_id=999"""

    compress_result = await engine.compressor.compress(sample_text, "log")
    print(f"Compression: {compress_result.savings_percent}% savings")
    print(f"Tokens: {compress_result.original_tokens} → {compress_result.compressed_tokens}")

    await engine.shutdown()
    print("\n=== Pipeline demo complete ===")


if __name__ == "__main__":
    asyncio.run(main())
