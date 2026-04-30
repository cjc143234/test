from __future__ import annotations

import json
from pathlib import Path

from agent.models import AgentReport


def write_report(report: AgentReport, output_dir: str | Path) -> None:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    json_path = output_path / "report.json"
    markdown_path = output_path / "report.md"

    json_path.write_text(
        json.dumps(report.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    markdown_lines: list[str] = [
        "# Regression Test Agent Report",
        "",
        "## Features",
    ]

    for feature in report.features:
        markdown_lines.append(f"- **{feature.module}**: {feature.summary}")

    markdown_lines.extend(["", "## Risks"])
    for risk in report.risks:
        markdown_lines.append(f"- [{risk.priority}] {risk.module}: {risk.risk}")

    markdown_lines.extend(["", "## Selected Regression Suite"])
    for case in report.selected_regression_suite:
        markdown_lines.append(f"- {case.id} | {case.module} | {case.title} | {case.level}")

    markdown_lines.extend(["", "## Execution Results"])
    for result in report.execution_results:
        markdown_lines.append(f"- {result.test_case_id} | {result.status} | {result.summary}")

    markdown_path.write_text("\n".join(markdown_lines) + "\n", encoding="utf-8")
