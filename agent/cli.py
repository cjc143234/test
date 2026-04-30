from __future__ import annotations

import argparse

from agent.executor import TestExecutor
from agent.llm import StubLLMClient
from agent.loaders import load_api_spec, load_defects, load_requirements
from agent.models import AgentReport
from agent.planner import TestPlanningAgent
from agent.reporting import write_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Regression Test Agent")
    parser.add_argument("--requirements", required=True, help="Path to requirements markdown")
    parser.add_argument("--defects", required=True, help="Path to defects json")
    parser.add_argument("--api-spec", required=True, help="Path to api spec json")
    parser.add_argument("--changed-modules", default="", help="Comma separated changed modules")
    parser.add_argument("--output-dir", default="output", help="Directory for generated reports")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    requirements_text = load_requirements(args.requirements)
    defects = load_defects(args.defects)
    api_spec = load_api_spec(args.api_spec)
    changed_modules = [item.strip() for item in args.changed_modules.split(",") if item.strip()]

    planner = TestPlanningAgent(StubLLMClient())
    features = planner.extract_features(requirements_text)
    risks = planner.identify_risks(features, defects, api_spec)
    test_cases = planner.generate_test_cases(features, risks, api_spec)
    regression_suite = planner.select_regression_suite(test_cases, changed_modules)

    executor = TestExecutor()
    execution_results = executor.run(regression_suite)

    report = AgentReport(
        features=features,
        risks=risks,
        test_cases=test_cases,
        selected_regression_suite=regression_suite,
        execution_results=execution_results,
    )
    write_report(report, args.output_dir)

    print(f"Generated {len(test_cases)} test cases.")
    print(f"Selected {len(regression_suite)} regression cases.")
    print(f"Reports written to: {args.output_dir}")


if __name__ == "__main__":
    main()
