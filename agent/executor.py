from __future__ import annotations

from agent.models import ExecutionResult, TestCase


class TestExecutor:
    """演示版执行器。

    用简单规则模拟执行结果，方便做方案演示与表单提交。
    """

    def run(self, test_cases: list[TestCase]) -> list[ExecutionResult]:
        results: list[ExecutionResult] = []

        for case in test_cases:
            if case.level == "boundary":
                status = "failed"
                summary = "异常输入下出现提示文案不一致，需补充统一错误码。"
                evidence = ["error_code=AUTH_403", "message='permission denied'"]
            elif case.level == "regression":
                status = "passed"
                summary = "核心接口状态码与响应字段检查通过。"
                evidence = ["status_code=200", "schema_check=passed"]
            else:
                status = "passed"
                summary = "主流程验证通过。"
                evidence = ["workflow=passed"]

            results.append(
                ExecutionResult(
                    test_case_id=case.id,
                    status=status,
                    summary=summary,
                    evidence=evidence,
                )
            )

        return results
