import tempfile
import unittest
from pathlib import Path

from agent.executor import TestExecutor
from agent.llm import StubLLMClient
from agent.loaders import load_api_spec, load_defects, load_requirements
from agent.models import AgentReport
from agent.planner import TestPlanningAgent
from agent.reporting import write_report


ROOT = Path(__file__).resolve().parents[1]


class AgentWorkflowTest(unittest.TestCase):
    def test_end_to_end_generation(self) -> None:
        requirements = load_requirements(ROOT / "data" / "sample" / "requirements.md")
        defects = load_defects(ROOT / "data" / "sample" / "defects.json")
        api_spec = load_api_spec(ROOT / "data" / "sample" / "api_spec.json")

        planner = TestPlanningAgent(StubLLMClient())
        features = planner.extract_features(requirements)
        risks = planner.identify_risks(features, defects, api_spec)
        test_cases = planner.generate_test_cases(features, risks, api_spec)
        regression_suite = planner.select_regression_suite(test_cases, ["auth", "orders"])
        results = TestExecutor().run(regression_suite)

        self.assertEqual(3, len(features))
        self.assertTrue(any(case.module == "auth" for case in test_cases))
        self.assertTrue(any(result.status == "failed" for result in results))

        report = AgentReport(
            features=features,
            risks=risks,
            test_cases=test_cases,
            selected_regression_suite=regression_suite,
            execution_results=results,
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            write_report(report, temp_dir)
            self.assertTrue((Path(temp_dir) / "report.json").exists())
            self.assertTrue((Path(temp_dir) / "report.md").exists())


if __name__ == "__main__":
    unittest.main()
